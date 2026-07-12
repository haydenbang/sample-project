package com.shopadmin.points;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * 포인트 적립 서비스 — ShopAdmin 주문/회원 데이터를 조회해 등급별 적립 포인트를 계산한다.
 * SI 폴리글랏 구성 데모: Python(FastAPI) 본체 + Java(Spring) 주변 서비스.
 */
@SpringBootApplication
public class PointServiceApplication {

    public static void main(String[] args) {
        SpringApplication.run(PointServiceApplication.class, args);
    }
}
