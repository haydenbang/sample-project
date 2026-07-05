"""Tests for user schema validation and serialization."""

import pytest
from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, ValidationError

from app.models.user import UserGrade, UserRole
from app.schemas.user import UserOut, UserListOut, UserGradeUpdate


class TestUserGradeEnum:
    """Test UserGrade enum values and validation."""

    def test_valid_grade_values(self):
        """Test that all valid grade values are accepted."""
        valid_grades = ["BRONZE", "GOLD", "PLATINUM", "SILVER", "VIP"]
        for grade_value in valid_grades:
            # Should not raise ValidationError
            user_grade = UserGrade(grade_value)
            assert user_grade.value == grade_value

    def test_new_platinum_grade_value(self):
        """Test that the new PLATINUM grade is recognized."""
        platinum_grade = UserGrade("PLATINUM")
        assert platinum_grade == UserGrade.PLATINUM
        assert platinum_grade.value == "PLATINUM"

    def test_original_grade_values_still_work(self):
        """Test that original grade values are still accepted."""
        original_grades = ["BRONZE", "GOLD", "SILVER", "VIP"]
        for grade_value in original_grades:
            grade = UserGrade(grade_value)
            assert grade.value == grade_value

    def test_invalid_grade_value_raises_error(self):
        """Test that invalid grade values raise ValueError."""
        with pytest.raises(ValueError):
            UserGrade("INVALID_GRADE")

    def test_invalid_grade_value_in_schema_raises_validation_error(self):
        """Test that invalid grade in schema raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            UserGradeUpdate(grade="INVALID_GRADE")
        assert "Input should be" in str(exc_info.value) or "enum" in str(exc_info.value).lower()


class TestUserOutSchema:
    """Test UserOut schema validation and serialization."""

    def test_user_out_with_platinum_grade(self):
        """Test UserOut serialization with new PLATINUM grade."""
        user_data = {
            "id": 1,
            "email": "user@example.com",
            "full_name": "John Doe",
            "role": UserRole.USER,
            "grade": UserGrade.PLATINUM,
            "is_active": True,
            "created_at": datetime.now(),
        }
        user = UserOut(**user_data)
        assert user.grade == UserGrade.PLATINUM
        assert user.id == 1
        assert user.email == "user@example.com"

    def test_user_out_with_original_grades(self):
        """Test UserOut with original grade values."""
        original_grades = [UserGrade.BRONZE, UserGrade.GOLD, UserGrade.SILVER, UserGrade.VIP]
        for grade in original_grades:
            user_data = {
                "id": 1,
                "email": "user@example.com",
                "full_name": "Jane Doe",
                "role": UserRole.USER,
                "grade": grade,
                "is_active": True,
                "created_at": datetime.now(),
            }
            user = UserOut(**user_data)
            assert user.grade == grade

    def test_user_out_serialization_to_dict(self):
        """Test UserOut serialization to dictionary."""
        created_at = datetime.now()
        user_data = {
            "id": 2,
            "email": "platinum@example.com",
            "full_name": "Platinum Member",
            "role": UserRole.USER,
            "grade": UserGrade.PLATINUM,
            "is_active": True,
            "created_at": created_at,
        }
        user = UserOut(**user_data)
        user_dict = user.model_dump()
        assert user_dict["grade"] == UserGrade.PLATINUM
        assert user_dict["id"] == 2

    def test_user_out_missing_required_field(self):
        """Test UserOut raises error when required field is missing."""
        user_data = {
            "id": 1,
            "email": "user@example.com",
            "full_name": "John Doe",
            "role": UserRole.USER,
            # Missing "grade" field
            "is_active": True,
            "created_at": datetime.now(),
        }
        with pytest.raises(ValidationError):
            UserOut(**user_data)

    def test_user_out_invalid_email(self):
        """Test UserOut raises error for invalid email."""
        user_data = {
            "id": 1,
            "email": "invalid-email",
            "full_name": "John Doe",
            "role": UserRole.USER,
            "grade": UserGrade.PLATINUM,
            "is_active": True,
            "created_at": datetime.now(),
        }
        with pytest.raises(ValidationError):
            UserOut(**user_data)

    def test_user_out_from_attributes(self):
        """Test UserOut from_attributes configuration works."""
        class MockUser:
            id = 1
            email = "mock@example.com"
            full_name = "Mock User"
            role = UserRole.USER
            grade = UserGrade.PLATINUM
            is_active = True
            created_at = datetime.now()

        user = UserOut.model_validate(MockUser())
        assert user.id == 1
        assert user.grade == UserGrade.PLATINUM


class TestUserListOutSchema:
    """Test UserListOut schema validation."""

    def test_user_list_out_with_platinum_grades(self):
        """Test UserListOut with users having PLATINUM grades."""
        created_at = datetime.now()
        users_data = [
            {
                "id": 1,
                "email": "user1@example.com",
                "full_name": "User One",
                "role": UserRole.USER,
                "grade": UserGrade.PLATINUM,
                "is_active": True,
                "created_at": created_at,
            },
            {
                "id": 2,
                "email": "user2@example.com",
                "full_name": "User Two",
                "role": UserRole.USER,
                "grade": UserGrade.GOLD,
                "is_active": True,
                "created_at": created_at,
            },
        ]
        user_list = UserListOut(items=[UserOut(**u) for u in users_data], total=2, page=1, size=10)
        assert len(user_list.items) == 2
        assert user_list.items[0].grade == UserGrade.PLATINUM
        assert user_list.items[1].grade == UserGrade.GOLD
        assert user_list.total == 2

    def test_user_list_out_pagination(self):
        """Test UserListOut pagination fields."""
        user_list = UserListOut(items=[], total=100, page=2, size=20)
        assert user_list.page == 2
        assert user_list.size == 20
        assert user_list.total == 100


class TestUserGradeUpdateSchema:
    """Test UserGradeUpdate schema validation."""

    def test_grade_update_with_platinum(self):
        """Test UserGradeUpdate with PLATINUM grade."""
        update = UserGradeUpdate(grade=UserGrade.PLATINUM)
        assert update.grade == UserGrade.PLATINUM

    def test_grade_update_with_all_valid_grades(self):
        """Test UserGradeUpdate with all valid grades."""
        valid_grades = [
            UserGrade.BRONZE,
            UserGrade.GOLD,
            UserGrade.PLATINUM,
            UserGrade.SILVER,
            UserGrade.VIP,
        ]
        for grade in valid_grades:
            update = UserGradeUpdate(grade=grade)
            assert update.grade == grade

    def test_grade_update_with_string_value(self):
        """Test UserGradeUpdate accepts string grade values."""
        update = UserGradeUpdate(grade="PLATINUM")
        assert update.grade == UserGrade.PLATINUM

    def test_grade_update_with_invalid_grade(self):
        """Test UserGradeUpdate rejects invalid grades."""
        with pytest.raises(ValidationError):
            UserGradeUpdate(grade="INVALID")

    def test_grade_update_missing_grade_field(self):
        """Test UserGradeUpdate requires grade field."""
        with pytest.raises(ValidationError):
            UserGradeUpdate()

    def test_grade_update_serialization(self):
        """Test UserGradeUpdate serialization."""
        update = UserGradeUpdate(grade=UserGrade.PLATINUM)
        update_dict = update.model_dump()
        assert update_dict["grade"] == UserGrade.PLATINUM


class TestBackwardCompatibility:
    """Test backward compatibility with schema changes."""

    def test_existing_data_still_works_with_new_schema(self):
        """Test that data with old grades still validates correctly."""
        old_grade_users = [
            {
                "id": 1,
                "email": "bronze@example.com",
                "full_name": "Bronze User",
                "role": UserRole.USER,
                "grade": UserGrade.BRONZE,
                "is_active": True,
                "created_at": datetime.now(),
            },
            {
                "id": 2,
                "email": "vip@example.com",
                "full_name": "VIP User",
                "role": UserRole.USER,
                "grade": UserGrade.VIP,
                "is_active": True,
                "created_at": datetime.now(),
            },
        ]
        for user_data in old_grade_users:
            user = UserOut(**user_data)
            assert user.grade in [UserGrade.BRONZE, UserGrade.VIP]

    def test_grade_comparison(self):
        """Test that grade enum values can be compared."""
        platinum = UserGrade.PLATINUM
        gold = UserGrade.GOLD
        assert platinum != gold
        assert platinum == UserGrade.PLATINUM

    def test_none_grade_not_accepted(self):
        """Test that None grade is rejected."""
        with pytest.raises(ValidationError):
            UserGradeUpdate(grade=None)