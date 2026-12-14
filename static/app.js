const state = {
  categories: [],
  articles: [],
  sourcesStatus: [],
  savedIdeas: [],
  watchlist: [],
  lastUpdatedIso: null,
  dailyHour: "07:30",
  selectedMarket: null, // null = Landing Gate | "intl" | "vn" | "all"
  activeCategory: "all",
  region: "all",
  hours: 168,
  platform: "all",
  sort: "newest",
  search: "",
  focusOnly: false,
  activeResearch: null,
  showResearchRefs: false,
  autoTriedFirstFetch: false,
};

const els = {
  marketGate: document.getElementById("marketGate"),
  detailWorkspace: document.getElementById("detailWorkspace"),
  gateCountIntl: document.getElementById("gateCountIntl"),
  gateCountVn: document.getElementById("gateCountVn"),
  gateCountAll: document.getElementById("gateCountAll"),
  enterAllMarketsBtn: document.getElementById("enterAllMarketsBtn"),
  backToMarketsBtn: document.getElementById("backToMarketsBtn"),
  activeMarketBadge: document.getElementById("activeMarketBadge"),
  activeMarketTitle: document.getElementById("activeMarketTitle"),
  researchForm: document.getElementById("researchForm"),
  researchInput: document.getElementById("researchInput"),
  researchRegion: document.getElementById("researchRegion"),
  researchBtn: document.getElementById("researchBtn"),
  quickResearchPills: document.getElementById("quickResearchPills"),
  researchActions: document.getElementById("researchActions"),
  pinWatchlistBtn: document.getElementById("pinWatchlistBtn"),
  exitResearchBtn: document.getElementById("exitResearchBtn"),
  focusModeBtn: document.getElementById("focusModeBtn"),
  categoryTabs: document.getElementById("categoryTabs"),
  categoryBanner: document.getElementById("categoryBanner"),
  timeFilters: document.getElementById("timeFilters"),
  platformFilters: document.getElementById("platformFilters"),
  sortSelect: document.getElementById("sortSelect"),
  searchInput: document.getElementById("searchInput"),
  feedTitle: document.getElementById("feedTitle"),
  feedCount: document.getElementById("feedCount"),
  offlineNotice: document.getElementById("offlineNotice"),
  intelligencePanel: document.getElementById("intelligencePanel"),
  refsToggleBar: document.getElementById("refsToggleBar"),
  toggleRefsBtn: document.getElementById("toggleRefsBtn"),
  newsList: document.getElementById("newsList"),
  ideasList: document.getElementById("ideasList"),
  ideaCount: document.getElementById("ideaCount"),
  topIdeaCount: document.getElementById("topIdeaCount"),
  drawerIdeaCount: document.getElementById("drawerIdeaCount"),
  openIdeasBtn: document.getElementById("openIdeasBtn"),
  closeIdeasBtn: document.getElementById("closeIdeasBtn"),
  ideasDrawer: document.getElementById("ideasDrawer"),
  ideasDrawerBackdrop: document.getElementById("ideasDrawerBackdrop"),
  drawerIdeasList: document.getElementById("drawerIdeasList"),
  watchlistForm: document.getElementById("watchlistForm"),
  watchlistInput: document.getElementById("watchlistInput"),
  watchlistTags: document.getElementById("watchlistTags"),
  sourcesList: document.getElementById("sourcesList"),
  lastUpdatedText: document.getElementById("lastUpdatedText"),
  refreshBtn: document.getElementById("refreshBtn"),
  dailyHourInput: document.getElementById("dailyHourInput"),
  saveHourBtn: document.getElementById("saveHourBtn"),
  toast: document.getElementById("toast"),
};

const LOCAL_STORAGE_KEY = "skinpulse_radar_prefs_v1";

