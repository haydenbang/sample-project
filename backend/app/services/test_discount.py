"""Tests for discount service with UserGrade enum changes.

Tests verify that the discount service correctly handles the new PLATINUM grade
and maintains backward compatibility with existing grades.
"""

import pytest
from app.models.user import UserGrade
from app.services.discount import (
    grade_discount,
    coupon_discount,
    calculate_discount,
    GRADE_DISCOUNT_RATE,
    COUPONS,
)


class TestGradeDiscountRates:
    """Test that GRADE_DISCOUNT_RATE mapping includes all enum values."""

    def test_all_grades_have_discount_rates(self):
        """All UserGrade enum values should be in GRADE_DISCOUNT_RATE."""
        for grade in UserGrade:
            assert grade in GRADE_DISCOUNT_RATE, (
                f"Grade {grade} missing from GRADE_DISCOUNT_RATE"
            )

    def test_platinum_grade_exists_and_has_rate(self):
        """New PLATINUM grade should exist and have correct discount rate."""
        assert hasattr(UserGrade, "PLATINUM"), "PLATINUM grade not found in UserGrade enum"
        assert UserGrade.PLATINUM in GRADE_DISCOUNT_RATE
        assert GRADE_DISCOUNT_RATE[UserGrade.PLATINUM] == 0.08

    def test_all_expected_grades_present(self):
        """Verify all expected grades are in enum."""
        expected_grades = {"BRONZE", "SILVER", "GOLD", "PLATINUM", "VIP"}
        actual_grades = {grade.value for grade in UserGrade}
        assert actual_grades == expected_grades, (
            f"Expected grades {expected_grades}, got {actual_grades}"
        )

    def test_discount_rates_are_correct(self):
        """Verify discount rates match specification."""
        expected_rates = {
            UserGrade.BRONZE: 0.0,
            UserGrade.SILVER: 0.03,
            UserGrade.GOLD: 0.05,
            UserGrade.PLATINUM: 0.08,
            UserGrade.VIP: 0.10,
        }
        assert GRADE_DISCOUNT_RATE == expected_rates


class TestGradeDiscount:
    """Test grade_discount function with all grades including PLATINUM."""

    @pytest.mark.parametrize("grade,expected_rate", [
        (UserGrade.BRONZE, 0.0),
        (UserGrade.SILVER, 0.03),
        (UserGrade.GOLD, 0.05),
        (UserGrade.PLATINUM, 0.08),
        (UserGrade.VIP, 0.10),
    ])
    def test_grade_discount_calculation(self, grade, expected_rate):
        """Test discount calculation for each grade."""
        subtotal = 10000
        expected_discount = int(subtotal * expected_rate)
        assert grade_discount(subtotal, grade) == expected_discount

    def test_grade_discount_platinum_specific(self):
        """Test PLATINUM grade discount is 8%."""
        subtotal = 100000
        discount = grade_discount(subtotal, UserGrade.PLATINUM)
        assert discount == 8000

    def test_grade_discount_zero_subtotal(self):
        """Test discount on zero subtotal."""
        for grade in UserGrade:
            assert grade_discount(0, grade) == 0

    def test_grade_discount_rounding(self):
        """Test that discounts are properly truncated to integers."""
        subtotal = 1000
        # Silver rate 0.03: 1000 * 0.03 = 30
        assert grade_discount(subtotal, UserGrade.SILVER) == 30
        # VIP rate 0.10: 1000 * 0.10 = 100
        assert grade_discount(subtotal, UserGrade.VIP) == 100

    def test_grade_discount_with_fractional_result(self):
        """Test rounding when discount calculation results in fraction."""
        subtotal = 333
        # Silver: 333 * 0.03 = 9.99 -> 9
        assert grade_discount(subtotal, UserGrade.SILVER) == 9
        # Gold: 333 * 0.05 = 16.65 -> 16
        assert grade_discount(subtotal, UserGrade.GOLD) == 16


