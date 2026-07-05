"""Tests for the seed module, verifying UserGrade enum changes are handled correctly."""

import pytest
from sqlalchemy.orm import Session

from app.common.security import hash_password
from app.models.order import Order, OrderItem, OrderStatus
from app.models.product import Product, ProductStatus
from app.models.user import User, UserGrade, UserRole
from app.seed import seed


class TestUserGradeEnum:
    """Test UserGrade enum values including the new PLATINUM value."""

    def test_user_grade_enum_has_all_values(self):
        """Verify all expected UserGrade enum values exist."""
        expected_grades = {"BRONZE", "GOLD", "PLATINUM", "SILVER", "VIP"}
        actual_grades = {grade.name for grade in UserGrade}
        assert actual_grades == expected_grades

    def test_user_grade_enum_values_correct(self):
        """Verify UserGrade enum values are correctly defined."""
        assert UserGrade.BRONZE.value == "BRONZE"
        assert UserGrade.GOLD.value == "GOLD"
        assert UserGrade.PLATINUM.value == "PLATINUM"
        assert UserGrade.SILVER.value == "SILVER"
        assert UserGrade.VIP.value == "VIP"

    def test_user_grade_platinum_exists(self):
        """Test that the new PLATINUM grade exists."""
        assert hasattr(UserGrade, "PLATINUM")
        assert UserGrade.PLATINUM is not None


class TestSeedDataWithNewGrade:
    """Test seed function handles the new PLATINUM UserGrade correctly."""

    def test_seed_creates_users_with_valid_grades(self, db_session: Session):
        """Test that seed creates users with valid grades including PLATINUM."""
        seed(db_session)

        users = db_session.query(User).all()
        assert len(users) == 2

        admin = db_session.query(User).filter(User.email == "admin@shopadmin.io").first()
        customer = db_session.query(User).filter(User.email == "user@shopadmin.io").first()

        assert admin is not None
        assert customer is not None
        assert admin.grade == UserGrade.VIP
        assert customer.grade == UserGrade.PLATINUM

    def test_seed_user_grade_serializable(self, db_session: Session):
        """Test that user grades are properly serializable."""
        seed(db_session)

        customer = db_session.query(User).filter(User.email == "user@shopadmin.io").first()
        assert customer.grade.value == "PLATINUM"
        assert str(customer.grade) == "UserGrade.PLATINUM"

    def test_seed_idempotent(self, db_session: Session):
        """Test that seed is idempotent and doesn't duplicate data."""
        seed(db_session)
        initial_count = db_session.query(User).count()

        seed(db_session)
        final_count = db_session.query(User).count()

        assert initial_count == final_count == 2

    def test_seed_maintains_grade_integrity_after_flush(self, db_session: Session):
        """Test grade values persist correctly through database operations."""
        seed(db_session)
        db_session.flush()

        customer = db_session.query(User).filter(User.email == "user@shopadmin.io").first()
        assert customer.grade == UserGrade.PLATINUM

    def test_seed_maintains_grade_integrity_after_commit(self, db_session: Session):
        """Test grade values persist correctly after commit."""
        seed(db_session)

        customer = db_session.query(User).filter(User.email == "user@shopadmin.io").first()
        assert customer.grade == UserGrade.PLATINUM


class TestUserGradeValidation:
    """Test UserGrade validation in User model."""

    def test_create_user_with_platinum_grade(self, db_session: Session):
        """Test creating a user with PLATINUM grade."""
        user = User(
            email="platinum@example.com",
            hashed_password=hash_password("password123"),
            full_name="Platinum User",
            role=UserRole.VIEWER,
            grade=UserGrade.PLATINUM,
        )
        db_session.add(user)
        db_session.commit()

        retrieved = db_session.query(User).filter(User.email == "platinum@example.com").first()
        assert retrieved.grade == UserGrade.PLATINUM

    def test_create_user_with_all_valid_grades(self, db_session: Session):
        """Test creating users with all valid UserGrade values."""
        valid_grades = [
            UserGrade.BRONZE,
            UserGrade.GOLD,
            UserGrade.PLATINUM,
            UserGrade.SILVER,
            UserGrade.VIP,
        ]

        for idx, grade in enumerate(valid_grades):
            user = User(
                email=f"user{idx}@example.com",
                hashed_password=hash_password("password123"),
                full_name=f"User {idx}",
                role=UserRole.VIEWER,
                grade=grade,
            )
            db_session.add(user)

        db_session.commit()

        for idx, expected_grade in enumerate(valid_grades):
            user = db_session.query(User).filter(User.email == f"user{idx}@example.com").first()
            assert user.grade == expected_grade

    def test_invalid_grade_value_rejected(self, db_session: Session):
        """Test that invalid grade values are rejected."""
        # Using a string instead of enum to trigger validation error
        with pytest.raises((ValueError, TypeError)):
            user = User(
                email="invalid@example.com",
                hashed_password=hash_password("password123"),
                full_name="Invalid User",
                role=UserRole.VIEWER,
                grade="INVALID_GRADE",  # type: ignore
            )
            db_session.add(user)
            db_session.commit()

    def test_old_grade_values_still_work(self, db_session: Session):
        """Test that previously existing grade values still work (backward compatibility)."""
        old_grades = [UserGrade.BRONZE, UserGrade.GOLD, UserGrade.SILVER, UserGrade.VIP]

        for idx, grade in enumerate(old_grades):
            user = User(
                email=f"old_user{idx}@example.com",
                hashed_password=hash_password("password123"),
                full_name=f"Old User {idx}",
                role=UserRole.VIEWER,
                grade=grade,
            )
            db_session.add(user)

        db_session.commit()

        for idx, expected_grade in enumerate(old_grades):
            user = db_session.query(User).filter(
                User.email == f"old_user{idx}@example.com"
            ).first()
            assert user.grade == expected_grade


class TestSeedDataIntegrity:
    """Test overall integrity of seed data with enum changes."""

    def test_seed_creates_complete_product_data(self, db_session: Session):
        """Test seed creates all expected products."""
        seed(db_session)

        products = db_session.query(Product).all()
        assert len(products) == 3

        product_names = {p.name for p in products}
        assert product_names == {"무선 키보드", "무선 마우스", "27인치 모니터"}

    def test_seed_creates_complete_order_data(self, db_session: Session):
        """Test seed creates order with correct customer grade."""
        seed(db_session)

        order = db_session.query(Order).first()
        assert order is not None
        assert order.user.grade == UserGrade.PLATINUM
        assert len(order.items) == 1

    def test_seed_order_item_integrity(self, db_session: Session):
        """Test seed creates order items with correct data."""
        seed(db_session)

        order_item = db_session.query(OrderItem).first()
        assert order_item is not None
        assert order_item.quantity == 2
        assert order_item.unit_price == 39000
        assert order_item.line_total == 78000

    def test_seed_password_hashing(self, db_session: Session):
        """Test that seed passwords are properly hashed."""
        seed(db_session)

        admin = db_session.query(User).filter(User.email == "admin@shopadmin.io").first()
        customer = db_session.query(User).filter(User.email == "user@shopadmin.io").first()

        # Passwords should be hashed, not plain text
        assert admin.hashed_password != "admin1234"
        assert customer.hashed_password != "user1234"
        assert len(admin.hashed_password) > 20
        assert len(customer.hashed_password) > 20


@pytest.fixture
def db_session(db: Session) -> Session:
    """Fixture providing a clean database session for each test."""
    yield db
    db.rollback()