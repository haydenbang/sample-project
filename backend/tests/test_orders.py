"""Orders router."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Order, OrderItem, Product, Coupon, User
from app.schemas import OrderCreate, OrderOut, OrderStatusUpdate
from app.dependencies import get_current_user

router = APIRouter(prefix="/api/orders", tags=["orders"])

VALID_TRANSITIONS = {
    "PENDING": ["PAID", "CANCELLED"],
    "PAID": ["SHIPPED", "CANCELLED"],
    "SHIPPED": ["DELIVERED"],
    "DELIVERED": [],
    "CANCELLED": [],
}


@router.post("", response_model=OrderOut, status_code=201)
def create_order(payload: OrderCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    user = db.query(User).filter(User.id == payload.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    subtotal = 0
    items = []
    for item in payload.items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")
        subtotal += product.price * item.quantity
        items.append(OrderItem(product_id=item.product_id, quantity=item.quantity, unit_price=product.price))

    # Grade discount
    grade_discount_pct = {"BRONZE": 0, "SILVER": 3, "GOLD": 5, "PLATINUM": 10}.get(user.grade, 0)
    grade_discount = int(subtotal * grade_discount_pct / 100)
    discount_amount = grade_discount

    # Coupon discount
    coupon_discount = 0
    if payload.coupon_code:
        coupon = db.query(Coupon).filter(Coupon.code == payload.coupon_code).first()
        if not coupon:
            raise HTTPException(status_code=404, detail="Coupon not found")
        coupon_discount = coupon.discount_amount
        discount_amount += coupon_discount

    final_amount = subtotal - discount_amount

    order = Order(
        user_id=payload.user_id,
        subtotal=subtotal,
        discount_amount=discount_amount,
        final_amount=final_amount,
        status="PENDING",
    )
    db.add(order)
    db.flush()

    for item in items:
        item.order_id = order.id
        db.add(item)

    db.commit()
    db.refresh(order)
    return order


@router.patch("/{order_id}/status", response_model=OrderOut)
def update_order_status(order_id: int, payload: OrderStatusUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    allowed = VALID_TRANSITIONS.get(order.status, [])
    if payload.status not in allowed:
        raise HTTPException(status_code=409, detail=f"Cannot transition from {order.status} to {payload.status}")

    order.status = payload.status
    db.commit()
    db.refresh(order)
    return order