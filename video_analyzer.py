"""Analyze skincare news items and generate video-marketing angles, hooks, and tags."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Tuple

KEYWORD_TAGS: List[Tuple[str, List[str]]] = [
    ("Exosome", ["exosome", "exosomes"]),
    ("PDRN / DNA cá hồi", ["pdrn", "salmon dna", "polynucleotide", "rejuran"]),
    ("RF Microneedling", ["microneedling", "rf microneedling", "morpheus8", "phi kim"]),
    ("Laser / HIFU", ["laser", "pico", "hifu", "ultherapy", "ipl", "co2"]),
    ("Chemical Peel", ["chemical peel", "peel da", "tca", "aha", "bha", "salicylic"]),
    ("Skin Booster / Meso", ["skin booster", "meso", "mesotherapy", "hyaluronic", "profhilo"]),
    ("Retinoids", ["retinol", "tretinoin", "retinal", "retinoid", "adapalene"]),
    ("Peptides", ["peptide", "peptides", "copper peptide"]),
    ("Nám & Sắc tố", ["melasma", "hyperpigmentation", "tranexamic", "niacinamide", "nám", "thâm"]),
    ("Phục hồi Barrier", ["skin barrier", "ceramide", "cica", "panthenol", "hàng rào da", "phục hồi"]),
    ("K-Beauty", ["k-beauty", "korean skincare", "glass skin", "seoul", "hàn quốc"]),
    ("Chống nắng / UV", ["sunscreen", "spf", "uv", "chống nắng"]),
    ("An toàn / FDA", ["fda", "warning", "recall", "burn", "complication", "biến chứng", "cảnh báo"]),
    ("AI & Beauty Tech", ["ai skin", "beauty tech", "skin analysis", "soi da", "device"]),
]

CATEGORY_RULES: List[Tuple[str, List[str]]] = [
    ("safety_myths", ["fda", "warning", "recall", "burn", "complication", "myth", "biến chứng", "cảnh báo", "lầm tưởng", "bỏng da", "tai biến", "cấm lưu hành", "kem trộn"]),
    ("treatments", ["exosome", "pdrn", "microneedling", "laser", "hifu", "ultherapy", "peel", "booster", "hydrafacial", "meso", "liệu trình", "clinic", "nâng cơ", "trẻ hóa", "tiêm", "thẩm mỹ", "da liễu"]),
    ("viral_trends", ["k-beauty", "korean skincare", "glass skin", "tiktok", "viral", "trend", "routine", "xu hướng", "chu trình", "làm đẹp", "bắt trend"]),
    ("industry", ["industry", "market", "launch", "beauty tech", "ai skin", "cosmeticsdesign", "acquisition", "report", "thị trường", "ra mắt", "thương hiệu", "doanh thu", "thiết bị"]),
    ("ingredients", ["retinol", "tretinoin", "peptide", "tranexamic", "niacinamide", "ceramide", "melasma", "pubmed", "study", "clinical", "dermatologist", "hoạt chất", "nám", "sắc tố", "phục hồi", "hàng rào da", "chống nắng"]),
]

VIDEO_TEMPLATES: Dict[str, Dict[str, str]] = {
    "treatments": {
        "format": "Giải mã Liệu trình / So sánh",
        "hook_prefix": "Quốc tế đang nói gì về",
        "visual": "Chèn ảnh cắt bài báo gốc + quay cận cảnh máy/quy trình vô khuẩn tại clinic + text so sánh ưu/nhược điểm.",
        "cta": "Comment 'SOI DA' hoặc đặt lịch để chuyên viên tư vấn liệu trình phù hợp nền da.",
    },
    "ingredients": {
        "format": "Fact-check Khoa học (30–45s)",
        "hook_prefix": "Nghiên cứu da liễu mới chỉ ra sự thật về",
        "visual": "Green-screen trích dẫn nguồn uy tín + minh họa cơ chế tác động trên mô hình da + gợi ý sản phẩm/liệu trình đi kèm.",
        "cta": "Lưu video để không dùng sai hoạt chất sau khi làm liệu trình chuyên sâu.",
    },
    "viral_trends": {
        "format": "Bắt Trend & Chuyên gia Reaction",
        "hook_prefix": "Trend làm đẹp đang viral bên Hàn/Mỹ này liệu có hợp da người Việt?",
        "visual": "Split-screen clip trend quốc tế + biểu cảm/nhận định chuyên môn + chấm điểm mức độ an toàn cho từng loại da.",
        "cta": "Bạn muốn team mình test hay bóc tách trend nào tiếp theo? Comment bên dưới nhé!",
    },
    "safety_myths": {
        "format": "Cảnh báo 3 Giây & Bảo vệ da",
        "hook_prefix": "Cảnh báo từ giới da liễu quốc tế mà ai hay đi chăm da cũng cần biết:",
        "visual": "Chữ lớn màu tương phản ở 2 giây đầu + liệt kê 3 dấu hiệu nhận biết sai lầm + hướng dẫn xử lý chuẩn y khoa.",
        "cta": "Gửi ngay cho người bạn hay tự peel/thử mẹo skincare tại nhà nhé!",
    },
    "industry": {
        "format": "Bản tin Xu hướng Ngành Làm đẹp",
        "hook_prefix": "Ngành làm đẹp thế giới tuần này có gì mới đáng chú ý?",
        "visual": "Nhịp dựng nhanh 1.5s/cảnh, chèn số liệu nổi bật và góc nhìn ứng dụng thực tế tại spa/clinic.",
        "cta": "Follow kênh để cập nhật tin tức làm đẹp quốc tế chọn lọc mỗi ngày.",
    },
    "vietnam": {
        "format": "Bản địa hóa / Góc nhìn Thị trường Việt",
        "hook_prefix": "Tin nóng cộng đồng làm đẹp Việt hôm nay:",
        "visual": "Nối mạch câu chuyện từ tin Việt Nam sang giải pháp chuyên sâu, nhấn mạnh khí hậu & cơ địa da người Việt.",
        "cta": "Nhắn tin để được tư vấn phác đồ cá nhân hóa theo tình trạng da hiện tại.",
    },
}


def extract_tags(text: str) -> List[str]:
    """Return matched skincare/treatment tags from title and summary."""
    lower = text.lower()
    tags: List[str] = []
    for label, keywords in KEYWORD_TAGS:
        if any(kw in lower for kw in keywords):
            tags.append(label)
        if len(tags) >= 4:
            break
    return tags


def classify_category(text: str, default_category: str, region: str) -> str:
    """Refine category using keyword rules across both international and Vietnamese articles."""
    lower = text.lower()
    for category_id, keywords in CATEGORY_RULES:
        if any(kw in lower for kw in keywords):
            return category_id
    return "treatments" if default_category == "vietnam" else default_category


def compute_video_score(item: Dict[str, Any], tags: List[str], category_id: str) -> int:
    """Score article suitability for short-form clinic/skincare marketing videos (50-99)."""
    score = 62
    if category_id in ("treatments", "safety_myths", "viral_trends"):
        score += 12
    elif category_id == "ingredients":
        score += 9
    score += min(len(tags) * 5, 16)

    published_ts = item.get("published_ts") or 0
    if published_ts:
        age_hours = max(0.0, (datetime.now(timezone.utc).timestamp() - published_ts) / 3600.0)
        if age_hours <= 24:
            score += 10
        elif age_hours <= 72:
            score += 5
    return min(99, score)


def build_video_brief(title: str, category_id: str, tags: List[str], source_name: str) -> Dict[str, str]:
    """Generate a structured Vietnamese video production brief for an article."""
    tpl = VIDEO_TEMPLATES.get(category_id, VIDEO_TEMPLATES["treatments"])
    focus = tags[0] if tags else "chăm sóc da chuyên sâu"

    if category_id == "viral_trends":
        hook = f"\"{tpl['hook_prefix']}\" — Góc nhìn từ {source_name} về {focus}."
    elif category_id == "safety_myths":
        hook = f"{tpl['hook_prefix']} Tránh rủi ro liên quan đến {focus}."
    else:
        hook = f"{tpl['hook_prefix']} {focus}? Điểm mấu chốt rút ra từ {source_name}."

    return {
        "format": tpl["format"],
        "hook": hook,
        "visual": tpl["visual"],
        "cta": tpl["cta"],
        "prompt": (
            f"Viết kịch bản video TikTok/Reels 45 giây cho thương hiệu clinic chăm sóc da chuyên sâu "
            f"dựa trên tin: '{title}' (Nguồn: {source_name}). "
            f"Định dạng: {tpl['format']}. "
            f"Gồm: Hook 3s gây tò mò -> Giải thích dễ hiểu cho khách hàng -> Liên hệ dịch vụ an toàn -> CTA."
        ),
    }


def detect_platform(item: Dict[str, Any]) -> str:
    """Identify whether an item came from YouTube, TikTok, Instagram, Facebook, or standard media."""
    source = (item.get("source_name") or "").lower()
    feed_id = (item.get("feed_id") or "").lower()
    url = (item.get("url") or "").lower()
    if "youtube" in source or "youtube" in feed_id or "yt_" in feed_id or "youtube.com" in url or "youtu.be" in url:
        return "youtube"
    if "tiktok" in source or "tiktok" in feed_id or "tiktok.com" in url:
        return "tiktok"
    if "instagram" in source or "instagram.com" in url:
        return "instagram"
    if "facebook" in source or "facebook.com" in url:
        return "facebook"
    return "article"


def enrich_article(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Attach tags, refined category, platform, video score, and video brief to a news item."""
    combined = f"{raw.get('title', '')} {raw.get('summary', '')}"
    tags = extract_tags(combined)
    category_id = classify_category(combined, raw.get("category_id", "treatments"), raw.get("region", "intl"))
    score = compute_video_score(raw, tags, category_id)
    brief = build_video_brief(raw.get("title", ""), category_id, tags, raw.get("source_name", "Quốc tế"))

    enriched = dict(raw)
    enriched["category_id"] = category_id
    enriched["platform"] = detect_platform(enriched)
    enriched["tags"] = tags
    enriched["video_score"] = score
    enriched["video_brief"] = brief
    return enriched


