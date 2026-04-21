"""Tests for pricing constants and helpers — must match PRICING.md."""

from app.services.pricing import (
    BOOSTER_PRICE_CENTS,
    BOOSTER_TAKES,
    FREE_DAILY_CAP,
    FREE_TOTAL_TAKES,
    FREE_TRIAL_DAYS,
    PRO_DAILY_SOFT_CAP,
    PRO_PRICE_ANNUAL_CENTS,
    PRO_PRICE_MONTHLY_CENTS,
    PRO_RATE_LIMIT_PER_MIN,
    PRO_TAKES_PER_MONTH,
    daily_cap,
    rate_limit_per_min,
    takes_included,
)


def test_free_tier_constants():
    assert FREE_TRIAL_DAYS == 14
    assert FREE_TOTAL_TAKES == 20
    assert FREE_DAILY_CAP == 10


def test_pro_tier_constants():
    assert PRO_PRICE_MONTHLY_CENTS == 999
    assert PRO_PRICE_ANNUAL_CENTS == 9600
    assert PRO_TAKES_PER_MONTH == 500
    assert PRO_DAILY_SOFT_CAP == 80


def test_booster_constants():
    assert BOOSTER_TAKES == 500
    assert BOOSTER_PRICE_CENTS == 999


def test_takes_included_by_plan():
    assert takes_included("free") == 20
    assert takes_included("pro") == 500
    assert takes_included("enterprise") == 999_999


def test_daily_cap_by_plan():
    assert daily_cap("free") == 10
    assert daily_cap("pro") == 80
    assert daily_cap("enterprise") == 999_999


def test_rate_limit_uniform():
    assert rate_limit_per_min("free") == 6
    assert rate_limit_per_min("pro") == 6
    assert rate_limit_per_min("enterprise") == 6