function loadLocalPrefs() {
  try {
    const raw = localStorage.getItem(LOCAL_STORAGE_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

function saveLocalPrefs() {
  try {
    localStorage.setItem(
      LOCAL_STORAGE_KEY,
      JSON.stringify({
        savedIdeas: state.savedIdeas,
        watchlist: state.watchlist,
        dailyHour: state.dailyHour,
      })
    );
  } catch {
    // Ignore storage quota or private browsing errors
  }
}

async function syncLocalPrefsToServer(serverPayload) {
  const local = loadLocalPrefs();
  if (!local) {
    saveLocalPrefs();
    return;
  }

  let needRefresh = false;

  // Restore saved ideas if server memory reset after Render sleep
  if (Array.isArray(local.savedIdeas) && local.savedIdeas.length > 0) {
    const serverIds = new Set((serverPayload.saved_ideas || []).map((i) => i.id));
    const missing = local.savedIdeas.filter((i) => i && i.id && !serverIds.has(i.id));
    for (const idea of missing) {
      try {
        await api("/api/ideas", { method: "POST", body: JSON.stringify(idea) });
        if (idea.status !== "idea" || idea.notes) {
          await api(`/api/ideas/${encodeURIComponent(idea.id)}`, {
            method: "PATCH",
            body: JSON.stringify({ status: idea.status, notes: idea.notes || "" }),
          });
        }
      } catch {
        // Keep local copy even if sync request fails
      }
    }
    const mergedMap = new Map();
    for (const item of [...local.savedIdeas, ...(serverPayload.saved_ideas || [])]) {
      if (item && item.id && !mergedMap.has(item.id)) mergedMap.set(item.id, item);
    }
    state.savedIdeas = Array.from(mergedMap.values());
  }

  // Restore custom watchlist if server reset to defaults
  if (Array.isArray(local.watchlist)) {
    const serverSet = new Set((serverPayload.watchlist || []).map((k) => k.toLowerCase()));
    const localSet = new Set(local.watchlist.map((k) => k.toLowerCase()));
    const sameWatchlist =
      serverSet.size === localSet.size && [...localSet].every((k) => serverSet.has(k));

    if (!sameWatchlist) {
      for (const kw of serverPayload.watchlist || []) {
        if (!localSet.has(kw.toLowerCase())) {
          await api(`/api/watchlist/${encodeURIComponent(kw)}`, { method: "DELETE" }).catch(() => {});
          needRefresh = true;
        }
      }
      for (const kw of local.watchlist) {
        if (!serverSet.has(kw.toLowerCase())) {
          await api("/api/watchlist", { method: "POST", body: JSON.stringify({ keyword: kw }) }).catch(() => {});
          needRefresh = true;
        }
      }
      state.watchlist = [...local.watchlist];
    }
  }

  if (local.dailyHour && local.dailyHour !== serverPayload.daily_hour) {
    await api("/api/settings", {
      method: "POST",
      body: JSON.stringify({ daily_hour: local.dailyHour }),
    }).catch(() => {});
    state.dailyHour = local.dailyHour;
    els.dailyHourInput.value = local.dailyHour;
  }

  saveLocalPrefs();
  if (needRefresh && state.articles.length > 0) {
    await refreshNews();
  }
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text ?? "";
  return div.innerHTML;
}

function showToast(msg) {
  els.toast.textContent = msg;
  els.toast.classList.remove("hidden");
  clearTimeout(showToast._timer);
  showToast._timer = setTimeout(() => els.toast.classList.add("hidden"), 2600);
}

function formatRelativeTime(ts) {
  if (!ts) return "Vừa xong";
  const diffSec = Math.max(0, Math.floor(Date.now() / 1000) - ts);
  const mins = Math.floor(diffSec / 60);
  if (mins < 60) return `${mins || 1} phút trước`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs} giờ trước`;
  const days = Math.floor(hrs / 24);
  return `${days} ngày trước`;
}

function formatUpdatedLabel(iso) {
  if (!iso) return "Chưa cập nhật hôm nay";
  const dt = new Date(iso);
  if (Number.isNaN(dt.getTime())) return iso;
  return `Cập nhật: ${dt.toLocaleString("vi-VN", {
    hour: "2-digit",
    minute: "2-digit",
    day: "2-digit",
    month: "2-digit",
  })}`;
}

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.error || "Có lỗi xảy ra");
  }
  return data;
}

function applyPayload(payload) {
  state.categories = payload.categories || [];
  state.articles = payload.articles || [];
  state.sourcesStatus = payload.sources_status || [];
  state.savedIdeas = payload.saved_ideas || [];
  state.watchlist = payload.watchlist || [];
  state.lastUpdatedIso = payload.last_updated_iso || null;
  state.dailyHour = payload.daily_hour || "07:30";
  els.dailyHourInput.value = state.dailyHour;
  els.lastUpdatedText.textContent = formatUpdatedLabel(state.lastUpdatedIso);
}

function getMarketArticles() {
  if (state.activeResearch) return state.activeResearch.articles;
  if (!state.selectedMarket || state.selectedMarket === "all") return state.articles;
  return state.articles.filter((a) => a.region === state.selectedMarket);
}

function getFilteredArticles() {
  const nowSec = Math.floor(Date.now() / 1000);
  const query = state.search.trim().toLowerCase();
  const baseArticles = getMarketArticles();
  const watchTerms = state.watchlist.map((w) => w.trim().toLowerCase()).filter(Boolean);

  const list = baseArticles.filter((art) => {
    if (!state.activeResearch && state.activeCategory !== "all" && art.category_id !== state.activeCategory) {
      return false;
    }
    if (!state.activeResearch && state.focusOnly) {
      const hayWatch = `${art.title} ${art.summary} ${art.feed_name || ""} ${(art.tags || []).join(" ")}`.toLowerCase();
      const fromWatchFeed = String(art.feed_id || "").startsWith("watch_");
      const matchesWatchTerm = watchTerms.some((kw) => hayWatch.includes(kw));
      if (!fromWatchFeed && !matchesWatchTerm) return false;
    }
    if (state.platform === "social") {
      if (!["youtube", "tiktok", "instagram", "facebook"].includes(art.platform)) return false;
    } else if (state.platform === "article") {
      if (["youtube", "tiktok", "instagram", "facebook"].includes(art.platform)) return false;
    }
    if (state.hours > 0 && art.published_ts) {
      const ageHours = (nowSec - art.published_ts) / 3600;
      if (ageHours > state.hours) return false;
    }
    if (query) {
      const hay = `${art.title} ${art.summary} ${art.source_name} ${(art.tags || []).join(" ")}`.toLowerCase();
      if (!hay.includes(query)) return false;
    }
    return true;
  });

  if (state.sort === "score") {
    list.sort((a, b) => (b.video_score || 0) - (a.video_score || 0) || (b.published_ts || 0) - (a.published_ts || 0));
  } else {
    list.sort((a, b) => (b.published_ts || 0) - (a.published_ts || 0));
  }
  return list;
}

function renderMarketGate() {
  const intlCount = state.articles.filter((a) => a.region === "intl").length;
  const vnCount = state.articles.filter((a) => a.region === "vn").length;
  els.gateCountIntl.textContent = `${intlCount} tin`;
  els.gateCountVn.textContent = `${vnCount} tin`;
  els.gateCountAll.textContent = String(state.articles.length);

  const inDetail = Boolean(state.selectedMarket);
  els.marketGate.classList.toggle("hidden", inDetail);
  els.detailWorkspace.classList.toggle("hidden", !inDetail);

  if (!inDetail) return;

  if (state.selectedMarket === "intl") {
    els.activeMarketBadge.textContent = "Quốc tế · EN";
    els.activeMarketBadge.className = "badge badge-region-intl";
    els.activeMarketTitle.textContent = "Đang research: Thị trường Quốc tế";
  } else if (state.selectedMarket === "vn") {
    els.activeMarketBadge.textContent = "Việt Nam · VI";
    els.activeMarketBadge.className = "badge badge-region-vn";
    els.activeMarketTitle.textContent = "Đang research: Thị trường Việt Nam";
  } else {
    els.activeMarketBadge.textContent = "Quốc tế & VN";
    els.activeMarketBadge.className = "badge badge-cat";
    els.activeMarketTitle.textContent = "Đang research: Tất cả thị trường";
  }

  document.querySelectorAll(".market-switch-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.switchRegion === state.selectedMarket);
  });
}

function renderCategories() {
  const marketArticles = getMarketArticles();
  const counts = { all: marketArticles.length };
  for (const c of state.categories) counts[c.id] = 0;
  for (const a of marketArticles) {
    counts[a.category_id] = (counts[a.category_id] || 0) + 1;
  }

  const tabs = [
    `<button class="cat-tab ${state.activeCategory === "all" ? "active" : ""}" data-cat="all" type="button">
      Tất cả chuyên mục <span class="tab-count">${counts.all}</span>
    </button>`,
    ...state.categories.map(
      (c) => `<button class="cat-tab ${state.activeCategory === c.id ? "active" : ""}" data-cat="${escapeHtml(c.id)}" type="button">
        ${escapeHtml(c.short_name)} <span class="tab-count">${counts[c.id] || 0}</span>
      </button>`
    ),
  ];
  els.categoryTabs.innerHTML = tabs.join("");

  if (state.activeResearch) {
    els.researchActions.classList.remove("hidden");
    els.feedTitle.textContent = `Kết quả Research: "${state.activeResearch.query}"`;
  } else {
    els.researchActions.classList.add("hidden");
  }

  if (state.activeCategory === "all") {
    const marketName =
      state.selectedMarket === "intl"
        ? "Thị trường Quốc tế"
        : state.selectedMarket === "vn"
          ? "Thị trường Việt Nam"
          : "Quốc tế & Việt Nam";
    els.categoryBanner.innerHTML = `
      <div>
        <h2>5 nhóm tin chiến lược tại ${escapeHtml(marketName)}</h2>
        <p>Chọn từng chuyên mục phía trên để lọc nhanh theo mục tiêu làm video: kéo khách liệu trình, xây uy tín khoa học, bắt trend hay hook cảnh báo.</p>
      </div>
      <div class="format-pills">
        <span class="format-pill">Reels / TikTok 30–60s</span>
        <span class="format-pill">YouTube Shorts</span>
        <span class="format-pill">Cập nhật hằng ngày</span>
      </div>
    `;
    if (!state.activeResearch) {
      els.feedTitle.textContent = state.focusOnly
        ? `Liệu trình của tôi · ${marketName}`
        : `Bản tin ${marketName}`;
    }
  } else {
    const cat = state.categories.find((c) => c.id === state.activeCategory);
    if (cat) {
      els.categoryBanner.innerHTML = `
        <div>
          <h2>${escapeHtml(cat.name)}</h2>
          <p>${escapeHtml(cat.description)} <strong>Giá trị:</strong> ${escapeHtml(cat.why_it_matters)}</p>
        </div>
        <div class="format-pills">
          ${cat.video_formats.map((f) => `<span class="format-pill">${escapeHtml(f)}</span>`).join("")}
        </div>
      `;
      if (!state.activeResearch) {
        els.feedTitle.textContent = cat.name;
      }
    }
  }
}

function platformBadgeHtml(platform) {
  if (platform === "youtube") return `<span class="badge badge-yt">YouTube / Shorts</span>`;
  if (platform === "tiktok") return `<span class="badge badge-tt">TikTok</span>`;
  if (platform === "instagram") return `<span class="badge badge-meta">Instagram</span>`;
  if (platform === "facebook") return `<span class="badge badge-meta">Facebook</span>`;
  return "";
}

function renderIntelligence() {
  if (!state.activeResearch || !state.activeResearch.intelligence) {
    els.intelligencePanel.classList.add("hidden");
    els.intelligencePanel.innerHTML = "";
    els.refsToggleBar.classList.add("hidden");
    els.newsList.classList.remove("hidden");
    return;
  }

  const intel = state.activeResearch.intelligence;
  const hotItems = (intel.hot_topics || [])
    .map((h) => {
      const firstEx = (h.examples || [])[0];
      return `
        <li>
          <strong>${escapeHtml(h.topic)}</strong> (${h.count} bài)
          <span class="intel-sub">${escapeHtml(h.insight)}</span>
          ${firstEx ? `<a class="intel-link" href="${escapeHtml(firstEx.url)}" target="_blank" rel="noopener noreferrer">↗ ${escapeHtml(firstEx.title)}</a>` : ""}
        </li>
      `;
    })
    .join("");

  const gs = intel.global_summary || {};
  const globalItems = (gs.highlights || [])
    .map(
      (g) => `
      <li>
        <a class="intel-link" href="${escapeHtml(g.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(g.title)}</a>
        <span class="intel-sub">Nguồn: ${escapeHtml(g.source)}</span>
      </li>
    `
    )
    .join("");

  const cs = intel.customer_summary || {};
  const concernItems = (cs.concerns || [])
    .map((c) => {
      const ex = (c.examples || [])[0];
      return `
        <li>
          <strong>${escapeHtml(c.question)}</strong>
          <span class="intel-sub">${escapeHtml(c.insight)}</span>
          ${ex ? `<a class="intel-link" href="${escapeHtml(ex.url)}" target="_blank" rel="noopener noreferrer">↗ ${escapeHtml(ex.title)}</a>` : ""}
        </li>
      `;
    })
    .join("");

  const ss = intel.social_summary || {};
  const socialItems = (ss.highlights || [])
    .map(
      (s) => `
      <li>
        ${platformBadgeHtml(s.platform)}
        <a class="intel-link" href="${escapeHtml(s.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(s.title)}</a>
      </li>
    `
    )
    .join("");

  const savedSet = new Set(state.savedIdeas.map((i) => i.id));
  const pillarCards = (intel.content_pillars || [])
    .map((p) => {
      const isSaved = savedSet.has(p.id);
      const hooksHtml = (p.hooks || []).map((hk) => `<li>"${escapeHtml(hk)}"</li>`).join("");
      const outlineHtml = (p.outline || []).map((st) => `<li>${escapeHtml(st)}</li>`).join("");
      return `
        <article class="pillar-card" data-pillar-id="${escapeHtml(p.id)}">
          <h4 class="pillar-title">${escapeHtml(p.pillar)}</h4>
          <p class="pillar-goal">Mục tiêu: ${escapeHtml(p.goal)}</p>

          <div class="pillar-block">
            <strong>Gợi ý Hook 3s mở đầu:</strong>
            <ul>${hooksHtml}</ul>
          </div>

          <div class="pillar-block">
            <strong>Sườn kịch bản chi tiết:</strong>
            <ol>${outlineHtml}</ol>
          </div>

          <div class="pillar-block">
            <p style="margin:0 0 4px;"><strong>Gợi ý cảnh quay:</strong> ${escapeHtml(p.visuals)}</p>
            <p style="margin:0;"><strong>Caption &amp; Hashtag:</strong> ${escapeHtml(p.caption)}</p>
          </div>

          <div class="pillar-actions">
            <button class="btn btn-secondary btn-sm save-pillar-btn" data-pillar-id="${escapeHtml(p.id)}" type="button" ${isSaved ? "disabled" : ""}>
              ${isSaved ? "Đã lưu vào Kho Ý Tưởng" : "+ Lưu Content này"}
            </button>
            <button class="btn btn-ghost btn-sm copy-pillar-btn" data-pillar-id="${escapeHtml(p.id)}" type="button">
              Copy Toàn bộ Kịch bản
            </button>
          </div>
        </article>
      `;
    })
    .join("");

  els.intelligencePanel.classList.remove("hidden");
  els.intelligencePanel.innerHTML = `
    <div class="intel-grid">
      <div class="intel-card">
        <h3>1. Vấn đề đang HOT về ${escapeHtml(intel.query)}</h3>
        <ul class="intel-list">${hotItems || "<li>Chưa đủ dữ liệu nổi bật.</li>"}</ul>
      </div>

      <div class="intel-card">
        <h3>2. Thế giới đang quan tâm gì?</h3>
        <p class="panel-desc" style="margin-bottom:8px;">${escapeHtml(gs.headline_takeaway || "")}</p>
        <ul class="intel-list">${globalItems || "<li>Chưa có bài quốc tế khớp bộ lọc.</li>"}</ul>
      </div>

      <div class="intel-card intel-clay">
        <h3>3. Khách hàng đang nói &amp; lo gì?</h3>
        <ul class="intel-list">${concernItems || "<li>Chưa ghi nhận thắc mắc nổi bật.</li>"}</ul>
      </div>

      <div class="intel-card intel-clay">
        <h3>4. YouTube / TikTok / Meta đang đăng gì?</h3>
        <p class="panel-desc" style="margin-bottom:8px;">
          Tìm thấy trong dữ liệu công khai: <strong>${ss.youtube_count || 0}</strong> YouTube · <strong>${ss.tiktok_count || 0}</strong> TikTok · <strong>${ss.meta_count || 0}</strong> Facebook/IG
        </p>
        <ul class="intel-list">${socialItems || "<li>Chưa có bài mạng xã hội công khai khớp từ khóa này.</li>"}</ul>
      </div>
    </div>

    <div class="pillars-section-head">
      <h3>6 Mục Ý Tưởng Content Sẵn Quay cho "${escapeHtml(intel.query)}"</h3>
      <span class="count-pill">Bấm Lưu hoặc Copy để quay ngay</span>
    </div>
    <div class="pillar-grid">${pillarCards}</div>
  `;

  const refCount = getFilteredArticles().length;
  els.refsToggleBar.classList.remove("hidden");
  els.toggleRefsBtn.textContent = state.showResearchRefs
    ? `Thu gọn ${refCount} bài tham khảo ↑`
    : `Mở xem ${refCount} bài viết tham khảo ↓`;
  els.newsList.classList.toggle("hidden", !state.showResearchRefs);
}

function renderNews() {
  const items = getFilteredArticles();
  els.feedCount.textContent = `${items.length} tin`;

  const failedSources = state.sourcesStatus.filter((s) => s.status === "error");
  if (state.articles.length === 0 && failedSources.length > 0) {
    els.offlineNotice.classList.remove("hidden");
    els.offlineNotice.textContent =
      "Hiện chưa kéo được tin mới từ internet (có thể máy đang offline hoặc nguồn tạm gián đoạn). Hãy kiểm tra mạng và bấm 'Cập nhật tin ngay'.";
  } else if (failedSources.length > 0 && failedSources.length === state.sourcesStatus.length) {
    els.offlineNotice.classList.remove("hidden");
    els.offlineNotice.textContent =
      "Không kết nối được nguồn tin mới trong lần tải vừa rồi — đang hiển thị dữ liệu đã lưu trước đó.";
  } else {
    els.offlineNotice.classList.add("hidden");
  }

  if (items.length === 0) {
    els.newsList.innerHTML = `
      <div class="empty-state">
        Không có bài nào khớp bộ lọc hiện tại. Thử chuyển mốc thời gian sang <strong>Tất cả</strong> hoặc bấm <strong>Cập nhật tin ngay</strong>.
      </div>
    `;
    return;
  }

  const catLookup = Object.fromEntries(state.categories.map((c) => [c.id, c.short_name]));
  const savedSet = new Set(state.savedIdeas.map((i) => i.id));

  els.newsList.innerHTML = items
    .map((art) => {
      const brief = art.video_brief || {};
      const isSaved = savedSet.has(art.id);
      const regionLabel = art.region === "vn" ? "Việt Nam" : "Quốc tế";
      const regionClass = art.region === "vn" ? "badge-region-vn" : "badge-region-intl";
      const tagsHtml = (art.tags || []).map((t) => `<span class="tag">#${escapeHtml(t)}</span>`).join("");

      return `
        <article class="news-card" data-id="${escapeHtml(art.id)}">
          <div class="card-meta">
            <div class="meta-left">
              <span class="badge badge-cat">${escapeHtml(catLookup[art.category_id] || art.category_id)}</span>
              <span class="badge ${regionClass}">${regionLabel}</span>
              ${platformBadgeHtml(art.platform)}
              <strong>${escapeHtml(art.source_name)}</strong>
              <span>• ${escapeHtml(formatRelativeTime(art.published_ts))}</span>
            </div>
            <span class="score-pill" title="Mức độ phù hợp để làm video ngắn">Video ${art.video_score || 70}/100</span>
          </div>

          <h3 class="news-title">
            <a href="${escapeHtml(art.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(art.title)}</a>
          </h3>

          ${art.summary ? `<p class="news-summary">${escapeHtml(art.summary)}</p>` : ""}
          ${tagsHtml ? `<div class="tag-row">${tagsHtml}</div>` : ""}

          <div class="video-box">
            <div class="video-box-head">
              <span>Đề xuất làm video: ${escapeHtml(brief.format || "Explainer")}</span>
            </div>
            <p><strong>Hook 3s:</strong> ${escapeHtml(brief.hook || "")}</p>
            <p><strong>Cảnh quay (Visual):</strong> ${escapeHtml(brief.visual || "")}</p>
            <p><strong>CTA:</strong> ${escapeHtml(brief.cta || "")}</p>
          </div>

          <div class="card-actions">
            <button class="btn btn-secondary btn-sm save-idea-btn" data-id="${escapeHtml(art.id)}" type="button" ${isSaved ? "disabled" : ""}>
              ${isSaved ? "Đã lưu vào Kho Ý Tưởng" : "+ Lưu làm Video"}
            </button>
            <button class="btn btn-ghost btn-sm copy-prompt-btn" data-id="${escapeHtml(art.id)}" type="button">
              Copy Prompt Kịch bản
            </button>
            <a class="btn btn-ghost btn-sm" href="${escapeHtml(art.url)}" target="_blank" rel="noopener noreferrer">
              Mở bài gốc ↗
            </a>
          </div>
        </article>
      `;
    })
    .join("");
}

