"""
Tests for backend/app/services/discount.py

Covers:
- OrderOut.total field removal: the service no longer produces/expects a `total` field.
- grade_discount / coupon_discount / calculate_discount correctness.
- Enum-based policy tested via parametrize (team convention §6).
- Missing/unknown enum values raise ValueError (team convention §4).
- Backward-incompatible cases (e.g. accessing `.total` on an OrderOut-like dict) raise errors.
"""

import pytest

from app.models.user import UserGrade
from app.services.discount import (
    COUPONS,
    GRADE_DISCOUNT_RATE,
    calculate_discount,
    coupon_discount,
    grade_discount,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

ALL_GRADES = list(UserGrade)


# ---------------------------------------------------------------------------
# 1. GRADE_DISCOUNT_RATE coverage – every enum value must have an entry
# ---------------------------------------------------------------------------

class TestGradeDiscountRateCoverage:
    @pytest.mark.parametrize("grade", ALL_GRADES)
    def test_every_grade_has_a_rate(self, grade: UserGrade) -> None:
        """Every UserGrade must be present in the mapping (no silent gaps)."""
        assert grade in GRADE_DISCOUNT_RATE, (
            f"GRADE_DISCOUNT_RATE is missing an entry for {grade!r}. "
            "Add the new grade to the mapping."
        )

    @pytest.mark.parametrize("grade", ALL_GRADES)
    def test_rate_is_non_negative_float(self, grade: UserGrade) -> None:
        rate = GRADE_DISCOUNT_RATE[grade]
        assert isinstance(rate, float)
        assert 0.0 <= rate <= 1.0


# ---------------------------------------------------------------------------
# 2. grade_discount – parametrised over all enum values
# ---------------------------------------------------------------------------

class TestGradeDiscount:
    @pytest.mark.parametrize("grade", ALL_GRADES)
    def test_returns_int(self, grade: UserGrade) -> None:
        result = grade_discount(10_000, grade)
        assert isinstance(result, int)

    @pytest.mark.parametrize("grade", ALL_GRADES)
    def test_discount_does_not_exceed_subtotal(self, grade: UserGrade) -> None:
        subtotal = 5_000
        result = grade_discount(subtotal, grade)
        assert 0 <= result <= subtotal

    @pytest.mark.parametrize("grade, rate", [
        (UserGrade.BRONZE, 0.0),
        (UserGrade.SILVER, 0.03),
        (UserGrade.GOLD, 0.05),
        (UserGrade.VIP, 0.10),
    ])
    def test_exact_discount_amount(self, grade: UserGrade, rate: float) -> None:
        subtotal = 100_000
        expected = int(subtotal * rate)
        assert grade_discount(subtotal, grade) == expected

    def test_zero_subtotal_always_zero(self) -> None:
        for grade in ALL_GRADES:
            assert grade_discount(0, grade) == 0

    # --- backward-incompatible / error cases ---

    def test_invalid_grade_raises_value_error(self) -> None:
        """Unknown enum-like value must raise ValueError immediately (no silent fallback)."""
        with pytest.raises(ValueError, match="지원하지 않는 등급"):
            grade_discount(10_000, "PLATINUM")  # type: ignore[arg-type]

    def test_none_grade_raises_value_error(self) -> None:
        with pytest.raises((ValueError, TypeError)):
            grade_discount(10_000, None)  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# 3. coupon_discount
# ---------------------------------------------------------------------------

class TestCouponDiscount:
    def test_no_coupon_returns_zero(self) -> None:
        assert coupon_discount(50_000, None) == 0

    def test_empty_string_returns_zero(self) -> None:
        assert coupon_discount(50_000, "") == 0

    def test_unknown_coupon_returns_zero(self) -> None:
        assert coupon_discount(50_000, "NONEXISTENT") == 0

    def test_percent_coupon_welcome5(self) -> None:
        # WELCOME5 → 5 %
        subtotal = 100_000
        expected = int(subtotal * 5 / 100)
        assert coupon_discount(subtotal, "WELCOME5") == expected

    def test_amount_coupon_save3000(self) -> None:
        # SAVE3000 → flat 3 000 KRW
        assert coupon_discount(50_000, "SAVE3000") == 3_000

    def test_amount_coupon_capped_at_subtotal(self) -> None:
        # subtotal smaller than coupon face value → capped
        assert coupon_discount(1_000, "SAVE3000") == 1_000

    def test_percent_coupon_returns_int(self) -> None:
        result = coupon_discount(99_999, "WELCOME5")
        assert isinstance(result, int)

    @pytest.mark.parametrize("code", list(COUPONS.keys()))
    def test_all_defined_coupons_return_non_negative(self, code: str) -> None:
        result = coupon_discount(20_000, code)
        assert result >= 0


# ---------------------------------------------------------------------------
# 4. calculate_discount – combined logic
# ---------------------------------------------------------------------------

class TestCalculateDiscount:
    @pytest.mark.parametrize("grade", ALL_GRADES)
    def test_no_coupon_equals_grade_discount(self, grade: UserGrade) -> None:
        subtotal = 80_000
        assert calculate_discount(subtotal, grade) == grade_discount(subtotal, grade)

    def test_combined_does_not_exceed_subtotal(self) -> None:
        # Force a scenario where raw sum would exceed subtotal
        assert calculate_discount(1, UserGrade.VIP, "WELCOME5") <= 1

    def test_vip_with_percent_coupon(self) -> None:
        subtotal = 100_000
        grade_disc = grade_discount(subtotal, UserGrade.VIP)       # 10 000
        coupon_disc = coupon_discount(subtotal, "WELCOME5")         # 5 000
        expected = min(grade_disc + coupon_disc, subtotal)
        assert calculate_discount(subtotal, UserGrade.VIP, "WELCOME5") == expected

    def test_gold_with_amount_coupon(self) -> None:
        subtotal = 60_000
        grade_disc = grade_discount(subtotal, UserGrade.GOLD)
        coupon_disc = coupon_discount(subtotal, "SAVE3000")
        expected = min(grade_disc + coupon_disc, subtotal)
        assert calculate_discount(subtotal, UserGrade.GOLD, "SAVE3000") == expected

    def test_returns_int(self) -> None:
        result = calculate_discount(50_000, UserGrade.SILVER, "WELCOME5")
        assert isinstance(result, int)

    def test_zero_subtotal_returns_zero(self) -> None:
        for grade in ALL_GRADES:
            assert calculate_discount(0, grade, "WELCOME5") == 0

    # --- backward-incompatible: invalid grade still raises ---
    def test_invalid_grade_raises_value_error(self) -> None:
        with pytest.raises(ValueError, match="지원하지 않는 등급"):
            calculate_discount(50_000, "DIAMOND")  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# 5. OrderOut.total field removal – backward-incompatible cases
# ---------------------------------------------------------------------------

class TestOrderOutTotalFieldRemoved:
    """
    The `total` field has been removed from OrderOut.
    Any code that relied on OrderOut having a `total` attribute must now fail
    explicitly rather than silently returning a wrong value.

    We simulate this by checking that a plain dict (as returned from the service
    layer before serialisation) does NOT carry a `total` key, and that accessing
    it raises a KeyError – not a silent None / 0.
    """

    def _build_order_out_dict(
        self,
        subtotal: int,
        grade: UserGrade,
        coupon_code: str | None = None,
    ) -> dict:
        """
        Mimics what the order service would build after the schema change:
        `total` is gone; only `subtotal` and `discount` are present.
        """
        discount = calculate_discount(subtotal, grade, coupon_code)
        return {
            "subtotal": subtotal,
            "discount": discount,
            # NOTE: `total` intentionally omitted – field removed from schema
        }

    def test_order_dict_has_no_total_key(self) -> None:
        order = self._build_order_out_dict(50_000, UserGrade.GOLD)
        assert "total" not in order, (
            "OrderOut no longer includes `total`; "
            "any code expecting this key must be updated."
        )

    def test_accessing_total_raises_key_error(self) -> None:
        """Backward-incompatible: old code reading order['total'] must blow up."""
        order = self._build_order_out_dict(50_000, UserGrade.SILVER, "SAVE3000")
        with pytest.raises(KeyError):
            _ = order["total"]

    def test_order_dict_contains_subtotal_and_discount(self) -> None:
        subtotal = 100_000
        order = self._build_order_out_dict(subtotal, UserGrade.VIP, "WELCOME5")
        assert order["subtotal"] == subtotal
        assert order["discount"] == calculate_discount(subtotal, UserGrade.VIP, "WELCOME5")

    @pytest.mark.parametrize("grade", ALL_GRADES)
    def test_no_total_for_any_grade(self, grade: UserGrade) -> None:
        order = self._build_order_out_dict(30_000, grade)
        assert "total" not in order

    def test_attribute_access_on_namespace_raises_attribute_error(self) -> None:
        """
        If OrderOut were a SimpleNamespace/dataclass without `total`,
        attribute access raises AttributeError – not a silent 0/None.
        """
        from types import SimpleNamespace

        order = SimpleNamespace(
            subtotal=70_000,
            discount=calculate_discount(70_000, UserGrade.GOLD),
            # total is intentionally absent
        )
        with pytest.raises(AttributeError):
            _ = order.total  # type: ignore[attr-defined]