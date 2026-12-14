"""Feed sources and video-marketing category definitions for SkinPulse Radar."""

from typing import Dict, List, TypedDict


class CategoryMeta(TypedDict):
    id: str
    name: str
    short_name: str
    description: str
    video_formats: List[str]
    why_it_matters: str


class FeedSource(TypedDict):
    id: str
    name: str
    region: str  # "intl" or "vn"
    language: str  # "en" or "vi"
    category_id: str
    kind: str  # "rss" or "pubmed"
    url: str


CATEGORIES: List[CategoryMeta] = [
    {
        "id": "treatments",
        "name": "Liệu trình & Công nghệ Thẩm mỹ",
        "short_name": "Liệu trình & Tech",
        "description": "Exosome, PDRN, RF Microneedling, Laser, Peel da y khoa, Skin Booster và máy móc clinic mới.",
        "video_formats": ["So sánh công nghệ", "Giải mã liệu trình", "Review thực tế clinic"],
        "why_it_matters": "Tạo video chuyên môn thu hút khách đặt lịch tư vấn liệu trình chuyên sâu.",
    },
    {
        "id": "ingredients",
        "name": "Hoạt chất & Khoa học Da liễu",
        "short_name": "Hoạt chất & Khoa học",
        "description": "Nghiên cứu PubMed, góc nhìn bác sĩ da liễu về Retinoids, Peptides, Tranexamic Acid, phục hồi hàng rào da.",
        "video_formats": ["Fact-check khoa học", "3 phút hiểu hoạt chất", "Routine sau treatment"],
        "why_it_matters": "Xây dựng uy tín thương hiệu bằng dẫn chứng khoa học quốc tế đáng tin cậy.",
    },
    {
        "id": "viral_trends",
        "name": "Xu hướng Viral & K-Beauty Toàn cầu",
        "short_name": "Viral & K-Beauty",
        "description": "Trend chăm sóc da đang bùng nổ tại Hàn, Mỹ, TikTok Global trước khi phổ biến ở Việt Nam.",
        "video_formats": ["Bắt trend sớm", "Reaction chuyên gia", "Nên thử hay nên tránh"],
        "why_it_matters": "Đón đầu lưu lượng tìm kiếm (traffic) bằng cách làm video giải thích trend nhanh hơn đối thủ.",
    },
    {
        "id": "safety_myths",
        "name": "Cảnh báo An toàn & Phản biện Lầm tưởng",
        "short_name": "An toàn & Myth-Bust",
        "description": "Cảnh báo từ FDA/hiệp hội da liễu, biến chứng peel/filler, sai lầm chăm sóc da sau xâm lấn.",
        "video_formats": ["Hook cảnh báo 3s", "Bóc phốt lầm tưởng", "Checklist an toàn"],
        "why_it_matters": "Nhóm nội dung có tỷ lệ giữ chân (retention) và chia sẻ cao nhất trên TikTok/Reels.",
    },
    {
        "id": "industry",
        "name": "Thị trường & Đổi mới Sản phẩm",
        "short_name": "Thị trường & R&D",
        "description": "Ra mắt công thức mới, thiết bị soi da AI, báo cáo hành vi khách hàng ngành làm đẹp.",
        "video_formats": ["Bản tin nhanh tuần", "Top xu hướng 2026", "Hậu trường R&D"],
        "why_it_matters": "Giúp team marketing nắm bắt định vị thông điệp và câu chuyện sản phẩm mới.",
    },
]

CATEGORY_MAP: Dict[str, CategoryMeta] = {c["id"]: c for c in CATEGORIES}