function renderIdeas() {
  const countStr = String(state.savedIdeas.length);
  els.ideaCount.textContent = countStr;
  els.topIdeaCount.textContent = countStr;
  els.drawerIdeaCount.textContent = countStr;

  const html =
    state.savedIdeas.length === 0
      ? `<p class="panel-desc">Chưa có ý tưởng nào được lưu. Bấm <strong>+ Lưu làm Video</strong> ở bất kỳ tin nào.</p>`
      : state.savedIdeas
          .map(
            (idea) => `
      <div class="idea-card" data-idea-id="${escapeHtml(idea.id)}">
        <p class="idea-card-title">
          <a href="${escapeHtml(idea.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(idea.title)}</a>
        </p>
        <input class="idea-note" type="text" value="${escapeHtml(idea.notes || idea.hook || "")}" placeholder="Ghi chú hook / góc quay..." data-idea-note="${escapeHtml(idea.id)}" />
        <div class="idea-controls">
          <select data-idea-status="${escapeHtml(idea.id)}">
            <option value="idea" ${idea.status === "idea" ? "selected" : ""}>Ý tưởng</option>
            <option value="scripting" ${idea.status === "scripting" ? "selected" : ""}>Viết kịch bản</option>
            <option value="filming" ${idea.status === "filming" ? "selected" : ""}>Đang quay</option>
            <option value="published" ${idea.status === "published" ? "selected" : ""}>Đã đăng</option>
          </select>
          <button class="btn btn-ghost btn-sm remove-idea-btn" data-idea-id="${escapeHtml(idea.id)}" type="button">Xóa</button>
        </div>
      </div>
    `
          )
          .join("");

  els.ideasList.innerHTML = html;
  els.drawerIdeasList.innerHTML = html;
}

