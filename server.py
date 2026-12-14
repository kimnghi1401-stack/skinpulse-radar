"""SkinPulse Radar: Daily Beauty & Intensive Skincare Video-News Aggregator Server."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import hashlib
import html
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import ssl
import threading
import time
from typing import Any, Dict, List, Optional, Tuple
from urllib.error import URLError
from urllib.parse import unquote, urlparse
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

from feeds_config import (
    CATEGORIES,
    DEFAULT_FEEDS,
    FeedSource,
    build_research_feeds,
    build_watchlist_feeds,
)
from video_analyzer import build_treatment_intelligence, enrich_article

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
DATA_DIR = Path(os.environ.get("DATA_DIR", str(BASE_DIR / "data")))
CACHE_FILE = DATA_DIR / "cache.json"
STATE_FILE = DATA_DIR / "state.json"

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
)

TAG_RE = re.compile(r"<[^>]+>")
WHITESPACE_RE = re.compile(r"\s+")


def strip_html(raw: Optional[str]) -> str:
    """Remove HTML tags, decode entities, and collapse whitespace."""
    if not raw:
        return ""
    unescaped = html.unescape(raw)
    cleaned = TAG_RE.sub(" ", unescaped)
    return WHITESPACE_RE.sub(" ", cleaned).strip()


def make_id(seed: str) -> str:
    """Return a short deterministic hex ID for an article or idea."""
    return hashlib.sha1(seed.encode("utf-8", errors="ignore")).hexdigest()[:14]


def parse_date_ts(date_str: Optional[str]) -> Tuple[int, str]:
    """Parse RFC-2822, ISO-8601, or PubMed date string into (unix_ts, iso_string)."""
    if not date_str:
        now = datetime.now(timezone.utc)
        return int(now.timestamp()), now.isoformat()

    text = date_str.strip()
    dt: Optional[datetime] = None

    try:
        dt = parsedate_to_datetime(text)
    except (TypeError, ValueError):
        pass

    if dt is None:
        iso_candidate = text.replace("Z", "+00:00")
        try:
            dt = datetime.fromisoformat(iso_candidate)
        except ValueError:
            pass

    if dt is None:
        for fmt in ("%Y %b %d", "%Y %b", "%Y-%m-%d", "%Y/%m/%d"):
            try:
                dt = datetime.strptime(text[:11].strip(), fmt)
                break
            except ValueError:
                continue

    if dt is None:
        now = datetime.now(timezone.utc)
        return int(now.timestamp()), now.isoformat()

    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return int(dt.timestamp()), dt.astimezone(timezone.utc).isoformat()


def clean_google_news_title(title: str, source_name: str) -> str:
    """Strip trailing ' - Publisher' suffix from Google News RSS titles when redundant."""
    if " - " in title:
        head, tail = title.rsplit(" - ", 1)
        if tail.strip().lower() == source_name.strip().lower() or len(tail) < 40:
            return head.strip()
    return title.strip()


def normalize_social_title_and_summary(title: str, desc: str) -> Tuple[str, str]:
    """Keep long social captions (Facebook/Instagram) concise in title and rich in summary."""
    clean_title = WHITESPACE_RE.sub(" ", title).strip()
    clean_desc = desc.strip()
    if len(clean_title) > 130:
        if not clean_desc:
            clean_desc = clean_title
        cut = clean_title[:125].rsplit(" ", 1)[0]
        clean_title = f"{cut}..."
    return clean_title, clean_desc[:320] + ("..." if len(clean_desc) > 320 else "")


def parse_rss_or_atom(xml_bytes: bytes, feed: FeedSource) -> List[Dict[str, Any]]:
    """Parse RSS 2.0 or Atom XML bytes into normalized article dictionaries."""
    root = ET.fromstring(xml_bytes)
    items: List[Dict[str, Any]] = []

    # RSS 2.0
    channel_items = root.findall(".//item")
    if channel_items:
        for node in channel_items[:20]:
            raw_title = strip_html(node.findtext("title"))
            link = (node.findtext("link") or "").strip()
            pub_date = node.findtext("pubDate") or node.findtext("{http://purl.org/dc/elements/1.1/}date")
            desc = strip_html(
                node.findtext("description")
                or node.findtext("{http://purl.org/rss/1.0/modules/content/}encoded")
            )
            source_el = node.find("source")
            publisher = (source_el.text.strip() if source_el is not None and source_el.text else feed["name"])
            title = clean_google_news_title(raw_title, publisher)
            if not title or not link:
                continue
            ts, iso = parse_date_ts(pub_date)
            if desc.lower() == title.lower() or desc.lower() == f"{title} {publisher}".lower():
                desc = ""
            final_title, final_summary = normalize_social_title_and_summary(title, desc)
            items.append(
                enrich_article(
                    {
                        "id": make_id(f"{link}|{title}"),
                        "title": final_title,
                        "summary": final_summary,
                        "url": link,
                        "source_name": publisher,
                        "feed_id": feed["id"],
                        "feed_name": feed["name"],
                        "region": feed["region"],
                        "language": feed["language"],
                        "category_id": feed["category_id"],
                        "published_ts": ts,
                        "published_iso": iso,
                    }
                )
            )
        return items

    # Atom fallback (including YouTube channel feeds)
    ns = {"atom": "http://www.w3.org/2005/Atom", "media": "http://search.yahoo.com/mrss/"}
    entries = root.findall(".//atom:entry", ns) or root.findall(".//entry")
    for entry in entries[:20]:
        title_raw = entry.findtext("atom:title", default=None, namespaces=ns)
        if title_raw is None:
            title_raw = entry.findtext("title")
        title = strip_html(title_raw)

        link_el = entry.find("atom:link", ns)
        if link_el is None:
            link_el = entry.find("link")
        link = link_el.attrib.get("href", "").strip() if link_el is not None else ""

        updated = (
            entry.findtext("atom:published", default=None, namespaces=ns)
            or entry.findtext("atom:updated", default=None, namespaces=ns)
            or entry.findtext("published")
            or entry.findtext("updated")
        )
        summary_raw = entry.findtext("atom:summary", default=None, namespaces=ns)
        if summary_raw is None:
            summary_raw = entry.findtext("atom:content", default=None, namespaces=ns)
        if summary_raw is None:
            summary_raw = entry.findtext("media:group/media:description", default=None, namespaces=ns)
        if summary_raw is None:
            summary_raw = entry.findtext("summary")
        summary = strip_html(summary_raw)
        if not title or not link:
            continue
        ts, iso = parse_date_ts(updated)
        final_title, final_summary = normalize_social_title_and_summary(title, summary)
        items.append(
            enrich_article(
                {
                    "id": make_id(f"{link}|{title}"),
                    "title": final_title,
                    "summary": final_summary,
                    "url": link,
                    "source_name": feed["name"],
                    "feed_id": feed["id"],
                    "feed_name": feed["name"],
                    "region": feed["region"],
                    "language": feed["language"],
                    "category_id": feed["category_id"],
                    "published_ts": ts,
                    "published_iso": iso,
                }
            )
        )
    return items


def fetch_url_bytes(url: str, timeout: int = 12, accept: Optional[str] = None) -> bytes:
    """Fetch remote URL bytes using a browser-like User-Agent."""
    accept_header = accept or "application/rss+xml, application/xml, application/json, text/xml;q=0.9, */*;q=0.8"
    req = Request(url, headers={"User-Agent": USER_AGENT, "Accept": accept_header})
    ctx = ssl.create_default_context()
    with urlopen(req, timeout=timeout, context=ctx) as resp:
        return resp.read()


def fetch_pubmed_feed(feed: FeedSource) -> List[Dict[str, Any]]:
    """Fetch latest clinical skincare abstracts metadata from NCBI PubMed E-utilities."""
    sep = "&" if "?" in feed["url"] else "?"
    search_url = f"{feed['url']}{sep}tool=skinpulse_radar&email=research@skinpulse.local"
    search_data = json.loads(fetch_url_bytes(search_url, accept="application/json").decode("utf-8"))
    id_list = search_data.get("esearchresult", {}).get("idlist", [])[:10]
    if not id_list:
        return []
    ids_param = ",".join(id_list)
    summary_url = (
        f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
        f"?db=pubmed&id={ids_param}&retmode=json&tool=skinpulse_radar&email=research@skinpulse.local"
    )
    summary_data = json.loads(fetch_url_bytes(summary_url, accept="application/json").decode("utf-8"))
    result = summary_data.get("result", {})

    articles: List[Dict[str, Any]] = []
    for pmid in id_list:
        rec = result.get(pmid)
        if not isinstance(rec, dict):
            continue
        title = strip_html(rec.get("title", "")).rstrip(".")
        journal = rec.get("fulljournalname") or rec.get("source") or "PubMed"
        pubdate = rec.get("pubdate") or rec.get("epubdate") or ""
        ts, iso = parse_date_ts(pubdate)
        authors = [a.get("name", "") for a in rec.get("authors", [])[:3] if a.get("name")]
        author_text = f"Tác giả: {', '.join(authors)} — " if authors else ""
        summary = f"{author_text}Công bố trên {journal} ({pubdate}). Phù hợp làm video fact-check chuyên môn."
        articles.append(
            enrich_article(
                {
                    "id": make_id(f"pubmed|{pmid}"),
                    "title": title,
                    "summary": summary,
                    "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                    "source_name": f"PubMed · {journal}",
                    "feed_id": feed["id"],
                    "feed_name": feed["name"],
                    "region": feed["region"],
                    "language": feed["language"],
                    "category_id": feed["category_id"],
                    "published_ts": ts,
                    "published_iso": iso,
                }
            )
        )
    return articles


def fetch_single_feed(feed: FeedSource) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Fetch and parse one configured feed, returning (articles, status_info)."""
    try:
        if feed["kind"] == "pubmed":
            items = fetch_pubmed_feed(feed)
        else:
            raw_bytes = fetch_url_bytes(feed["url"])
            items = parse_rss_or_atom(raw_bytes, feed)
        return items, {
            "id": feed["id"],
            "name": feed["name"],
            "region": feed["region"],
            "status": "ok",
            "count": len(items),
            "error": "",
        }
    except (URLError, TimeoutError, ET.ParseError, json.JSONDecodeError, ValueError, OSError) as exc:
        return [], {
            "id": feed["id"],
            "name": feed["name"],
            "region": feed["region"],
            "status": "error",
            "count": 0,
            "error": str(exc)[:180],
        }


