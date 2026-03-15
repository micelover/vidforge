from utils.core.config import SOURCE_PATH, UTILS_PATH
import random


KEYWORD_AMOUNT = {"low": "2", "high": "3"}

INTRO_LENGTH = {"low": "18", "high": "24"}

BODY_LENGTH = {"low": "150", "high": "250"}
# BODY_LENGTH = {"low": "25", "high": "50"}

# PRODUCT_LIMITS = {
#     "featured": 1,
#     "review-rank": 2,
#     "best_sellers": 1,
#     "date-desc-rank": 1,
# }
PRODUCT_LIMITS = {
    "featured": 1,
    # "review-rank": 1,
    "best_sellers": 1,
    "date-desc-rank": 1,
}

BACKGROUND_LIMITS = {
    # "LIMIT_IMG": 10,
    # "LIMIT_WEBPAGES": 10,

    # "LIMIT_FETCH_VIDEOS": 10,
    # "LIMIT_VIDEOS": 3,
    # "YOUTUBE_LIMIT": 2,

    "LIMIT_IMG": 1,
    "LIMIT_WEBPAGES": 10,

    "LIMIT_FETCH_VIDEOS": 16,
    "LIMIT_VIDEOS": 3,
    "YOUTUBE_LIMIT": 1,
}

PART_DURATION = {"low": "2", "high": "4"}


SFX_REGISTRY = {
    "price_appear": {
        "path": f"{SOURCE_PATH}/sfx/money.wav",
        "volume": 0.35
    }
}

THUMBNAIL_IMG_FETCH_MAP = {
    "design1": (12, 8),
    "design2": (12, 8),
    "design3": (6, 3),
}

