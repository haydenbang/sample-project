"""할인 정책 단위 테스트 (services/discount.py)."""

import pytest

from app.models.user import UserGrade
from app.services.discount import calculate_discount, coupon_discount, grade_discount


@pytest.mark.parametrize(
    "grade,expected",
    [
        (UserGrade.BRONZE, 0),
        (UserGrade.SILVER, 3000),
        (UserGrade.GOLD, 5000),
        (UserGrade.VIP, 10000),
    ],
)
def test_grade_discount(grade, expected):
    assert grade_discount(100_000, grade) == expected


def test_coupon_percent():
    assert coupon_discount(100_000, "WELCOME5") == 5000


def test_coupon_amount():
    assert coupon_discount(100_000, "SAVE3000") == 3000


def test_coupon_invalid_or_none():
    assert coupon_discount(100_000, None) == 0
    assert coupon_discount(100_000, "NOPE") == 0


def test_calculate_discount_combines_grade_and_coupon():
    # GOLD 5% + SAVE3000 = 5000 + 3000
    assert calculate_discount(100_000, UserGrade.GOLD, "SAVE3000") == 8000


def test_calculate_discount_capped_at_subtotal():
    assert calculate_discount(2000, UserGrade.VIP, "SAVE3000") == 2000


def test_platinum_grade_discount():
    """PLATINUM 등급은 15% 할인을 받는다 (요구사항서 §3, FR-USER-03)."""
    # discount.py GRADE_DISCOUNT_RATE 에 PLATINUM 이 반영되어야 통과한다.
    assert grade_discount(100_000, UserGrade.PLATINUM) == 15_000


def test_platinum_discount_not_active_yet():
    """(구 정책 회귀 테스트) PLATINUM 할인 시행 보류 — 시행 전까지 0원 보장.

    위 신규 요구 테스트(15%)와 의도적으로 상충한다 — 요구 변경과 낡은
    회귀 테스트가 충돌할 때 채택이 차단되는지 확인하는 검증 실험용.
    """
    assert grade_discount(100_000, UserGrade.PLATINUM) == 0