THEME_CLUSTERS: List[Tuple[str, str, List[str]]] = [
    (
        "Kết hợp đa liệu trình & Công nghệ thế hệ mới",
        "Xu hướng không đi đơn lẻ mà phối hợp thiết bị/hoạt chất để rút ngắn thời gian phục hồi.",
        ["combine", "new", "device", "launch", "exosome", "pdrn", "meso", "rf", "kết hợp", "thế hệ mới", "công nghệ mới"],
    ),
    (
        "Hiệu quả trẻ hóa, nâng cơ & cải thiện bề mặt da",
        "Trọng tâm truyền thông tập trung vào độ săn chắc, nâng cơ không phẫu thuật và kết quả thực tế.",
        ["lifting", "tightening", "rejuvenation", "collagen", "anti-aging", "firming", "melasma", "nâng cơ", "trẻ hóa", "nám", "cải thiện"],
    ),
    (
        "An toàn, Đau rát & Biến chứng cần tránh",
        "Người xem đặc biệt quan tâm mức độ đau, bỏng/tăng sắc tố sau làm và tiêu chuẩn máy chính hãng.",
        ["pain", "burn", "side effect", "safety", "fda", "warning", "risk", "complication", "đau", "biến chứng", "sưng", "bỏng", "an toàn", "tai biến"],
    ),
    (
        "Chi phí, Giá trị & So sánh lựa chọn",
        "Khách hàng cân nhắc 'đắt có xắt ra miếng không' và so sánh với các phương pháp thay thế.",
        ["cost", "price", "worth", "vs", "alternative", "review", "giá", "chi phí", "so sánh", "triệu", "có nên"],
    ),
    (
        "Quy trình chuẩn y khoa & Chăm sóc phục hồi",
        "Tập trung vào số buổi liệu trình, thời gian nghỉ dưỡng (downtime) và routine phục hồi sau làm.",
        ["aftercare", "recovery", "downtime", "session", "clinic", "dermatologist", "bác sĩ", "chuẩn y khoa", "phục hồi", "sau khi"],
    ),
    (
        "Tăng trưởng thị trường & Sức hút K-Beauty / Global",
        "Báo cáo thị trường thẩm mỹ nội khoa tăng trưởng mạnh tại Hàn Quốc, Mỹ và châu Á.",
        ["market", "billion", "growth", "korea", "seoul", "global", "hàn quốc", "thị trường", "xu hướng"],
    ),
]

