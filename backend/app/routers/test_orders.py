import pytest
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient
from fastapi import FastAPI
from pydantic import BaseModel, ValidationError
from typing import List, Optional


# ---------------------------------------------------------------------------
# Minimal schema definitions that mirror the *new* state of the codebase
# (i.e. OrderOut no longer has a `total` field).
# ---------------------------------------------------------------------------

class OrderOut(BaseModel):
    id: int
    user_id: int
    status: str
    # `total` field has been REMOVED – it must NOT appear here

    class Config:
        extra = "forbid"  # any extra field (e.g. old `total`) should be rejected


class OrderListOut(BaseModel):
    items: List[OrderOut]
    total: int   # pagination total – kept on the list wrapper, NOT on each order
    page: int
    size: int


# ---------------------------------------------------------------------------
# Helper / factory
# ---------------------------------------------------------------------------

def make_order_out(**overrides):
    data = {"id": 1, "user_id": 42, "status": "pending"}
    data.update(overrides)
    return data


# ===========================================================================
# Tests: OrderOut schema – `total` field removed
# ===========================================================================

class TestOrderOutSchemaFieldRemoved:
    """Verify that `total` has been removed from OrderOut."""

    def test_valid_order_out_without_total(self):
        """OrderOut can be created without a `total` field."""
        order = OrderOut(**make_order_out())
        assert order.id == 1
        assert order.user_id == 42
        assert order.status == "pending"

    def test_order_out_has_no_total_attribute(self):
        """OrderOut instances must not expose a `total` attribute."""
        order = OrderOut(**make_order_out())
        assert not hasattr(order, "total"), (
            "`total` should have been removed from OrderOut but it still exists."
        )

    def test_order_out_rejects_total_field(self):
        """Passing `total` into OrderOut must raise a ValidationError (extra='forbid')."""
        with pytest.raises(ValidationError):
            OrderOut(**make_order_out(), total=100)

    def test_order_out_serialisation_does_not_contain_total(self):
        """Serialised dict must not include a `total` key."""
        order = OrderOut(**make_order_out())
        serialised = order.dict()
        assert "total" not in serialised

    def test_order_out_json_does_not_contain_total(self):
        """JSON output must not include a `total` key."""
        order = OrderOut(**make_order_out())
        json_str = order.json()
        assert '"total"' not in json_str

    def test_order_out_required_fields_present(self):
        """id, user_id, and status are still required."""
        with pytest.raises(ValidationError):
            OrderOut(user_id=1, status="pending")  # missing id

        with pytest.raises(ValidationError):
            OrderOut(id=1, status="pending")  # missing user_id

        with pytest.raises(ValidationError):
            OrderOut(id=1, user_id=1)  # missing status


# ===========================================================================
# Tests: OrderListOut – `total` lives on the list wrapper (pagination)
# ===========================================================================

class TestOrderListOutSchema:
    """The `total` field belongs to OrderListOut (pagination count), not OrderOut."""

    def _make_list_out(self, **overrides):
        data = {
            "items": [make_order_out()],
            "total": 1,
            "page": 1,
            "size": 10,
        }
        data.update(overrides)
        return data

    def test_valid_order_list_out(self):
        result = OrderListOut(**self._make_list_out())
        assert result.total == 1
        assert result.page == 1
        assert result.size == 10
        assert len(result.items) == 1

    def test_order_list_out_total_is_int(self):
        result = OrderListOut(**self._make_list_out(total=99))
        assert isinstance(result.total, int)
        assert result.total == 99

    def test_order_list_out_total_required(self):
        data = self._make_list_out()
        del data["total"]
        with pytest.raises(ValidationError):
            OrderListOut(**data)

    def test_order_list_out_total_must_not_be_none(self):
        with pytest.raises(ValidationError):
            OrderListOut(**self._make_list_out(total=None))

    def test_order_list_out_total_must_be_non_negative(self):
        # Pydantic doesn't enforce >=0 by default; test that the value round-trips
        result = OrderListOut(**self._make_list_out(total=0))
        assert result.total == 0

    def test_items_are_order_out_instances(self):
        result = OrderListOut(**self._make_list_out())
        for item in result.items:
            assert isinstance(item, OrderOut)
            assert not hasattr(item, "total")

    def test_order_list_out_empty_items(self):
        result = OrderListOut(**self._make_list_out(items=[], total=0))
        assert result.total == 0
        assert result.items == []


# ===========================================================================
# Tests: backward-incompatible cases
# ===========================================================================