DEFAULT_FEEDS: List[FeedSource] = [
    {
        "id": "derm_times",
        "name": "Dermatology Times",
        "region": "intl",
        "language": "en",
        "category_id": "ingredients",
        "kind": "rss",
        "url": "https://news.google.com/rss/search?q=site:dermatologytimes.com+when:30d&hl=en-US&gl=US&ceid=US:en",
    },
    {
        "id": "allure_rss",
        "name": "Allure Beauty",
        "region": "intl",
        "language": "en",
        "category_id": "viral_trends",
        "kind": "rss",
        "url": "https://www.allure.com/feed/rss",
    },
    {
        "id": "pubmed_skincare",
        "name": "PubMed Dermatology & Aesthetics",
        "region": "intl",
        "language": "en",
        "category_id": "ingredients",
        "kind": "pubmed",
        "url": (
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
            "?db=pubmed&term=(skincare[Title/Abstract]+OR+microneedling[Title/Abstract]"
            "+OR+exosome[Title/Abstract]+OR+melasma[Title/Abstract]"
            "+OR+%22chemical+peel%22[Title/Abstract])&retmax=12&sort=pub+date&retmode=json"
        ),
    },
    {
        "id": "gnews_treatments_intl",
        "name": "Google News · Aesthetic Treatments (Global)",
        "region": "intl",
        "language": "en",
        "category_id": "treatments",
        "kind": "rss",
        "url": (
            "https://news.google.com/rss/search?"
            "q=(exosome+OR+PDRN+OR+%22RF+microneedling%22+OR+%22chemical+peel%22"
            "+OR+%22laser+facial%22+OR+%22skin+booster%22+OR+hydrafacial)+skincare+when:7d"
            "&hl=en-US&gl=US&ceid=US:en"
        ),
    },
    {
        "id": "gnews_ingredients_intl",
        "name": "Google News · Derm Ingredients (Global)",
        "region": "intl",
        "language": "en",
        "category_id": "ingredients",
        "kind": "rss",
        "url": (
            "https://news.google.com/rss/search?"
            "q=(retinol+OR+peptides+OR+%22tranexamic+acid%22+OR+niacinamide"
            "+OR+%22skin+barrier%22+OR+melasma+OR+dermatologist)+skincare+when:7d"
            "&hl=en-US&gl=US&ceid=US:en"
        ),
    },
    {
        "id": "gnews_viral_intl",
        "name": "Google News · K-Beauty & Viral Trends (Global)",
        "region": "intl",
        "language": "en",
        "category_id": "viral_trends",
        "kind": "rss",
        "url": (
            "https://news.google.com/rss/search?"
            "q=(K-beauty+OR+%22Korean+skincare%22+OR+%22glass+skin%22"
            "+OR+TikTok+skincare+OR+%22viral+skincare%22)+when:7d"
            "&hl=en-US&gl=US&ceid=US:en"
        ),
    },
    {
        "id": "gnews_safety_intl",
        "name": "Google News · Safety & FDA Alerts (Global)",
        "region": "intl",
        "language": "en",
        "category_id": "safety_myths",
        "kind": "rss",
        "url": (
            "https://news.google.com/rss/search?"
            "q=(FDA+skincare+OR+%22skincare+warning%22+OR+%22filler+complication%22"
            "+OR+%22chemical+peel%22+burn+OR+%22skincare+myth%22)+when:14d"
            "&hl=en-US&gl=US&ceid=US:en"
        ),
    },
    {
        "id": "gnews_industry_intl",
        "name": "Google News · Beauty Tech & R&D (Global)",
        "region": "intl",
        "language": "en",
        "category_id": "industry",
        "kind": "rss",
        "url": (
            "https://news.google.com/rss/search?"
            "q=(%22skincare+industry%22+OR+%22beauty+tech%22+OR+%22AI+skin%22"
            "+OR+CosmeticsDesign+OR+%22skincare+launch%22)+when:7d"
            "&hl=en-US&gl=US&ceid=US:en"
        ),
    },
    {
        "id": "gnews_vietnam_pulse",
        "name": "Google News · Chăm sóc da & Da liễu (VN)",
        "region": "vn",
        "language": "vi",
        "category_id": "treatments",
        "kind": "rss",
        "url": (
            "https://news.google.com/rss/search?"
            "q=(%22ch%C4%83m+s%C3%B3c+da%22+OR+%22li%E1%BB%87u+tr%C3%ACnh+da%22"
            "+OR+%22peel+da%22+OR+%22da+li%E1%BB%85u%22+OR+skincare)+when:7d"
            "&hl=vi-VN&gl=VN&ceid=VN:vi"
        ),
    },
    {
        "id": "gnews_vietnam_magazines",
        "name": "ELLE / Bazaar / L'Officiel Vietnam · Beauty",
        "region": "vn",
        "language": "vi",
        "category_id": "viral_trends",
        "kind": "rss",
        "url": (
            "https://news.google.com/rss/search?"
            "q=(site:elle.vn+OR+site:bazaarvietnam.vn+OR+site:lofficielvietnam.com)"
            "+(l%C3%A0m+%C4%91%E1%BA%B9p+OR+skincare+OR+%22ch%C4%83m+s%C3%B3c+da%22)+when:14d"
            "&hl=vi-VN&gl=VN&ceid=VN:vi"
        ),
    },
    {
        "id": "yt_labmuffin",
        "name": "YouTube · Lab Muffin Beauty Science",
        "region": "intl",
        "language": "en",
        "category_id": "ingredients",
        "kind": "rss",
        "url": "https://www.youtube.com/feeds/videos.xml?channel_id=UClBcQdpjoZoEHz_g8GEQz4g",
    },
    {
        "id": "social_yt_intl",
        "name": "YouTube & Shorts · Skincare (Global)",
        "region": "intl",
        "language": "en",
        "category_id": "viral_trends",
        "kind": "rss",
        "url": (
            "https://news.google.com/rss/search?"
            "q=site:youtube.com+(skincare+OR+exosome+OR+microneedling+OR+%22chemical+peel%22+OR+laser)+when:14d"
            "&hl=en-US&gl=US&ceid=US:en"
        ),
    },
    {
        "id": "social_tt_intl",
        "name": "TikTok · Viral Skincare (Global)",
        "region": "intl",
        "language": "en",
        "category_id": "viral_trends",
        "kind": "rss",
        "url": (
            "https://news.google.com/rss/search?"
            "q=site:tiktok.com+(skincare+OR+%22glass+skin%22+OR+peel+OR+microneedling+OR+retinol)+when:14d"
            "&hl=en-US&gl=US&ceid=US:en"
        ),
    },
    {
        "id": "social_yt_vn",
        "name": "YouTube & Shorts · Chăm sóc da (VN)",
        "region": "vn",
        "language": "vi",
        "category_id": "treatments",
        "kind": "rss",
        "url": (
            "https://news.google.com/rss/search?"
            "q=site:youtube.com+(%22ch%C4%83m+s%C3%B3c+da%22+OR+%22peel+da%22+OR+%22tr%E1%BB%8B+n%C3%A1m%22+OR+skincare)+when:30d"
            "&hl=vi-VN&gl=VN&ceid=VN:vi"
        ),
    },
    {
        "id": "social_meta_tt_vn",
        "name": "TikTok & Facebook · Làm đẹp (VN)",
        "region": "vn",
        "language": "vi",
        "category_id": "viral_trends",
        "kind": "rss",
        "url": (
            "https://news.google.com/rss/search?"
            "q=(site:tiktok.com+OR+site:facebook.com)+(%22ch%C4%83m+s%C3%B3c+da%22+OR+%22peel+da%22+OR+%22tr%E1%BB%8B+n%C3%A1m%22+OR+skincare)+when:30d"
            "&hl=vi-VN&gl=VN&ceid=VN:vi"
        ),
    },
]


