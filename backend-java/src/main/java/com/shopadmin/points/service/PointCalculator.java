package com.shopadmin.points.service;

import java.util.List;

import com.shopadmin.points.domain.UserGrade;
import com.shopadmin.points.dto.OrderSummaryDto;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

/**
 * 포인트 계산 규칙 — 완료(PAID) 주문의 결제 금액 × 등급별 적립률.
 * ShopAdmin 의 등급(UserGrade)·주문 응답 계약이 바뀌면 이 규칙도 함께 갱신해야 한다.
 * (변경 영향도 데모: scenario/membership-api-revamp)
 */
@Service
public class PointCalculator {

    // 적립 대상 주문 상태 — ShopAdmin OrderStatus 와 동기화
    private static final String EARNABLE_STATUS = "PAID";

    // 기본값은 필드에도 부여 — 컨테이너 밖(단위 테스트)에서도 규칙이 성립하도록
    @Value("${points.max-earn-per-order:100000}")
    private long maxEarnPerOrder = 100_000L;

    /** 주문 1건의 적립 포인트. 적립 불가 상태면 0. */
    public long earnedPoints(OrderSummaryDto order, UserGrade grade) {
        if (!EARNABLE_STATUS.equals(order.getStatus())) {
            return 0L;
        }
        long earned = Math.round(order.getTotal() * grade.earnRate());
        return Math.min(earned, maxEarnPerOrder);
    }

    /** 주문 목록 합산 적립 포인트. */
    public long totalEarnedPoints(List<OrderSummaryDto> orders, UserGrade grade) {
        return orders.stream()
                .mapToLong(order -> earnedPoints(order, grade))
                .sum();
    }
}