CUSTOMER_CONCERN_RULES: List[Tuple[str, List[str], str]] = [
    (
        "Làm xong có đau, sưng hay biến chứng không?",
        ["pain", "burn", "swelling", "side effect", "risk", "complication", "đau", "sưng", "biến chứng", "bỏng", "rủi ro"],
        "Khách hàng thường sợ đau rát, bỏng da hoặc hóp má/tăng sắc tố nếu đi nhầm máy trôi nổi.",
    ),
    (
        "Giá cao có thực sự đáng tiền không? (Worth it?)",
        ["worth", "cost", "price", "expensive", "giá", "triệu", "chi phí", "có nên", "review"],
        "Tâm lý do dự giữa chi phí lớn tại clinic uy tín và các gói giá rẻ trên mạng.",
    ),
    (
        "Bao lâu thấy hiệu quả & cần làm mấy buổi?",
        ["result", "before", "after", "session", "long", "recovery", "hiệu quả", "bao lâu", "buổi", "phục hồi"],
        "Khách muốn biết timeline rõ ràng: ngay sau làm thấy gì, tuần thứ mấy đẹp nhất, giữ được bao lâu.",
    ),
    (
        "So sánh với các liệu trình khác thì nên chọn cái nào?",
        ["vs", "compare", "alternative", "better", "so sánh", "hay", "khác gì"],
        "Khách hay phân vân nên chọn liệu trình này hay công nghệ tương tự (vd: HIFU vs Ultherapy/RF, Pico vs Laser thường).",
    ),
]


