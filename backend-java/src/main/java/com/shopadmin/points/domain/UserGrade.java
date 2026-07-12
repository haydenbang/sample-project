package com.shopadmin.points.domain;

/**
 * 회원 등급 — ShopAdmin 백엔드의 UserGrade(backend/app/models/user.py)와
 * API 계약으로 동기화되는 미러 enum. 등급이 추가/삭제되면 이 enum과
 * 등급별 적립률(earnRate)도 함께 갱신해야 한다.
 * (변경 영향도 데모: scenario/membership-api-revamp)
 */
public enum UserGrade {
    BRONZE(0.01),
    SILVER(0.02),
    GOLD(0.03),
    VIP(0.05);

    private final double earnRate;

    UserGrade(double earnRate) {
        this.earnRate = earnRate;
    }

    /** 주문 결제 금액 대비 포인트 적립률. */
    public double earnRate() {
        return earnRate;
    }
}
