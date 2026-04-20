"""Single source of truth for all pricing and allocation constants.

Any change to tiers, caps, or rate limits MUST happen here.
See docs/PRICING.md for the business rationale.
"""

from __future__ import annotations

# --- Free tier ---
FREE_TRIAL_DAYS = 14
FREE_TOTAL_TAKES = 20
FREE_DAILY_CAP = 10

# --- Pro tier ---
PRO_PRICE_MONTHLY_CENTS = 999
PRO_PRICE_ANNUAL_CENTS = 9600  # $96/yr = $8/mo effective
PRO_TAKES_PER_MONTH = 500
PRO_DAILY_SOFT_CAP = 80
PRO_RATE_LIMIT_PER_MIN = 6

# --- Enterprise ---
ENTERPRISE_MODE = "byo_keys"
ENTERPRISE_RATE_LIMIT_PER_MIN = 6

# --- Booster ---
BOOSTER_TAKES = 500
BOOSTER_PRICE_CENTS = 999
BOOSTER_SKU = "pro_booster_500"

# --- Stripe product IDs (set via env in prod, these are test defaults) ---
STRIPE_PRO_MONTHLY_PRICE_ID = "price_pro_monthly_test"
STRIPE_PRO_ANNUAL_PRICE_ID = "price_pro_annual_test"


def takes_included(plan: str) -> int:
    if plan == "free":
        return FREE_TOTAL_TAKES
    if plan == "pro":
        return PRO_TAKES_PER_MONTH
    # enterprise: unlimited (BYO keys)
    return 999_999


def daily_cap(plan: str) -> int:
    if plan == "free":
        return FREE_DAILY_CAP
    if plan == "pro":
        return PRO_DAILY_SOFT_CAP
    return 999_999


def rate_limit_per_min(plan: str) -> int:
    return PRO_RATE_LIMIT_PER_MIN