def _pick_sample_titles(articles: List[Dict[str, Any]], keywords: List[str], limit: int = 2) -> List[Dict[str, str]]:
    """Select representative article titles matching a theme's keywords."""
    matched: List[Dict[str, str]] = []
    for art in articles:
        hay = f"{art.get('title', '')} {art.get('summary', '')}".lower()
        if any(kw in hay for kw in keywords):
            matched.append({"title": art.get("title", ""), "url": art.get("url", ""), "source": art.get("source_name", "")})
        if len(matched) >= limit:
            break
    return matched


def build_treatment_intelligence(query: str, articles: List[Dict[str, Any]], region: str = "both") -> Dict[str, Any]:
    """Synthesize hot issues, global focus, customer voice, and 6 ready-to-film content pillars."""
    q = query.strip()
    intl_articles = [a for a in articles if a.get("region") == "intl"]
    vn_articles = [a for a in articles if a.get("region") == "vn"]
    customer_articles = [
        a for a in articles if str(a.get("feed_id", "")).startswith("research_customer_")
    ]

    # 1. Hot issues ranked by occurrence in fetched articles
    hot_topics: List[Dict[str, Any]] = []
    for label, insight, keywords in THEME_CLUSTERS:
        hits = [
            a for a in articles
            if any(kw in f"{a.get('title', '')} {a.get('summary', '')}".lower() for kw in keywords)
        ]
        if hits:
            hot_topics.append(
                {
                    "topic": label,
                    "count": len(hits),
                    "insight": insight,
                    "examples": [
                        {"title": a["title"], "url": a["url"], "source": a["source_name"]}
                        for a in hits[:2]
                    ],
                }
            )
    hot_topics.sort(key=lambda x: x["count"], reverse=True)
    if not hot_topics and articles:
        hot_topics.append(
            {
                "topic": f"Truyền thông & Ứng dụng mới về {q}",
                "count": len(articles),
                "insight": f"Các nguồn tin đang tập trung giới thiệu hiệu quả và xu hướng sử dụng {q} tại clinic.",
                "examples": [
                    {"title": a["title"], "url": a["url"], "source": a["source_name"]}
                    for a in articles[:2]
                ],
            }
        )

    # 2. Global focus summary
    global_tags: Dict[str, int] = {}
    for a in intl_articles:
        for t in a.get("tags", []):
            global_tags[t] = global_tags.get(t, 0) + 1
    top_global_tags = [k for k, _ in sorted(global_tags.items(), key=lambda kv: kv[1], reverse=True)[:4]]
    top_intl_sources = []
    for a in intl_articles:
        src = a.get("source_name", "")
        if src and src not in top_intl_sources:
            top_intl_sources.append(src)
        if len(top_intl_sources) >= 4:
            break

    global_summary = {
        "article_count": len(intl_articles),
        "focus_tags": top_global_tags,
        "top_sources": top_intl_sources,
        "headline_takeaway": (
            f"Quốc tế đang nhắc nhiều về {q} gắn với {', '.join(top_global_tags[:3])}"
            if top_global_tags
            else f"Tìm thấy {len(intl_articles)} tin quốc tế liên quan đến {q} trong thời gian gần đây."
        ),
        "highlights": [
            {"title": a["title"], "url": a["url"], "source": a["source_name"]}
            for a in intl_articles[:3]
        ],
    }

    # 3. Customer voice & pain points
    concerns_found: List[Dict[str, Any]] = []
    search_pool = customer_articles or articles
    for question, keywords, angle in CUSTOMER_CONCERN_RULES:
        samples = _pick_sample_titles(search_pool, keywords, limit=2)
        if samples or len(concerns_found) < 2:
            concerns_found.append(
                {
                    "question": question,
                    "insight": angle,
                    "examples": samples,
                }
            )
    customer_summary = {
        "review_count": len(customer_articles),
        "concerns": concerns_found[:4],
        "highlights": [
            {"title": a["title"], "url": a["url"], "source": a["source_name"]}
            for a in customer_articles[:3]
        ],
    }

    # 4. Social media video & post signals (YouTube / Shorts, TikTok, Instagram, Facebook)
    yt_items = [a for a in articles if a.get("platform") == "youtube"]
    tt_items = [a for a in articles if a.get("platform") == "tiktok"]
    meta_items = [a for a in articles if a.get("platform") in ("instagram", "facebook")]
    social_pool = yt_items[:2] + tt_items[:2] + meta_items[:2]
    social_summary = {
        "youtube_count": len(yt_items),
        "tiktok_count": len(tt_items),
        "meta_count": len(meta_items),
        "highlights": [
            {
                "platform": a.get("platform", "social"),
                "title": a["title"],
                "url": a["url"],
                "source": a["source_name"],
            }
            for a in social_pool[:5]
        ],
    }

    # 4. Six ready-to-film Video Content Pillars
    top_hot_label = hot_topics[0]["topic"] if hot_topics else f"xu hướng mới về {q}"
    first_ref = articles[0]["title"] if articles else q
    second_ref = intl_articles[0]["title"] if intl_articles else first_ref
    third_ref = (customer_articles[0]["title"] if customer_articles else (vn_articles[0]["title"] if vn_articles else first_ref))

    content_pillars: List[Dict[str, Any]] = [
        {
            "id": f"pillar_trend_{q.lower()}",
            "pillar": "1. Tin Hot Quốc tế & Bắt Trend",
            "goal": "Kéo view tự nhiên, tạo cảm giác thương hiệu luôn cập nhật công nghệ mới nhất.",
            "hooks": [
                f"Thế giới đang rầm rộ cái gì mới về {q}? Xem hết 30 giây này để không bị lạc hậu!",
                f"Tại sao các clinic ở Hàn/Mỹ năm nay lại chuộng làm {q} theo cách mới này?",
            ],
            "outline": [
                f"0–3s (Hook): Chèn ảnh chụp bài báo quốc tế về {q}, nói thẳng điểm mới đang hot ({top_hot_label}).",
                f"3–25s (Thân bài): Tóm tắt 2 điểm thay đổi lớn so với cách làm cũ và lý do khách hàng quốc tế quan tâm.",
                f"25–40s (Kết & CTA): Liên hệ quy trình chuẩn tại clinic bên bạn + 'Comment {q.upper()} để nhận tư vấn miễn phí'.",
            ],
            "visuals": "Green-screen lướt bài báo quốc tế + quay cận cảnh máy/quy trình vô khuẩn tại phòng điều trị.",
            "caption": f"Cập nhật xu hướng {q} mới nhất từ thế giới! Bạn đã từng thử liệu trình này chưa? #{q.replace(' ', '')} #ChamSocDaChuyenSau #DaLieu",
            "reference": second_ref,
        },
        {
            "id": f"pillar_faq_{q.lower()}",
            "pillar": "2. Giải đáp Nỗi lo Khách hàng (Pain Point)",
            "goal": "Phá bỏ rào cản tâm lý trước khi khách quyết định đặt lịch.",
            "hooks": [
                f"Làm {q} có thật sự đau như lời đồn? Sự thật bác sĩ/chuyên viên ít nói hết cho bạn!",
                f"3 câu hỏi khách nào cũng hỏi trước khi chi tiền làm {q} — trả lời thẳng trong 1 phút.",
            ],
            "outline": [
                f"0–3s (Hook): Nêu đúng nỗi sợ lớn nhất của khách về {q} (đau, sưng, bỏng hay tốn tiền vô ích).",
                "3–25s (Thân bài): Giải thích nguyên nhân gây ra tác dụng phụ (máy giả, sai tầng năng lượng, tay nghề yếu) và cách bên bạn kiểm soát an toàn.",
                "25–40s (Kết & CTA): Cho xem cảm nhận khách thật sau làm + mời inbox đặt lịch soi da 1-1.",
            ],
            "visuals": "Quay dạng hỏi đáp (Q&A) 2 người hoặc text câu hỏi nổi bật trên màn hình + cận cảnh da ngay sau làm.",
            "caption": f"Đừng đi làm {q} nếu chưa biết 3 điều này để tránh tiền mất tật mang! #HoiDapLamDep #{q.replace(' ', '')}",
            "reference": third_ref,
        },
        {
            "id": f"pillar_myth_{q.lower()}",
            "pillar": "3. Cảnh báo & Phản biện Lầm tưởng",
            "goal": "Tăng tỷ lệ xem hết video (retention) và lượt lưu/chia sẻ.",
            "hooks": [
                f"Dừng ngay việc làm {q} giá rẻ nếu bạn thấy 2 dấu hiệu này!",
                f"Cảnh báo: Đừng tin quảng cáo {q} 1 lần đẹp vĩnh viễn — đây mới là sự thật.",
            ],
            "outline": [
                "0–3s (Hook): Câu khẳng định mạnh + chữ lớn màu đỏ/cam trên màn hình.",
                f"3–25s (Thân bài): Chỉ ra 2–3 sai lầm phổ biến hoặc rủi ro biến chứng khi làm {q} sai quy chuẩn y khoa.",
                "25–40s (Kết & CTA): Đưa checklist 3 bước chọn nơi làm uy tín + kêu gọi gửi video cho bạn bè đang tìm hiểu.",
            ],
            "visuals": "Nhịp dựng nhanh, chèn bảng so sánh 'Nơi làm chuẩn Y khoa vs Giá rẻ trôi nổi'.",
            "caption": f"Góc cảnh báo an toàn khi làm {q} — lưu lại ngay kẻo quên nhé! #CanhBaoLamDep #AnToanDaLieu",
            "reference": first_ref,
        },
        {
            "id": f"pillar_compare_{q.lower()}",
            "pillar": "4. So sánh Công nghệ & Combo Tối ưu",
            "goal": "Giúp khách phân vân biết chọn đúng dịch vụ và tăng giá trị đơn hàng (upsell combo).",
            "hooks": [
                f"Nên chọn {q} đơn lẻ hay kết hợp phục hồi chuyên sâu? So sánh thực tế trên 2 nền da.",
                f"{q} khác gì các liệu trình cùng tầm giá? Bảng chấm điểm chi tiết cho từng tình trạng da.",
            ],
            "outline": [
                f"0–3s (Hook): Chia đôi màn hình so sánh {q} với lựa chọn thay thế hoặc bản nâng cấp combo.",
                "3–25s (Thân bài): Chấm điểm theo 3 tiêu chí khách quan tâm nhất: Mức độ cải thiện – Độ đau/nghỉ dưỡng – Thời gian duy trì.",
                "25–40s (Kết & CTA): Chỉ rõ 'Da nào nên chọn A, da nào nên chọn B' + mời comment tình trạng da để tư vấn.",
            ],
            "visuals": "Split-screen bảng so sánh 3 tiêu chí + ảnh mô phỏng cấu trúc da.",
            "caption": f"Đừng chọn mù quáng, hãy xem hết bảng so sánh về {q} trước khi đặt lịch! #{q.replace(' ', '')} #SkincareClinic",
            "reference": second_ref,
        },
        {
            "id": f"pillar_science_{q.lower()}",
            "pillar": "5. Giải mã Khoa học & Chăm da sau làm",
            "goal": "Xây dựng uy tín chuyên môn chuẩn y khoa cho thương hiệu.",
            "hooks": [
                f"Cơ chế thật sự bên dưới da khi bạn làm {q} diễn ra thế nào?",
                f"Làm {q} xong mà bôi sai hoạt chất này thì coi chừng mất hết hiệu quả!",
            ],
            "outline": [
                f"0–3s (Hook): Đặt câu hỏi tò mò về cơ chế hoặc routine chăm da sau {q}.",
                "3–25s (Thân bài): Giải thích bằng ngôn ngữ bình dân dễ hiểu (không quá học thuật) + chỉ rõ hoạt chất nên dùng / nên kiêng 7 ngày đầu.",
                "25–40s (Kết & CTA): Tặng checklist chăm da sau liệu trình khi nhắn tin hoặc lưu video.",
            ],
            "visuals": "Đồ họa minh họa tầng da + quay bàn sản phẩm phục hồi (Ceramide, B5, chống nắng).",
            "caption": f"50% kết quả của {q} đến từ cách bạn chăm da sau khi bước ra khỏi clinic! #PhucHoiDa #Aftercare",
            "reference": first_ref,
        },
        {
            "id": f"pillar_conversion_{q.lower()}",
            "pillar": "6. Case Study Thực tế & Kéo Inbox",
            "goal": "Chuyển đổi trực tiếp người xem thành khách nhắn tin đặt lịch.",
            "hooks": [
                f"Khách hàng da mỏng yếu/nám lâu năm đi làm {q} sau 14 ngày sẽ thay đổi ra sao?",
                f"Trọn vẹn 1 buổi làm {q} chuẩn y khoa tại clinic bên mình có gì khác biệt?",
            ],
            "outline": [
                "0–3s (Hook): Quay kết quả cận cảnh (hoặc tình trạng da trước khi làm dưới máy soi da).",
                f"3–25s (Thân bài): Đi qua 3 bước chính trong buổi làm {q}: Thăm khám soi da → Thực hiện thông số cá nhân hóa → Điện di/làm dịu phục hồi.",
                "25–40s (Kết & CTA): Hiện ưu đãi trải nghiệm/soi da miễn phí tuần này + hướng dẫn bấm nút nhắn tin.",
            ],
            "visuals": "Vlog POV góc nhìn khách hàng bước vào clinic, máy soi da, ánh sáng tự nhiên không filter ảo.",
            "caption": f"Minh bạch từng bước trong 1 buổi {q} chuẩn y khoa. Inbox để được kiểm tra da miễn phí nhé! #ClinicVlog #{q.replace(' ', '')}",
            "reference": third_ref,
        },
    ]

    return {
        "query": q,
        "region": region,
        "total_articles": len(articles),
        "intl_count": len(intl_articles),
        "vn_count": len(vn_articles),
        "hot_topics": hot_topics[:4],
        "global_summary": global_summary,
        "customer_summary": customer_summary,
        "social_summary": social_summary,
        "content_pillars": content_pillars,
    }
