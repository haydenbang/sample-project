# 포인트 적립 서비스 컨테이너 빌드.
# 포트/헬스체크 표준이 바뀌면 EXPOSE·HEALTHCHECK 와 application.yml 이 함께 갱신 대상이다.
# (변경 영향도 데모: scenario/devops-port-standardize)
FROM maven:3.9-eclipse-temurin-17 AS build
WORKDIR /build
COPY pom.xml .
RUN mvn -q dependency:go-offline
COPY src ./src
RUN mvn -q package -DskipTests

FROM eclipse-temurin:17-jre
WORKDIR /app
COPY --from=build /build/target/point-service-*.jar app.jar

ENV ENVIRONMENT=production

EXPOSE 8081
HEALTHCHECK --interval=30s --timeout=3s \
  CMD curl -fsS http://localhost:8081/api/health || exit 1

ENTRYPOINT ["java", "-jar", "app.jar"]
