package com.shopadmin.points.service;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.shopadmin.points.domain.UserGrade;
import com.shopadmin.points.dto.OrderSummaryDto;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;

/**
 * 포인트 계산 규칙 검증 — 등급별 적립률·상태 필터.
 * 주문 응답 계약(JSON 필드명)이 바뀌면 여기 픽스처도 함께 갱신 대상이다.
 */
class PointCalculatorTest {

    private final ObjectMapper objectMapper = new ObjectMapper();

    private OrderSummaryDto order(String status, long total) throws Exception {
        String json = String.format(
                "{\"id\":1,\"user_id\":10,\"status\":\"%s\",\"discount_amount\":0,\"total\":%d}",
                status, total);
        return objectMapper.readValue(json, OrderSummaryDto.class);
    }

    @Test
    void paidOrderEarnsByGradeRate() throws Exception {
        PointCalculator calculator = new PointCalculator();
        assertEquals(500L, calculator.earnedPoints(order("PAID", 10000), UserGrade.VIP));
        assertEquals(100L, calculator.earnedPoints(order("PAID", 10000), UserGrade.BRONZE));
    }

    @Test
    void nonPaidOrderEarnsNothing() throws Exception {
        PointCalculator calculator = new PointCalculator();
        assertEquals(0L, calculator.earnedPoints(order("PENDING", 10000), UserGrade.GOLD));
    }
}