def collect_and_dedupe_feeds(feeds: List[FeedSource]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Fetch a list of feeds concurrently, deduplicate by title, and sort newest-first."""
    all_articles: List[Dict[str, Any]] = []
    statuses: List[Dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=12) as pool:
        future_map = {pool.submit(fetch_single_feed, f): f for f in feeds}
        for fut in as_completed(future_map):
            items, status = fut.result()
            all_articles.extend(items)
            statuses.append(status)

    deduped: Dict[str, Dict[str, Any]] = {}
    for art in sorted(all_articles, key=lambda x: x.get("published_ts", 0), reverse=True):
        norm_key = re.sub(r"[^a-z0-9\u00C0-\u1EF9]+", "", art["title"].lower())[:80]
        if norm_key not in deduped:
            deduped[norm_key] = art

    final_articles = sorted(deduped.values(), key=lambda x: x.get("published_ts", 0), reverse=True)
    return final_articles, sorted(statuses, key=lambda s: (s["region"], s["name"]))


class NewsStore:
    """Thread-safe store managing cached articles, saved video ideas, watchlist, and daily updates."""

    def __init__(self) -> None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._refreshing = False
        self.cache: Dict[str, Any] = self._load_json(
            CACHE_FILE,
            {
                "last_updated_iso": None,
                "last_updated_date": None,
                "articles": [],
                "sources_status": [],
            },
        )
        self.state: Dict[str, Any] = self._load_json(
            STATE_FILE,
            {
                "daily_hour": "07:30",
                "watchlist": ["Exosome", "PDRN", "RF Microneedling"],
                "saved_ideas": [],
            },
        )

    @staticmethod
    def _load_json(path: Path, default: Dict[str, Any]) -> Dict[str, Any]:
        if path.exists():
            try:
                return json.loads(path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                pass
        return dict(default)

    @staticmethod
    def _save_json(path: Path, payload: Dict[str, Any]) -> None:
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(path)

    def refresh_all(self) -> Dict[str, Any]:
        """Fetch all default and watchlist feeds concurrently and update cache."""
        with self._lock:
            if self._refreshing:
                return self.get_payload()
            self._refreshing = True
            watchlist = list(self.state.get("watchlist", []))

        try:
            feeds: List[FeedSource] = list(DEFAULT_FEEDS)
            for kw in watchlist:
                feeds.extend(build_watchlist_feeds(kw))
            final_articles, statuses = collect_and_dedupe_feeds(feeds)
            now_local = datetime.now()
            with self._lock:
                # Keep previous cached articles if every single feed failed (e.g., temporary offline)
                if final_articles or not self.cache.get("articles"):
                    self.cache["articles"] = final_articles
                self.cache["sources_status"] = statuses
                self.cache["last_updated_iso"] = now_local.isoformat(timespec="seconds")
                self.cache["last_updated_date"] = now_local.strftime("%Y-%m-%d")
                self._save_json(CACHE_FILE, self.cache)
                return self.get_payload()
        finally:
            with self._lock:
                self._refreshing = False

    def research_treatment(self, query: str, region: str = "both") -> Dict[str, Any]:
        """Run an on-demand live research query and return synthesized content intelligence."""
        clean_q = query.strip()
        if not clean_q:
            raise ValueError("Vui lòng nhập tên liệu trình hoặc hoạt chất cần research.")
        if region not in ("both", "intl", "vn"):
            region = "both"
        feeds = build_research_feeds(clean_q, region=region)
        articles, statuses = collect_and_dedupe_feeds(feeds)
        intelligence = build_treatment_intelligence(clean_q, articles, region=region)
        return {
            "query": clean_q,
            "region": region,
            "intelligence": intelligence,
            "articles": articles,
            "sources_status": statuses,
        }

    def should_run_daily_update(self) -> bool:
        """Return True if cache is empty or today's scheduled refresh time has passed without updating today."""
        with self._lock:
            today_str = datetime.now().strftime("%Y-%m-%d")
            last_date = self.cache.get("last_updated_date")
            if not self.cache.get("articles"):
                return True
            if last_date == today_str:
                return False
            daily_hour = self.state.get("daily_hour", "07:30")
            try:
                hh, mm = [int(p) for p in daily_hour.split(":")]
            except (ValueError, AttributeError):
                hh, mm = 7, 30
            now = datetime.now()
            scheduled_today = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
            return now >= scheduled_today

    def get_payload(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "categories": CATEGORIES,
                "articles": self.cache.get("articles", []),
                "sources_status": self.cache.get("sources_status", []),
                "last_updated_iso": self.cache.get("last_updated_iso"),
                "daily_hour": self.state.get("daily_hour", "07:30"),
                "watchlist": self.state.get("watchlist", []),
                "saved_ideas": self.state.get("saved_ideas", []),
                "is_refreshing": self._refreshing,
            }

    def add_idea(self, item: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            ideas: List[Dict[str, Any]] = self.state.setdefault("saved_ideas", [])
            existing = next((i for i in ideas if i.get("id") == item.get("id")), None)
            if existing:
                return existing
            idea = {
                "id": item.get("id") or make_id(item.get("title", "")),
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "source_name": item.get("source_name", ""),
                "category_id": item.get("category_id", "treatments"),
                "hook": item.get("hook", ""),
                "notes": item.get("notes", ""),
                "status": "idea",
                "saved_at": datetime.now().isoformat(timespec="seconds"),
            }
            ideas.insert(0, idea)
            self._save_json(STATE_FILE, self.state)
            return idea

    def update_idea(self, idea_id: str, patch: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        with self._lock:
            for idea in self.state.get("saved_ideas", []):
                if idea.get("id") == idea_id:
                    for field in ("status", "hook", "notes"):
                        if field in patch:
                            idea[field] = patch[field]
                    self._save_json(STATE_FILE, self.state)
                    return idea
            return None

    def delete_idea(self, idea_id: str) -> bool:
        with self._lock:
            ideas = self.state.get("saved_ideas", [])
            new_ideas = [i for i in ideas if i.get("id") != idea_id]
            if len(new_ideas) == len(ideas):
                return False
            self.state["saved_ideas"] = new_ideas
            self._save_json(STATE_FILE, self.state)
            return True

    def add_watchlist(self, keyword: str) -> List[str]:
        kw = keyword.strip()
        if not kw:
            return self.state.get("watchlist", [])
        with self._lock:
            wl = self.state.setdefault("watchlist", [])
            if kw.lower() not in [x.lower() for x in wl]:
                wl.append(kw)
                self._save_json(STATE_FILE, self.state)
            return list(wl)

    def remove_watchlist(self, keyword: str) -> List[str]:
        with self._lock:
            wl = self.state.get("watchlist", [])
            self.state["watchlist"] = [x for x in wl if x.lower() != keyword.lower()]
            self._save_json(STATE_FILE, self.state)
            return list(self.state["watchlist"])

    def update_settings(self, daily_hour: str) -> str:
        if not re.match(r"^\d{2}:\d{2}$", daily_hour.strip()):
            raise ValueError("Giờ cập nhật phải theo định dạng HH:MM (ví dụ 07:30).")
        with self._lock:
            self.state["daily_hour"] = daily_hour.strip()
            self._save_json(STATE_FILE, self.state)
            return self.state["daily_hour"]


STORE = NewsStore()


class RadarHandler(SimpleHTTPRequestHandler):
    """Serve static frontend assets and JSON API routes."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, directory=str(STATIC_DIR), **kwargs)

    def log_message(self, format: str, *args: Any) -> None:
        return  # Keep terminal output quiet

    def _send_json(self, status: int, data: Any) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/news":
            self._send_json(200, STORE.get_payload())
            return
        if parsed.path == "/api/health":
            self._send_json(200, {"ok": True, "last_updated_iso": STORE.cache.get("last_updated_iso")})
            return
        if parsed.path == "/":
            self.path = "/index.html"
        super().do_GET()

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        try:
            if parsed.path == "/api/refresh":
                payload = STORE.refresh_all()
                self._send_json(200, payload)
                return
            body = self._read_json_body()
            if parsed.path == "/api/research":
                result = STORE.research_treatment(body.get("query", ""), body.get("region", "both"))
                self._send_json(200, result)
                return
            if parsed.path == "/api/ideas":
                idea = STORE.add_idea(body)
                self._send_json(201, {"idea": idea, "saved_ideas": STORE.state.get("saved_ideas", [])})
                return
            if parsed.path == "/api/watchlist":
                wl = STORE.add_watchlist(body.get("keyword", ""))
                self._send_json(200, {"watchlist": wl})
                return
            if parsed.path == "/api/settings":
                hour = STORE.update_settings(body.get("daily_hour", "07:30"))
                self._send_json(200, {"daily_hour": hour})
                return
            self._send_json(404, {"error": "Endpoint not found"})
        except (json.JSONDecodeError, ValueError) as exc:
            self._send_json(400, {"error": str(exc)})

    def do_PATCH(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/ideas/"):
            idea_id = unquote(parsed.path.split("/api/ideas/", 1)[1])
            try:
                body = self._read_json_body()
                updated = STORE.update_idea(idea_id, body)
                if not updated:
                    self._send_json(404, {"error": "Idea not found"})
                    return
                self._send_json(200, {"idea": updated})
            except json.JSONDecodeError as exc:
                self._send_json(400, {"error": str(exc)})
            return
        self._send_json(404, {"error": "Endpoint not found"})

    def do_DELETE(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/ideas/"):
            idea_id = unquote(parsed.path.split("/api/ideas/", 1)[1])
            if STORE.delete_idea(idea_id):
                self._send_json(200, {"ok": True})
            else:
                self._send_json(404, {"error": "Idea not found"})
            return
        if parsed.path.startswith("/api/watchlist/"):
            kw = unquote(parsed.path.split("/api/watchlist/", 1)[1])
            wl = STORE.remove_watchlist(kw)
            self._send_json(200, {"watchlist": wl})
            return
        self._send_json(404, {"error": "Endpoint not found"})


CHECK_INTERVAL_SECONDS = 12 * 60 * 60  # 12 hours


def daily_scheduler_loop(stop_event: threading.Event) -> None:
    """Background loop checking every 12 hours whether the daily update should run."""
    while not stop_event.is_set():
        try:
            if STORE.should_run_daily_update():
                STORE.refresh_all()
        except Exception:
            pass
        stop_event.wait(CHECK_INTERVAL_SECONDS)


def main() -> None:
    port = int(os.environ.get("PORT", "8765"))
    default_host = "0.0.0.0" if "PORT" in os.environ else "127.0.0.1"
    host = os.environ.get("HOST", default_host)
    stop_event = threading.Event()
    scheduler = threading.Thread(target=daily_scheduler_loop, args=(stop_event,), daemon=True)
    scheduler.start()

    server = ThreadingHTTPServer((host, port), RadarHandler)
    print(f"SkinPulse Radar running at http://{host}:{port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        stop_event.set()
        server.server_close()


if __name__ == "__main__":
    main()