function toggleIdeasDrawer(open) {
  els.ideasDrawer.classList.toggle("hidden", !open);
  els.ideasDrawerBackdrop.classList.toggle("hidden", !open);
}

function renderWatchlist() {
  if (state.watchlist.length === 0) {
    els.watchlistTags.innerHTML = `<span class="panel-desc">Chưa có từ khóa riêng.</span>`;
    return;
  }
  els.watchlistTags.innerHTML = state.watchlist
    .map(
      (kw) => `<span class="watch-chip">${escapeHtml(kw)} <button type="button" data-remove-kw="${escapeHtml(kw)}" aria-label="Xóa ${escapeHtml(kw)}">×</button></span>`
    )
    .join("");
}

function renderSources() {
  const list =
    state.selectedMarket && state.selectedMarket !== "all"
      ? state.sourcesStatus.filter((s) => s.region === state.selectedMarket)
      : state.sourcesStatus;
  if (list.length === 0) {
    els.sourcesList.innerHTML = `<span class="panel-desc">Chưa có dữ liệu kiểm tra nguồn.</span>`;
    return;
  }
  els.sourcesList.innerHTML = list
    .map(
      (s) => `
      <div class="source-row">
        <span>${escapeHtml(s.name)}</span>
        <span class="${s.status === "ok" ? "status-ok" : "status-err"}" title="${escapeHtml(s.error || "")}">
          ${s.status === "ok" ? `${s.count} tin` : "Lỗi"}
        </span>
      </div>
    `
    )
    .join("");
}

