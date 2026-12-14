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


def enrich_article(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Attach tags, refined category, video score, and video brief to a news item."""
    combined = f"{raw.get('title', '')} {raw.get('summary', '')}"
    tags = extract_tags(combined)
    category_id = classify_category(combined, raw.get("category_id", "treatments"), raw.get("region", "intl"))
    score = compute_video_score(raw, tags, category_id)
    brief = build_video_brief(raw.get("title", ""), category_id, tags, raw.get("source_name", "Quốc tế"))

    enriched = dict(raw)
    enriched["category_id"] = category_id
    enriched["tags"] = tags
    enriched["video_score"] = score
    enriched["video_brief"] = brief
    return enriched
