package com.shopadmin.points.dto;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;

/**
 * ShopAdmin 주문 응답(OrderOut, backend/app/schemas/order.py)의 소비용 미러 DTO.
 * 응답 필드명이 바뀌면(JsonProperty) 이 DTO와 PointCalculator 가 함께 영향받는다.
 * (변경 영향도 데모: scenario/membership-api-revamp)
 */
@JsonIgnoreProperties(ignoreUnknown = true)
public class OrderSummaryDto {

    @JsonProperty("id")
    private long id;

    @JsonProperty("user_id")
    private long userId;

    @JsonProperty("status")
    private String status;

    @JsonProperty("discount_amount")
    private long discountAmount;

    // ShopAdmin 응답 계약의 결제 금액 필드 — 포인트 적립 기준값
    @JsonProperty("total")
    private long total;

    public long getId() {
        return id;
    }

    public long getUserId() {
        return userId;
    }

    public String getStatus() {
        return status;
    }

    public long getDiscountAmount() {
        return discountAmount;
    }

    public long getTotal() {
        return total;
    }
}
