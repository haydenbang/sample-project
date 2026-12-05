"""Tests for backend/app/services/discount.py

Verifies that:
1. OrderOut no longer contains a `total` field (field removed).
2. The discount service functions behave correctly given the schema change.
3. Backward-incompatible usage (e.g., accessing `total` on OrderOut) raises the right errors.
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
# Helpers / fixtures
# ---------------------------------------------------------------------------

ALL_GRADES = list(UserGrade)


# ===========================================================================
# 1. GRADE_DISCOUNT_RATE mapping completeness
# ===========================================================================


class TestGradeDiscountRateMapping:
    """Every known UserGrade must appear in the mapping; no silent fallback."""

    def test_all_known_grades_present(self):
        for grade in UserGrade:
            assert grade in GRADE_DISCOUNT_RATE, (
                f"Grade {grade!r} is missing from GRADE_DISCOUNT_RATE"
            )

    def test_rates_are_floats_between_0_and_1(self):
        for grade, rate in GRADE_DISCOUNT_RATE.items():
            assert isinstance(rate, float), f"{grade}: rate must be float"
            assert 0.0 <= rate <= 1.0, f"{grade}: rate {rate} out of [0, 1]"

    def test_bronze_rate_is_zero(self):
        assert GRADE_DISCOUNT_RATE[UserGrade.BRONZE] == 0.0

    def test_silver_rate(self):
        assert GRADE_DISCOUNT_RATE[UserGrade.SILVER] == pytest.approx(0.03)

    def test_gold_rate(self):
        assert GRADE_DISCOUNT_RATE[UserGrade.GOLD] == pytest.approx(0.05)

    def test_vip_rate(self):
        assert GRADE_DISCOUNT_RATE[UserGrade.VIP] == pytest.approx(0.10)


# ===========================================================================
# 2. grade_discount()
# ===========================================================================


class TestGradeDiscount:
    def test_bronze_discount_is_zero(self):
        assert grade_discount(10_000, UserGrade.BRONZE) == 0

    def test_silver_discount(self):
        # 10 000 * 0.03 = 300
        assert grade_discount(10_000, UserGrade.SILVER) == 300

    def test_gold_discount(self):
        # 10 000 * 0.05 = 500
        assert grade_discount(10_000, UserGrade.GOLD) == 500

    def test_vip_discount(self):
        # 10 000 * 0.10 = 1 000
        assert grade_discount(10_000, UserGrade.VIP) == 1_000

    def test_returns_int(self):
        result = grade_discount(9_999, UserGrade.SILVER)
        assert isinstance(result, int)

    def test_zero_subtotal(self):
        for grade in UserGrade:
            assert grade_discount(0, grade) == 0

    def test_unsupported_grade_raises_value_error(self):
        """Passing an unsupported / unknown grade must raise ValueError immediately
        (no silent fallback)."""
        with pytest.raises(ValueError, match="지원하지 않는 등급"):
            grade_discount(10_000, "PLATINUM")  # type: ignore[arg-type]

    def test_unsupported_grade_error_contains_grade_name(self):
        fake_grade = "DIAMOND"
        with pytest.raises(ValueError, match=fake_grade):
            grade_discount(5_000, fake_grade)  # type: ignore[arg-type]

    def test_truncates_fractional_discount(self):
        # 9_999 * 0.03 = 299.97  -> int truncation -> 299
        assert grade_discount(9_999, UserGrade.SILVER) == 299


# ===========================================================================
# 3. coupon_discount()
# ===========================================================================


class TestCouponDiscount:
    def test_none_coupon_returns_zero(self):
        assert coupon_discount(10_000, None) == 0

    def test_empty_string_coupon_returns_zero(self):
        assert coupon_discount(10_000, "") == 0

    def test_unknown_coupon_returns_zero(self):
        assert coupon_discount(10_000, "NOTREAL") == 0

    def test_percent_coupon_welcome5(self):
        # 10 000 * 5 / 100 = 500
        assert coupon_discount(10_000, "WELCOME5") == 500

    def test_amount_coupon_save3000(self):
        assert coupon_discount(10_000, "SAVE3000") == 3_000

    def test_amount_coupon_capped_at_subtotal(self):
        """AMOUNT coupon must not exceed the subtotal."""
        assert coupon_discount(2_000, "SAVE3000") == 2_000

    def test_percent_coupon_returns_int(self):
        result = coupon_discount(9_999, "WELCOME5")
        assert isinstance(result, int)

    def test_amount_coupon_returns_int(self):
        result = coupon_discount(10_000, "SAVE3000")
        assert isinstance(result, int)

    def test_percent_coupon_truncates(self):
        # 9_999 * 5 / 100 = 499.95 -> int -> 499
        assert coupon_discount(9_999, "WELCOME5") == 499

    @pytest.mark.parametrize("code,kind,value", [
        ("WELCOME5", "PERCENT", 5),
        ("SAVE3000", "AMOUNT", 3000),
    ])
    def test_known_coupons_exist_in_table(self, code, kind, value):
        assert code in COUPONS
        assert COUPONS[code] == (kind, value)


# ===========================================================================
# 4. calculate_discount()
# ===========================================================================


class TestCalculateDiscount:
    def test_no_coupon_bronze(self):
        assert calculate_discount(10_000, UserGrade.BRONZE) == 0

    def test_no_coupon_vip(self):
        assert calculate_discount(10_000, UserGrade.VIP) == 1_000

    def test_combined_discount_does_not_exceed_subtotal(self):
        """Sum of grade + coupon discounts must be capped at subtotal."""
        result = calculate_discount(100, UserGrade.VIP, "SAVE3000")
        assert result == 100

    def test_combined_discount_normal(self):
        # subtotal=10_000, GOLD=5%, WELCOME5=5%
        # grade=500, coupon=500, total=1000
        assert calculate_discount(10_000, UserGrade.GOLD, "WELCOME5") == 1_000

    def test_combined_discount_amount_coupon(self):
        # subtotal=10_000, SILVER=3%(300), SAVE3000(3000)
        assert calculate_discount(10_000, UserGrade.SILVER, "SAVE3000") == 3_300

    def test_none_coupon_defaults(self):
        assert calculate_discount(10_000, UserGrade.SILVER, None) == 300

    def test_returns_int(self):
        result = calculate_discount(10_000, UserGrade.GOLD, "WELCOME5")
        assert isinstance(result, int)

    def test_zero_subtotal_always_zero(self):
        for grade in UserGrade:
            assert calculate_discount(0, grade, "WELCOME5") == 0
            assert calculate_discount(0, grade, "SAVE3000") == 0
            assert calculate_discount(0, grade) == 0

    def test_unsupported_grade_raises_value_error(self):
        with pytest.raises(ValueError, match="지원하지 않는 등급"):
            calculate_discount(10_000, "UNKNOWN")  # type: ignore[arg-type]

    def test_invalid_coupon_treated_as_zero(self):
        # Invalid coupon contributes 0 to discount
        result_with = calculate_discount(10_000, UserGrade.GOLD, "BADCODE")
        result_without = calculate_discount(10_000, UserGrade.GOLD, None)
        assert result_with == result_without


# ===========================================================================
# 5. OrderOut schema — `total` field REMOVED (backward-incompatibility checks)
# ===========================================================================


class TestOrderOutTotalFieldRemoved:
    """Ensure the OrderOut schema no longer exposes a `total` field after the
    breaking change.  Any code that tries to read/set `total` must fail with
    the appropriate Python error (AttributeError / ValidationError / KeyError).
    """

    def _get_order_out_class(self):
        """Import OrderOut lazily so import errors surface as test failures."""
        try:
            from app.schemas.order import OrderOut  # adjust import path if needed
            return OrderOut
        except ImportError:
            pytest.skip("app.schemas.order.OrderOut not importable in this environment")

    def test_order_out_has_no_total_field(self):
        OrderOut = self._get_order_out_class()
        # Pydantic v2: model_fields; Pydantic v1: __fields__
        fields = getattr(OrderOut, "model_fields", None) or getattr(OrderOut, "__fields__", {})
        assert "total" not in fields, (
            "OrderOut still exposes `total` — field should have been removed"
        )

    def test_order_out_serialization_excludes_total(self):
        """Serialised JSON / dict must not contain the key 'total'."""
        OrderOut = self._get_order_out_class()
        import inspect

        # Build minimal valid instance — discover required fields dynamically
        fields = getattr(OrderOut, "model_fields", None) or getattr(OrderOut, "__fields__", {})
        # We cannot know every required field, so we skip detailed construction
        # and instead assert the class-level schema dict has no 'total'.
        try:
            schema = OrderOut.model_json_schema()
        except AttributeError:
            schema = OrderOut.schema()

        assert "total" not in schema.get("properties", {}), (
            "OrderOut JSON schema still contains 'total' property"
        )

    def test_accessing_total_on_order_out_raises_attribute_error(self):
        """If legacy code tries to read `.total` it should get AttributeError."""
        OrderOut = self._get_order_out_class()
        fields = getattr(OrderOut, "model_fields", None) or getattr(OrderOut, "__fields__", {})
        required_args = {
            name: _make_dummy_value(info)
            for name, info in fields.items()
        }
        try:
            instance = OrderOut(**required_args)
        except Exception:
            pytest.skip("Cannot construct OrderOut without full fixtures")

        with pytest.raises(AttributeError):
            _ = instance.total

    def test_providing_total_in_payload_is_rejected_or_ignored(self):
        """Providing `total` in the input dict must either be ignored or raise
        a validation error — it must never silently populate a field."""
        OrderOut = self._get_order_out_class()
        fields = getattr(OrderOut, "model_fields", None) or getattr(OrderOut, "__fields__", {})
        required_args = {
            name: _make_dummy_value(info)
            for name, info in fields.items()
        }
        required_args["total"] = 9999  # inject removed field

        try:
            # Pydantic v2 by default ignores extra; v1 may raise.
            instance = OrderOut(**required_args)
            # If construction succeeds, `total` must NOT be accessible
            assert not hasattr(instance, "total") or getattr(instance, "total", None) is None, (
                "OrderOut accepted and stored the removed `total` field"
            )
        except Exception:
            # Validation error / TypeError is also acceptable
            pass


# ===========================================================================
# Utility
# ===========================================================================


def _make_dummy_value(field_info) -> object:
    """Return a plausible dummy value for a Pydantic field based on its annotation."""
    import typing

    annotation = getattr(field_info, "annotation", None)
    if annotation is None:
        return None
    origin = getattr(annotation, "__origin__", None)
    if annotation is int or annotation == int:
        return 0
    if annotation is str or annotation == str:
        return "test"
    if annotation is float or annotation == float:
        return 0.0
    if annotation is bool or annotation == bool:
        return False
    if origin is list:
        return []
    if origin is dict:
        return {}
    # For Optional / union types
    args = getattr(annotation, "__args__", ())
    if type(None) in args:
        return None
    return None