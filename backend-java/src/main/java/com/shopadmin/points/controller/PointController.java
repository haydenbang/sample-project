package com.shopadmin.points.controller;

import java.util.List;

import com.shopadmin.points.client.ShopAdminClient;
import com.shopadmin.points.domain.UserGrade;
import com.shopadmin.points.dto.OrderSummaryDto;
import com.shopadmin.points.service.PointCalculator;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RestController;

/**
 * 포인트 조회 API — 회원의 누적 적립 포인트 요약을 반환한다.
 */
@RestController
public class PointController {

    private final ShopAdminClient shopAdminClient;
    private final PointCalculator pointCalculator;

    public PointController(ShopAdminClient shopAdminClient, PointCalculator pointCalculator) {
        this.shopAdminClient = shopAdminClient;
        this.pointCalculator = pointCalculator;
    }

    /** 헬스체크 — 경로 표준화 시 Dockerfile HEALTHCHECK 와 함께 갱신 대상. */
    @GetMapping("/api/health")
    public java.util.Map<String, String> health() {
        return java.util.Map.of("status", "ok", "service", "point-service");
    }

    /** 회원 포인트 요약 (등급·적립 합계·대상 주문 수). */
    @GetMapping("/api/points/{userId}/summary")
    public PointSummary summary(@PathVariable long userId) {
        UserGrade grade = UserGrade.valueOf(shopAdminClient.fetchUserGrade(userId));
        List<OrderSummaryDto> orders = shopAdminClient.fetchOrders(userId);
        long earned = pointCalculator.totalEarnedPoints(orders, grade);
        return new PointSummary(userId, grade.name(), earned, orders.size());
    }

    /** 포인트 요약 응답 계약. */
    public record PointSummary(long userId, String grade, long earnedPoints, int orderCount) {
    }
}