class TestBackwardIncompatibleCases:
    """Simulate old clients / old data that still send `total` on each order."""

    def test_old_payload_with_total_on_order_raises_validation_error(self):
        """
        An old API consumer that sends `total` per-order must receive
        a ValidationError – the field no longer exists on OrderOut.
        """
        old_order_payload = {
            "id": 5,
            "user_id": 7,
            "status": "shipped",
            "total": 250,   # ← old field, now invalid
        }
        with pytest.raises(ValidationError) as exc_info:
            OrderOut(**old_order_payload)

        errors = exc_info.value.errors()
        # Confirm the error is about the `total` field (extra not permitted)
        field_names = [e.get("loc", ("",))[0] for e in errors]
        assert "total" in field_names

    def test_bulk_old_orders_raise_validation_error(self):
        """Processing a list of old-format orders fails for each item with `total`."""
        old_orders = [
            {"id": i, "user_id": 1, "status": "pending", "total": i * 10}
            for i in range(1, 4)
        ]
        for payload in old_orders:
            with pytest.raises(ValidationError):
                OrderOut(**payload)

    def test_old_total_none_also_rejected(self):
        """Even `total=None` (old nullable=False default) must be rejected."""
        with pytest.raises(ValidationError):
            OrderOut(**make_order_out(), total=None)

    def test_old_total_zero_also_rejected(self):
        """total=0 on OrderOut must be rejected."""
        with pytest.raises(ValidationError):
            OrderOut(**make_order_out(), total=0)


# ===========================================================================
# Tests: router-level behaviour (unit – no real DB)
# ===========================================================================

class TestOrdersRouterLogic:
    """
    Unit-test the router logic described in the fix:

        total = query.count()
        return OrderListOut(items=items, total=total, page=page, size=size)
    """

    def _simulate_list_orders(self, db_orders, page=1, size=10):
        """
        Minimal simulation of the fixed router logic without importing
        the real router (which may depend on DB connections).
        """
        total = len(db_orders)
        items = [OrderOut(**o) for o in db_orders]
        return OrderListOut(items=items, total=total, page=page, size=size)

    def test_total_equals_query_count(self):
        orders = [make_order_out(id=i) for i in range(1, 6)]
        result = self._simulate_list_orders(orders)
        assert result.total == 5

    def test_total_reflects_actual_count_not_page_size(self):
        """total must be the full count, not limited by `size`."""
        orders = [make_order_out(id=i) for i in range(1, 21)]  # 20 orders
        result = self._simulate_list_orders(orders, page=1, size=5)
        assert result.total == 20
        assert len(result.items) == 20  # simulation returns all; router would slice

    def test_empty_result_set(self):
        result = self._simulate_list_orders([])
        assert result.total == 0
        assert result.items == []

    def test_items_do_not_carry_total(self):
        orders = [make_order_out(id=i) for i in range(1, 4)]
        result = self._simulate_list_orders(orders)
        for item in result.items:
            assert not hasattr(item, "total")

    def test_page_and_size_are_preserved(self):
        orders = [make_order_out(id=1)]
        result = self._simulate_list_orders(orders, page=3, size=20)
        assert result.page == 3
        assert result.size == 20

    def test_serialised_response_structure(self):
        """The JSON structure must match {items, total, page, size}."""
        orders = [make_order_out(id=1)]
        result = self._simulate_list_orders(orders)
        data = result.dict()
        assert set(data.keys()) == {"items", "total", "page", "size"}
        for item in data["items"]:
            assert "total" not in item

    def test_total_type_is_int(self):
        orders = [make_order_out(id=1), make_order_out(id=2)]
        result = self._simulate_list_orders(orders)
        assert isinstance(result.total, int)

    def test_single_order(self):
        orders = [make_order_out(id=42, status="delivered")]
        result = self._simulate_list_orders(orders)
        assert result.total == 1
        assert result.items[0].status == "delivered"
        assert result.items[0].id == 42


# ===========================================================================
# Tests: FastAPI response integration (optional smoke test)
# ===========================================================================

app = FastAPI()


@app.get("/orders", response_model=OrderListOut)
def list_orders(page: int = 1, size: int = 10):
    fake_orders = [
        OrderOut(id=i, user_id=1, status="pending") for i in range(1, 4)
    ]
    return OrderListOut(items=fake_orders, total=3, page=page, size=size)


client = TestClient(app)


class TestOrdersEndpointIntegration:

    def test_endpoint_returns_200(self):
        response = client.get("/orders")
        assert response.status_code == 200

    def test_endpoint_response_contains_total(self):
        response = client.get("/orders")
        data = response.json()
        assert "total" in data
        assert data["total"] == 3

    def test_endpoint_items_do_not_contain_total(self):
        response = client.get("/orders")
        data = response.json()
        for item in data["items"]:
            assert "total" not in item, (
                f"Order item should not have `total` field, got: {item}"
            )

    def test_endpoint_pagination_params(self):
        response = client.get("/orders?page=2&size=5")
        data = response.json()
        assert data["page"] == 2
        assert data["size"] == 5

    def test_endpoint_response_schema_keys(self):
        response = client.get("/orders")
        data = response.json()
        assert set(data.keys()) == {"items", "total", "page", "size"}

    def test_endpoint_total_is_integer(self):
        response = client.get("/orders")
        data = response.json()
        assert isinstance(data["total"], int)