class TestCouponDiscount:
    """Test coupon_discount function."""

    def test_valid_percent_coupon(self):
        """Test valid percentage coupon."""
        subtotal = 10000
        discount = coupon_discount(subtotal, "WELCOME5")
        assert discount == 500  # 10000 * 5 / 100

    def test_valid_amount_coupon(self):
        """Test valid fixed amount coupon."""
        subtotal = 10000
        discount = coupon_discount(subtotal, "SAVE3000")
        assert discount == 3000

    def test_amount_coupon_capped_at_subtotal(self):
        """Test that amount coupon is capped at subtotal."""
        subtotal = 2000
        discount = coupon_discount(subtotal, "SAVE3000")
        assert discount == 2000  # min(3000, 2000)

    def test_invalid_coupon_code(self):
        """Test that invalid coupon code returns 0."""
        subtotal = 10000
        assert coupon_discount(subtotal, "INVALID") == 0

    def test_none_coupon_code(self):
        """Test that None coupon code returns 0."""
        subtotal = 10000
        assert coupon_discount(subtotal, None) == 0

    def test_empty_coupon_code(self):
        """Test that empty string coupon code returns 0."""
        subtotal = 10000
        assert coupon_discount(subtotal, "") == 0

    def test_coupon_percent_rounding(self):
        """Test that percent coupon is properly rounded."""
        subtotal = 333
        # 333 * 5 / 100 = 16.65 -> 16
        assert coupon_discount(subtotal, "WELCOME5") == 16

    def test_coupon_zero_subtotal(self):
        """Test coupon on zero subtotal."""
        assert coupon_discount(0, "WELCOME5") == 0
        assert coupon_discount(0, "SAVE3000") == 0


class TestCalculateDiscount:
    """Test combined discount calculation."""

    def test_grade_and_coupon_discount_combined(self):
        """Test that grade and coupon discounts are properly combined."""
        subtotal = 10000
        # VIP (10%) + WELCOME5 (5%) = 1000 + 500 = 1500
        discount = calculate_discount(subtotal, UserGrade.VIP, "WELCOME5")
        assert discount == 1500

    def test_platinum_grade_with_coupon(self):
        """Test PLATINUM grade combined with coupon."""
        subtotal = 10000
        # PLATINUM (8%) + WELCOME5 (5%) = 800 + 500 = 1300
        discount = calculate_discount(subtotal, UserGrade.PLATINUM, "WELCOME5")
        assert discount == 1300

    def test_discount_capped_at_subtotal(self):
        """Test that total discount cannot exceed subtotal."""
        subtotal = 1000
        # VIP (10%) + SAVE3000 (3000) = 100 + 1000 = 1100
        # capped at subtotal
        discount = calculate_discount(subtotal, UserGrade.VIP, "SAVE3000")
        assert discount == 1000

    def test_no_coupon(self):
        """Test discount with no coupon code."""
        subtotal = 10000
        discount = calculate_discount(subtotal, UserGrade.GOLD, None)
        assert discount == 500  # Gold 5%

    def test_no_coupon_empty_string(self):
        """Test discount with empty string coupon code."""
        subtotal = 10000
        discount = calculate_discount(subtotal, UserGrade.SILVER)
        assert discount == 300  # Silver 3%

    def test_bronze_with_coupon(self):
        """Test BRONZE grade (0% discount) with coupon."""
        subtotal = 10000
        # BRONZE (0%) + WELCOME5 (5%) = 0 + 500 = 500
        discount = calculate_discount(subtotal, UserGrade.BRONZE, "WELCOME5")
        assert discount == 500

    def test_all_grades_with_coupon(self):
        """Test all grades work with coupon discount."""
        subtotal = 10000
        coupon = "WELCOME5"
        
        for grade in UserGrade:
            discount = calculate_discount(subtotal, grade, coupon)
            grade_part = grade_discount(subtotal, grade)
            coupon_part = coupon_discount(subtotal, coupon)
            expected = min(grade_part + coupon_part, subtotal)
            assert discount == expected, (
                f"Discount mismatch for grade {grade}: "
                f"expected {expected}, got {discount}"
            )

    def test_all_grades_without_coupon(self):
        """Test all grades work without coupon."""
        subtotal = 10000
        
        for grade in UserGrade:
            discount = calculate_discount(subtotal, grade)
            expected = grade_discount(subtotal, grade)
            assert discount == expected, (
                f"Discount mismatch for grade {grade}: "
                f"expected {expected}, got {discount}"
            )

    def test_zero_subtotal_all_grades(self):
        """Test zero subtotal with all grades and coupons."""
        for grade in UserGrade:
            for coupon in [None, "WELCOME5", "SAVE3000"]:
                discount = calculate_discount(0, grade, coupon)
                assert discount == 0

    def test_large_subtotal(self):
        """Test with large subtotal."""
        subtotal = 1000000
        discount = calculate_discount(subtotal, UserGrade.PLATINUM, "WELCOME5")
        # PLATINUM 8% = 80000, WELCOME5 5% = 50000, total = 130000
        assert discount == 130000

    def test_discount_never_negative(self):
        """Test that discount is never negative."""
        for grade in UserGrade:
            for coupon in [None, "WELCOME5", "SAVE3000", "INVALID"]:
                discount = calculate_discount(1000, grade, coupon)
                assert discount >= 0

    def test_discount_never_exceeds_subtotal(self):
        """Test that discount never exceeds subtotal."""
        for grade in UserGrade:
            for coupon in [None, "WELCOME5", "SAVE3000"]:
                subtotal = 5000
                discount = calculate_discount(subtotal, grade, coupon)
                assert discount <= subtotal