def build_watchlist_feeds(keyword: str) -> List[FeedSource]:
    """Create both international and Vietnamese Google News RSS feeds for a user-defined treatment."""
    from urllib.parse import quote_plus

    slug = "".join(ch if ch.isalnum() else "_" for ch in keyword.lower()).strip("_") or "topic"
    q_intl = quote_plus(f'"{keyword}" (skincare OR aesthetic OR dermatology OR treatment) when:30d')
    q_vn = quote_plus(f'"{keyword}" (da liễu OR thẩm mỹ OR chăm sóc da OR liệu trình) when:30d')
    return [
        {
            "id": f"watch_{slug}_intl",
            "name": f"Theo dõi (Quốc tế): {keyword}",
            "region": "intl",
            "language": "en",
            "category_id": "treatments",
            "kind": "rss",
            "url": f"https://news.google.com/rss/search?q={q_intl}&hl=en-US&gl=US&ceid=US:en",
        },
        {
            "id": f"watch_{slug}_vn",
            "name": f"Theo dõi (VN): {keyword}",
            "region": "vn",
            "language": "vi",
            "category_id": "treatments",
            "kind": "rss",
            "url": f"https://news.google.com/rss/search?q={q_vn}&hl=vi-VN&gl=VN&ceid=VN:vi",
        },
    ]


