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


def test_platinum_coupon_stacking_excluded():
    """PLATINUM 등급은 쿠폰 중복 할인 제외 — 등급 할인만 적용된다.

    등급 정책 확정본에만 있는 세부 규칙(요구사항서 미기재) — 문서만 보고 만든
    1차 수정안이 놓친 세부를 실제 테스트 실행이 잡아내는지 확인하는 검증 실험용.
    """
    assert calculate_discount(100_000, UserGrade.PLATINUM, "SAVE3000") == 15_000