function renderAll() {
  renderMarketGate();
  renderIdeas();
  if (state.selectedMarket) {
    renderCategories();
    renderIntelligence();
    renderNews();
    renderWatchlist();
    renderSources();
  }
}

function enterMarket(region) {
  state.selectedMarket = region;
  state.region = region;
  state.activeCategory = "all";
  state.activeResearch = null;
  els.researchRegion.value = region === "all" ? "both" : region;
  renderAll();
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function findArticleById(id) {
  const pool = state.activeResearch ? state.activeResearch.articles : state.articles;
  return pool.find((a) => a.id === id) || state.articles.find((a) => a.id === id);
}

async function runTreatmentResearch(query, region) {
  const cleanQ = (query || "").trim();
  if (!cleanQ) return;
  els.researchBtn.disabled = true;
  els.researchBtn.textContent = "Đang research...";
  try {
    const res = await api("/api/research", {
      method: "POST",
      body: JSON.stringify({ query: cleanQ, region: region || "both" }),
    });
    state.activeResearch = {
      query: res.query,
      region: res.region,
      intelligence: res.intelligence || null,
      articles: res.articles || [],
      sourcesStatus: res.sources_status || [],
    };
    state.showResearchRefs = false;
    state.hours = 0;
    els.timeFilters.querySelectorAll(".chip").forEach((c) => c.classList.toggle("active", Number(c.dataset.hours) === 0));
    renderAll();
    showToast(`Đã tổng hợp xong 6 mục Content & ${state.activeResearch.articles.length} bài tham khảo về "${res.query}".`);
  } catch (err) {
    showToast(err.message);
  } finally {
    els.researchBtn.disabled = false;
    els.researchBtn.textContent = "Research ngay";
  }
}

async function refreshNews() {
  els.refreshBtn.disabled = true;
  els.refreshBtn.textContent = "Đang cập nhật...";
  try {
    const payload = await api("/api/refresh", { method: "POST", body: "{}" });
    applyPayload(payload);
    renderAll();
    showToast(`Đã cập nhật ${state.articles.length} tin tức mới.`);
  } catch (err) {
    showToast(err.message);
  } finally {
    els.refreshBtn.disabled = false;
    els.refreshBtn.textContent = "Cập nhật tin ngay";
  }
}

function bindEvents() {
  els.marketGate.addEventListener("click", (e) => {
    const pick = e.target.closest("[data-pick-region]");
    if (pick) {
      enterMarket(pick.dataset.pickRegion);
    }
  });

  els.enterAllMarketsBtn.addEventListener("click", () => enterMarket("all"));

  els.backToMarketsBtn.addEventListener("click", () => {
    state.selectedMarket = null;
    state.activeResearch = null;
    renderAll();
    window.scrollTo({ top: 0, behavior: "smooth" });
  });

  document.querySelector(".market-bar-switch").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-switch-region]");
    if (!btn) return;
    enterMarket(btn.dataset.switchRegion);
  });

  els.researchForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    await runTreatmentResearch(els.researchInput.value, els.researchRegion.value);
  });

  els.quickResearchPills.addEventListener("click", async (e) => {
    const pill = e.target.closest("[data-query]");
    if (!pill) return;
    els.researchInput.value = pill.dataset.query;
    await runTreatmentResearch(pill.dataset.query, els.researchRegion.value);
  });

  els.exitResearchBtn.addEventListener("click", () => {
    state.activeResearch = null;
    state.showResearchRefs = false;
    state.hours = 168;
    els.timeFilters.querySelectorAll(".chip").forEach((c) => c.classList.toggle("active", Number(c.dataset.hours) === 168));
    renderAll();
  });

  els.toggleRefsBtn.addEventListener("click", () => {
    state.showResearchRefs = !state.showResearchRefs;
    renderIntelligence();
  });

  els.intelligencePanel.addEventListener("click", async (e) => {
    const pillars = state.activeResearch?.intelligence?.content_pillars || [];
    const saveBtn = e.target.closest(".save-pillar-btn");
    if (saveBtn) {
      const pillar = pillars.find((p) => p.id === saveBtn.dataset.pillarId);
      if (!pillar) return;
      const hookText = (pillar.hooks || [])[0] || "";
      const notesText = `${pillar.pillar}: ${hookText} | Visual: ${pillar.visuals}`;
      const res = await api("/api/ideas", {
        method: "POST",
        body: JSON.stringify({
          id: pillar.id,
          title: `[${state.activeResearch.query}] ${pillar.pillar}`,
          url: (state.activeResearch.articles[0] || {}).url || window.location.href,
          source_name: `Content Brief · ${state.activeResearch.query}`,
          category_id: "treatments",
          hook: hookText,
          notes: notesText,
        }),
      });
      state.savedIdeas = res.saved_ideas;
      saveLocalPrefs();
      renderIntelligence();
      renderIdeas();
      showToast("Đã lưu ý tưởng Content vào Kho Ý Tưởng Video");
      return;
    }

    const copyBtn = e.target.closest(".copy-pillar-btn");
    if (copyBtn) {
      const pillar = pillars.find((p) => p.id === copyBtn.dataset.pillarId);
      if (!pillar || !navigator.clipboard) return;
      const fullText = [
        `CHỦ ĐỀ: ${state.activeResearch.query} — ${pillar.pillar}`,
        `Mục tiêu: ${pillar.goal}`,
        `Hook gợi ý:\n- ${(pillar.hooks || []).join("\n- ")}`,
        `Sườn kịch bản:\n${(pillar.outline || []).join("\n")}`,
        `Cảnh quay: ${pillar.visuals}`,
        `Caption: ${pillar.caption}`,
        `Tham khảo: ${pillar.reference}`,
      ].join("\n\n");
      await navigator.clipboard.writeText(fullText);
      showToast("Đã copy trọn bộ kịch bản Content!");
    }
  });

  els.pinWatchlistBtn.addEventListener("click", async () => {
    if (!state.activeResearch) return;
    const kw = state.activeResearch.query;
    const res = await api("/api/watchlist", {
      method: "POST",
      body: JSON.stringify({ keyword: kw }),
    });
    state.watchlist = res.watchlist;
    saveLocalPrefs();
    renderWatchlist();
    showToast(`Đã thêm "${kw}" vào danh sách theo dõi hằng ngày!`);
  });

  els.focusModeBtn.addEventListener("click", () => {
    state.focusOnly = !state.focusOnly;
    els.focusModeBtn.classList.toggle("active", state.focusOnly);
    renderCategories();
    renderNews();
  });

  els.categoryTabs.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-cat]");
    if (!btn) return;
    state.activeResearch = null;
    state.showResearchRefs = false;
    state.activeCategory = btn.dataset.cat;
    renderCategories();
    renderIntelligence();
    renderNews();
  });

  els.timeFilters.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-hours]");
    if (!btn) return;
    state.hours = Number(btn.dataset.hours);
    els.timeFilters.querySelectorAll(".chip").forEach((c) => c.classList.toggle("active", c === btn));
    renderIntelligence();
    renderNews();
  });

  els.platformFilters.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-platform]");
    if (!btn) return;
    state.platform = btn.dataset.platform;
    els.platformFilters.querySelectorAll(".chip").forEach((c) => c.classList.toggle("active", c === btn));
    renderIntelligence();
    renderNews();
  });

  els.sortSelect.addEventListener("change", () => {
    state.sort = els.sortSelect.value;
    renderNews();
  });

  els.searchInput.addEventListener("input", () => {
    state.search = els.searchInput.value;
    renderNews();
  });

  els.refreshBtn.addEventListener("click", refreshNews);

  els.saveHourBtn.addEventListener("click", async () => {
    try {
      const res = await api("/api/settings", {
        method: "POST",
        body: JSON.stringify({ daily_hour: els.dailyHourInput.value }),
      });
      state.dailyHour = res.daily_hour;
      saveLocalPrefs();
      showToast(`Đã đặt lịch cập nhật mỗi ngày lúc ${res.daily_hour}`);
    } catch (err) {
      showToast(err.message);
    }
  });

  els.newsList.addEventListener("click", async (e) => {
    const saveBtn = e.target.closest(".save-idea-btn");
    if (saveBtn) {
      const art = findArticleById(saveBtn.dataset.id);
      if (!art) return;
      try {
        const res = await api("/api/ideas", {
          method: "POST",
          body: JSON.stringify({
            id: art.id,
            title: art.title,
            url: art.url,
            source_name: art.source_name,
            category_id: art.category_id,
            hook: art.video_brief?.hook || "",
          }),
        });
        state.savedIdeas = res.saved_ideas;
        saveLocalPrefs();
        renderNews();
        renderIdeas();
        showToast("Đã lưu vào Kho Ý Tưởng Video");
      } catch (err) {
        showToast(err.message);
      }
      return;
    }

    const copyBtn = e.target.closest(".copy-prompt-btn");
    if (copyBtn) {
      const art = findArticleById(copyBtn.dataset.id);
      const prompt = art?.video_brief?.prompt;
      if (prompt && navigator.clipboard) {
        await navigator.clipboard.writeText(prompt);
        showToast("Đã copy Prompt kịch bản video!");
      }
    }
  });

  els.openIdeasBtn.addEventListener("click", () => toggleIdeasDrawer(true));
  els.closeIdeasBtn.addEventListener("click", () => toggleIdeasDrawer(false));
  els.ideasDrawerBackdrop.addEventListener("click", () => toggleIdeasDrawer(false));

  const handleIdeaChange = async (e) => {
    const statusSel = e.target.closest("[data-idea-status]");
    if (statusSel) {
      const id = statusSel.dataset.ideaStatus;
      const target = state.savedIdeas.find((i) => i.id === id);
      if (target) target.status = statusSel.value;
      saveLocalPrefs();
      try {
        await api(`/api/ideas/${encodeURIComponent(id)}`, {
          method: "PATCH",
          body: JSON.stringify({ status: statusSel.value }),
        });
      } catch {
        if (target) {
          await api("/api/ideas", { method: "POST", body: JSON.stringify(target) }).catch(() => {});
          await api(`/api/ideas/${encodeURIComponent(id)}`, {
            method: "PATCH",
            body: JSON.stringify({ status: statusSel.value }),
          }).catch(() => {});
        }
      }
      renderIdeas();
      showToast("Đã cập nhật tiến độ video");
      return;
    }

    const noteInput = e.target.closest("[data-idea-note]");
    if (noteInput) {
      const id = noteInput.dataset.ideaNote;
      const target = state.savedIdeas.find((i) => i.id === id);
      if (target) target.notes = noteInput.value;
      saveLocalPrefs();
      await api(`/api/ideas/${encodeURIComponent(id)}`, {
        method: "PATCH",
        body: JSON.stringify({ notes: noteInput.value }),
      }).catch(() => {});
      renderIdeas();
      showToast("Đã lưu ghi chú");
    }
  };

  const handleIdeaClick = async (e) => {
    const rmBtn = e.target.closest(".remove-idea-btn");
    if (!rmBtn) return;
    const id = rmBtn.dataset.ideaId;
    state.savedIdeas = state.savedIdeas.filter((i) => i.id !== id);
    saveLocalPrefs();
    await api(`/api/ideas/${encodeURIComponent(id)}`, { method: "DELETE" }).catch(() => {});
    renderNews();
    renderIdeas();
    showToast("Đã xóa khỏi Kho Ý Tưởng");
  };

  els.ideasList.addEventListener("change", handleIdeaChange);
  els.ideasList.addEventListener("click", handleIdeaClick);
  els.drawerIdeasList.addEventListener("change", handleIdeaChange);
  els.drawerIdeasList.addEventListener("click", handleIdeaClick);

  els.watchlistForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const kw = els.watchlistInput.value.trim();
    if (!kw) return;
    const res = await api("/api/watchlist", {
      method: "POST",
      body: JSON.stringify({ keyword: kw }),
    });
    state.watchlist = res.watchlist;
    saveLocalPrefs();
    els.watchlistInput.value = "";
    renderWatchlist();
    showToast(`Đã thêm "${kw}". Bấm "Cập nhật tin ngay" để tải tin theo từ khóa này.`);
  });

  els.watchlistTags.addEventListener("click", async (e) => {
    const btn = e.target.closest("[data-remove-kw]");
    if (!btn) return;
    const kw = btn.dataset.removeKw;
    const res = await api(`/api/watchlist/${encodeURIComponent(kw)}`, { method: "DELETE" });
    state.watchlist = res.watchlist;
    saveLocalPrefs();
    renderWatchlist();
  });
}

async function init() {
  bindEvents();
  try {
    const payload = await api("/api/news");
    applyPayload(payload);
    await syncLocalPrefsToServer(payload);
    renderAll();
    if (!state.lastUpdatedIso && !state.autoTriedFirstFetch) {
      state.autoTriedFirstFetch = true;
      await refreshNews();
    }
  } catch (err) {
    showToast(`Lỗi tải dữ liệu: ${err.message}`);
  }
}

init();
