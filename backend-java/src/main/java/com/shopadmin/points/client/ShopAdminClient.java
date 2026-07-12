package com.shopadmin.points.client;

import java.util.List;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.shopadmin.points.dto.OrderSummaryDto;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestTemplate;

/**
 * ShopAdmin 백엔드(REST) 클라이언트 — 주문 목록·회원 등급 조회.
 * jackson-databind 로 응답을 역직렬화하므로 의존성 버전업의 직접 영향 지점이다.
 * (변경 영향도 데모: scenario/dependency-upgrade)
 */
@Component
public class ShopAdminClient {

    private final RestTemplate restTemplate = new RestTemplate();
    private final ObjectMapper objectMapper = new ObjectMapper();

    @Value("${shopadmin.api-base-url:http://localhost:8000}")
    private String apiBaseUrl;

    /** 회원의 주문 목록 조회 (GET /api/orders?user_id=). */
    public List<OrderSummaryDto> fetchOrders(long userId) {
        String body = restTemplate.getForObject(
                apiBaseUrl + "/api/orders?user_id=" + userId, String.class);
        try {
            JsonNode root = objectMapper.readTree(body);
            return objectMapper.readerForListOf(OrderSummaryDto.class)
                    .readValue(root.path("items"));
        } catch (Exception e) {
            throw new IllegalStateException("주문 응답 파싱 실패", e);
        }
    }

    /** 회원 등급 조회 (GET /api/users/{id} 응답의 grade 필드). */
    public String fetchUserGrade(long userId) {
        String body = restTemplate.getForObject(
                apiBaseUrl + "/api/users/" + userId, String.class);
        try {
            JsonNode root = objectMapper.readTree(body);
            return root.path("grade").asText();
        } catch (Exception e) {
            throw new IllegalStateException("회원 응답 파싱 실패", e);
        }
    }
}