class TestBackwardCompatibility:
    """Test backward compatibility with grades that existed before PLATINUM."""

    def test_existing_grades_unchanged(self):
        """Verify existing grades have unchanged discount rates."""
        original_rates = {
            UserGrade.BRONZE: 0.0,
            UserGrade.SILVER: 0.03,
            UserGrade.GOLD: 0.05,
            UserGrade.VIP: 0.10,
        }
        
        for grade, rate in original_rates.items():
            assert GRADE_DISCOUNT_RATE[grade] == rate

    def test_existing_functions_work_unchanged(self):
        """Test that existing function signatures and behavior are unchanged."""
        subtotal = 10000
        
        # These should work exactly as before
        assert grade_discount(subtotal, UserGrade.BRONZE) == 0
        assert grade_discount(subtotal, UserGrade.SILVER) == 300
        assert grade_discount(subtotal, UserGrade.GOLD) == 500
        assert grade_discount(subtotal, UserGrade.VIP) == 1000
        
        assert coupon_discount(subtotal, "WELCOME5") == 500
        assert coupon_discount(subtotal, "SAVE3000") == 3000
        
        assert calculate_discount(subtotal, UserGrade.GOLD) == 500
        assert calculate_discount(subtotal, UserGrade.VIP, "WELCOME5") == 1500

    def test_coupons_unchanged(self):
        """Verify coupon definitions are unchanged."""
        assert COUPONS["WELCOME5"] == ("PERCENT", 5)
        assert COUPONS["SAVE3000"] == ("AMOUNT", 3000)
        assert len(COUPONS) == 2


class TestEnumValidation:
    """Test that UserGrade enum is properly structured."""

    def test_usergarde_is_enum(self):
        """Test that UserGrade is an Enum."""
        from enum import Enum
        assert issubclass(UserGrade, Enum)

    def test_enum_values_are_strings(self):
        """Test that all enum values are strings."""
        for grade in UserGrade:
            assert isinstance(grade.value, str)

    def test_enum_case_sensitivity(self):
        """Test that accessing non-existent grades raises AttributeError."""
        with pytest.raises(AttributeError):
            _ = UserGrade.platinum  # lowercase should fail
        
        # These should work
        assert UserGrade.PLATINUM is not None
        assert UserGrade.BRONZE is not None

    def test_enum_iteration_includes_platinum(self):
        """Test that iterating UserGrade includes PLATINUM."""
        grades = list(UserGrade)
        assert len(grades) == 5
        assert UserGrade.PLATINUM in grades