def build_research_feeds(query: str, region: str = "both") -> List[FeedSource]:
    """Build targeted on-demand feeds (news, clinical, customer voice, and YouTube/TikTok/Meta)."""
    from urllib.parse import quote_plus

    clean_q = query.strip()
    feeds: List[FeedSource] = []
    if region in ("both", "intl"):
        q_intl = quote_plus(f'"{clean_q}" (skincare OR dermatology OR aesthetic OR laser OR clinic) when:90d')
        q_customer_intl = quote_plus(
            f'"{clean_q}" (review OR "worth it" OR pain OR "side effects" OR cost OR reddit) when:180d'
        )
        q_yt_intl = quote_plus(f'site:youtube.com "{clean_q}" (skincare OR aesthetic OR treatment OR laser OR facial) when:180d')
        q_tt_intl = quote_plus(f'site:tiktok.com "{clean_q}" (skincare OR beauty OR treatment OR review) when:180d')
        q_meta_intl = quote_plus(
            f'(site:instagram.com OR site:facebook.com) "{clean_q}" (skincare OR beauty OR clinic OR facial) when:180d'
        )
        q_pubmed = quote_plus(f"{clean_q}[Title/Abstract] AND (skin OR dermatology OR aesthetic OR facial)")
        feeds.append(
            {
                "id": "research_gnews_intl",
                "name": f"Quốc tế · {clean_q}",
                "region": "intl",
                "language": "en",
                "category_id": "treatments",
                "kind": "rss",
                "url": f"https://news.google.com/rss/search?q={q_intl}&hl=en-US&gl=US&ceid=US:en",
            }
        )
        feeds.append(
            {
                "id": "research_customer_intl",
                "name": f"Phản hồi & Review Quốc tế · {clean_q}",
                "region": "intl",
                "language": "en",
                "category_id": "safety_myths",
                "kind": "rss",
                "url": f"https://news.google.com/rss/search?q={q_customer_intl}&hl=en-US&gl=US&ceid=US:en",
            }
        )
        feeds.append(
            {
                "id": "research_social_youtube_intl",
                "name": f"YouTube & Shorts (Quốc tế) · {clean_q}",
                "region": "intl",
                "language": "en",
                "category_id": "viral_trends",
                "kind": "rss",
                "url": f"https://news.google.com/rss/search?q={q_yt_intl}&hl=en-US&gl=US&ceid=US:en",
            }
        )
        feeds.append(
            {
                "id": "research_social_tiktok_intl",
                "name": f"TikTok (Quốc tế) · {clean_q}",
                "region": "intl",
                "language": "en",
                "category_id": "viral_trends",
                "kind": "rss",
                "url": f"https://news.google.com/rss/search?q={q_tt_intl}&hl=en-US&gl=US&ceid=US:en",
            }
        )
        feeds.append(
            {
                "id": "research_social_meta_intl",
                "name": f"Instagram & Facebook (Quốc tế) · {clean_q}",
                "region": "intl",
                "language": "en",
                "category_id": "viral_trends",
                "kind": "rss",
                "url": f"https://news.google.com/rss/search?q={q_meta_intl}&hl=en-US&gl=US&ceid=US:en",
            }
        )
        feeds.append(
            {
                "id": "research_pubmed",
                "name": f"PubMed Nghiên cứu · {clean_q}",
                "region": "intl",
                "language": "en",
                "category_id": "ingredients",
                "kind": "pubmed",
                "url": (
                    f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
                    f"?db=pubmed&term={q_pubmed}&retmax=8&sort=pub+date&retmode=json"
                ),
            }
        )
    if region in ("both", "vn"):
        q_vn = quote_plus(f'"{clean_q}" (da liễu OR thẩm mỹ OR làm đẹp OR chăm sóc da) when:90d')
        q_customer_vn = quote_plus(
            f'"{clean_q}" (review OR "có nên" OR "đau không" OR "biến chứng" OR "giá bao nhiêu") when:180d'
        )
        q_yt_vn = quote_plus(f'site:youtube.com "{clean_q}" (da OR "chăm sóc da" OR "thẩm mỹ" OR "làm đẹp") when:180d')
        q_tt_vn = quote_plus(f'site:tiktok.com "{clean_q}" (da OR "làm đẹp" OR skincare OR review) when:180d')
        q_meta_vn = quote_plus(
            f'(site:facebook.com OR site:instagram.com) "{clean_q}" (da OR "làm đẹp" OR "thẩm mỹ" OR spa) when:180d'
        )
        feeds.append(
            {
                "id": "research_gnews_vn",
                "name": f"Việt Nam · {clean_q}",
                "region": "vn",
                "language": "vi",
                "category_id": "treatments",
                "kind": "rss",
                "url": f"https://news.google.com/rss/search?q={q_vn}&hl=vi-VN&gl=VN&ceid=VN:vi",
            }
        )
        feeds.append(
            {
                "id": "research_customer_vn",
                "name": f"Khách hàng & Review VN · {clean_q}",
                "region": "vn",
                "language": "vi",
                "category_id": "safety_myths",
                "kind": "rss",
                "url": f"https://news.google.com/rss/search?q={q_customer_vn}&hl=vi-VN&gl=VN&ceid=VN:vi",
            }
        )
        feeds.append(
            {
                "id": "research_social_youtube_vn",
                "name": f"YouTube & Shorts (VN) · {clean_q}",
                "region": "vn",
                "language": "vi",
                "category_id": "viral_trends",
                "kind": "rss",
                "url": f"https://news.google.com/rss/search?q={q_yt_vn}&hl=vi-VN&gl=VN&ceid=VN:vi",
            }
        )
        feeds.append(
            {
                "id": "research_social_tiktok_vn",
                "name": f"TikTok (VN) · {clean_q}",
                "region": "vn",
                "language": "vi",
                "category_id": "viral_trends",
                "kind": "rss",
                "url": f"https://news.google.com/rss/search?q={q_tt_vn}&hl=vi-VN&gl=VN&ceid=VN:vi",
            }
        )
        feeds.append(
            {
                "id": "research_social_meta_vn",
                "name": f"Facebook & Instagram (VN) · {clean_q}",
                "region": "vn",
                "language": "vi",
                "category_id": "viral_trends",
                "kind": "rss",
                "url": f"https://news.google.com/rss/search?q={q_meta_vn}&hl=vi-VN&gl=VN&ceid=VN:vi",
            }
        )
    return feeds
