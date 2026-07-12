# 보안 권고 ADV-2026-002 — jackson-databind 역직렬화 취약점 대응

- **작성일**: 2026-07-12
- **심각도**: Medium
- **대상 의존성**: `backend-java/pom.xml` 의 `com.fasterxml.jackson.core:jackson-databind`
- **취약점**:
  - [CVE-2023-35116](https://nvd.nist.gov/vuln/detail/CVE-2023-35116) — 조작된 중첩 객체
    역직렬화 시 스택 소모(DoS) 가능성 (영향 버전: `jackson-databind <= 2.15.2`)
  - 공격 시나리오: point-service 가 소비하는 외부 응답에 깊게 중첩된 JSON 이 섞이면
    역직렬화 스레드가 StackOverflow 로 중단될 수 있다.
- **조치**: `jackson-databind 2.15.2` → `2.17.1` 상향 (`pom.xml` `jackson-databind.version`).

## 업그레이드 시 확인 사항 (2.15 → 2.17)

| 구분 | 내용 |
|------|------|
| 기본 동작 | `JsonNode` 숫자 비교·정렬 세부 동작 변경 (2.16 릴리스 노트) |
| Deprecated | `ObjectMapper` 일부 setter 계열이 builder 방식으로 대체 진행 중 |
| 처리 한도 | 2.16+ 는 `StreamReadConstraints` 기본 한도(문서 깊이·문자열 길이)가 강화 — 대용량 응답 파싱 코드는 한도 초과 예외 여부 확인 필요 |

## 영향 범위 (이 브랜치에서 의도적으로 미수정)

| 파일 | 영향 |
|------|------|
| `backend-java/src/main/java/com/shopadmin/points/client/ShopAdminClient.java` | `ObjectMapper.readTree`/`readerForListOf` 로 외부 응답 역직렬화 — 강화된 기본 한도 검토 및 예외 처리 확인 필요 |

## 기대 수정안

```java
ObjectMapper objectMapper = JsonMapper.builder()
        .constraints(StreamReadConstraints.builder().maxNestingDepth(200).build())
        .build();
```

(응답 규모에 맞는 명시적 한도 설정 + 파싱 실패 시 폴백 로깅)
