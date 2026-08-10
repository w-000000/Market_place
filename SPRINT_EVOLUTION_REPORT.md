# Welfit B2B 기업 복지 플랫폼: Sprint 1 → Sprint 2 변화 분석 및 향후 로드맵 보고서

---

## 📌 1. 프로젝트 개요 및 도메인 전환 배경

본 프로젝트는 기존 교육 플랫폼(온라인 강의/수강신청) MSA 템플릿을 **B2B 기업 복지 제도 마켓플레이스(`Welfit`)**로 전환하여, 기업 HR 담당자가 복지 프로그램을 탐색·도입·결제하고 AI 맞춤 추천을 받을 수 있는 분산 마이크로서비스 플랫폼을 구축하는 프로젝트입니다.

### 🎯 핵심 해결 과제 (Pain Points & Solutions)
1. **복지 서비스 탐색과 비교의 비효율**: 여러 공급업체를 개별 탐색하고 계약하던 방식을 **8개 카테고리 통합 마켓플레이스**로 일원화
2. **기업 맞춤형 복지 선택의 어려움**: 기업 규모·업종·평균연령·기존 복지 이력을 분석하는 **Google Gemini 기반 AI 추천 & 대화형 챗봇** 제공
3. **분산된 계약 및 상태 관리**: 결제 완료 시 Kafka 이벤트를 통해 복지 상태가 즉시 **`PENDING` → `ACTIVE`로 자동 활성화되는 비동기 라이프사이클** 구축

---

## 🔄 2. 도메인 개념 매핑표 (기존 교육 MSA → Welfit 복지 플랫폼)

| 기존 온라인 강의 MSA | Welfit 기업 복지 플랫폼 | 설명 및 비즈니스 역할 |
| :--- | :--- | :--- |
| **`STUDENT` (수강생)** | **기업 HR 담당자** | 복지 탐색, 기업 프로필 등록, 도입 신청 및 결제 주체 |
| **`INSTRUCTOR` (강사)** | **복지 서비스 공급업체** | 복지 프로그램 등록 및 공급 관리 주체 |
| **`Course` (강의)** | **복지 프로그램 (Welfare Program)** | 프로그램명, 상세설명, 카테고리, 계약금액, 도입 기업 수 |
| **`Course Category` (8종)** | **복지 카테고리 (8종)** | `HEALTH`, `FITNESS`, `MENTAL`, `EDUCATION`, `FAMILY`, `CULTURE`, `TRAVEL`, `FOOD` |
| **강의 등록 / 검색** | **복지 프로그램 등록 / 탐색** | 공급사 등록 API 및 카테고리별 필터링 조회 |
| **`Enrollment` (수강신청)** | **복지 도입 신청 (Welfare Enrollment)** | 기업의 복지 도입 신청 건 및 생명주기 관리 |
| **`PENDING`** | **도입 대기 (결제 전)** | 복지 도입 신청 직후 결제 승인 대기 상태 |
| **`ACTIVE`** | **복지 활성화 / 이용 중** | 결제 완료 이벤트 수신 후 임직원 이용 활성화 상태 |
| **`Payment` (결제)** | **기업 계약 및 결제** | 복지 도입 건 계약 체결 및 결제 트랜잭션 |
| **`Recommend` (강의 추천)** | **기업 맞춤 AI 복지 추천** | 기업 프로필 & 도입 이력 기반 Gemini AI 추천 및 챗봇 |

---

## 📊 3. Sprint 1 대비 Sprint 2의 상세 변화 내역 (마이크로서비스별 전수 분석)

### [1] Course Service (`:8082`) — 복지 프로그램 관리
* **Sprint 1 (초기 상태)**:
  - 단순 개발 강의 카테고리(BACKEND, FRONTEND 등) 기반 강의 CRUD
* **Sprint 2 (변화 내용)**:
  - `Course.java` Entity의 `Category` Enum에 **8대 기업 복지 카테고리** 반영:
    `HEALTH`(건강검진), `FITNESS`(운동), `MENTAL`(심리상담), `EDUCATION`(직무교육), `FAMILY`(자녀돌봄), `CULTURE`(문화여가), `TRAVEL`(휴양), `FOOD`(식대/간식)
  - 복지 프로그램 등록(`POST /api/courses`), 상세 조회(`GET /api/courses/{id}`), 카테고리별 필터링(`GET /api/courses/category/{cat}`)
  - 복지 활성화 시 호출되는 **도입 기업 수 증가 API** (`POST /api/courses/internal/{id}/enrollment-count`) 연동

---

### [2] Enrollment Service (`:8083`) — 복지 도입 신청 & 비동기 상태 활성화
* **Sprint 1 (초기 상태)**:
  - 단순 수강신청 생성 및 동기식 단순 상태 보관
* **Sprint 2 (변화 내용 - EDA 핵심)**:
  - **신청 및 중복 방지**: `POST /api/enrollments` 호출 시 프로그램 존재 검증 및 DB 유니크 제약(`uq_user_course`)으로 중복 신청 원천 차단
  - **초기 상태 `PENDING` 설정**: 도입 신청 시 즉시 `PENDING` 상태로 저장하고 내부 결제 서비스 호출
  - **Kafka Consumer (`EnrollmentKafkaConsumer.java`) 연동**:
    - `payment-service`가 발행한 `payment.completed` 메시지를 실시간 수신
    - 해당 기업의 도입 신청 건을 `PENDING → ACTIVE`로 자동 상태 전이
    - `course-service`에 도입 기업 수(`enrollmentCount`) 1 증가 요청
    - 추천 서비스 갱신을 위한 `enrollment.completed` 이벤트 재발행
  - **내 도입 현황 API (`GET /api/enrollments/my`, `/api/enrollments/user/{id}`)**:
    - `course-service`의 프로그램 정보(한글 카테고리명, 공급사명, 가격, 도입 수)를 조립하여 반환

---

### [3] Payment Service (`:8084`) — 기업 계약 결제 & Kafka 이벤트 발행
* **Sprint 1 (초기 상태)**:
  - 결제 스키마만 존재하고 독립 실행 검증 미흡
* **Sprint 2 (변화 내용 - Event Producer)**:
  - `PaymentService.java`: `POST /api/payments/internal/request`를 통해 도입 신청 건의 결제 트랜잭션 수행 (`COMPLETED`)
  - `PaymentKafkaProducer.java`: 결제 성공 즉시 Kafka 브로커의 `payment.completed` 토픽으로 비동기 메시지 발행 (결제Id, 기업Id, 복지Id, 상태)

---

### [4] User Service (`:8081`) — 기업 프로필(CompanyProfile) 관리 추가
* **Sprint 1 (초기 상태)**:
  - 단순 회원가입/로그인 및 JWT 토큰 검증 기능만 제공
* **Sprint 2 (변화 내용 - AI 추천 컨텍스트 기반 마련)**:
  - `CompanyProfile.java` 엔티티 및 `company_profiles` 테이블 연동:
    - **업종(`industry`)**, **임직원 수(`employee_count`)**, **평균 연령(`average_age`)**, **소재지(`location`)**, **1인당 복지 예산(`budget_per_employee`)**, **관심 복지 분야(`interest_category`)** 저장
  - `UserController.java`에 기업 프로필 저장/조회 API (`POST/GET /api/users/profile`, `PUT/GET /api/users/me/company-profile`) 구현

---

### [5] Recommend Service (`:8085`) — FastAPI + Google Gemini LLM & 대화형 챗봇
* **Sprint 1 (초기 상태)**:
  - 단순 카테고리 최빈값 기반 룰 추천 (FastAPI 기본 골격)
* **Sprint 2 (변화 내용 - AI 지능화 및 듀얼 파이프라인)**:
  - **Google Gemini LLM 연동 (`gemini_client.py`)**:
    - Google GenAI SDK를 통해 DB의 복지 후보군과 기업 프로필을 컨텍스트로 주입하여 점수(0~100) 및 자연어 추천 사유 도출
  - **실시간 대화형 AI 복지 상담 챗봇 (`POST /api/recommend/chat/{userId}`)**:
    - HR 담당자의 고민("야근이 많아 힐링이 필요해요", "예산 30만원 내외 추천")을 분석하여 실시간 대화 및 맞춤 복지 카드 응답
  - **안정적 Fallback 엔진 (`recommendation_engine.py`)**:
    - Gemini API 키가 없거나 네트워크 장애 시에도 시스템이 500 에러로 다운되지 않고, 기업 규모/예산/선호도 기반의 고품질 룰 추천 및 안내 메시지 즉시 반환 (고가용성 확보)
  - **기 도입 복지 제외 필터링**: `enrollment-service`에서 `ACTIVE` 상태인 복지 목록을 조회하여 추천 대상에서 자동 제외

---

### [6] Database & Seed Data (`init-db/`)
* **Sprint 1 (초기 상태)**:
  - `01_init.sql`: 테이블 DDL만 존재, 실제 데이터가 없어 컨테이너 기동 시 빈 화면 표시
* **Sprint 2 (변화 내용)**:
  - `01_init.sql`: `company_profiles` 테이블 DDL 추가 및 Welfit 도메인 주석 동기화
  - `02_data.sql` 신규 작성 및 적용:
    - **테스트 계정 7종**: 공급사 4개사(`INSTRUCTOR`), 기업 HR 담당자 3개사(`STUDENT`)
    - **8개 카테고리별 실감나는 복지 프로그램 실데이터 16종** 등록
    - **기업 프로필 샘플 데이터 3종** (카카오 HR, 토스 People, 삼성전자 인사팀) 자동 적재

---

### [7] Vue Frontend (`vue-frontend/`)
* **Sprint 1 (초기 상태)**:
  - 강의 수강신청 위주의 기본 템플릿
* **Sprint 2 (변화 내용)**:
  - Welfit B2B 복지 플랫폼 맞춤형 UI 리디자인 (헤더 GNB, 랜딩 페이지 소개, 카테고리 필터링 복지 카드, 상세 페이지)
  - 마이페이지(`MyPageView.vue`): **기업 프로필 입력 폼**, **내 복지 도입 현황(`PENDING`/`ACTIVE`) 실시간 상태 표시**, **AI 맞춤 추천 탭**, **실시간 AI 상담 챗봇** 연동

---

## 🏛️ 4. 아키텍처 비교 분석 (Sprint 1 vs Sprint 2)

```text
[Sprint 1: 동기(REST) 결합 구조]
Client ──(REST)──> Gateway ──(REST)──> Enrollment ──(REST)──> Course
- 특징: 서비스 간 직접 동기 호출, 한 서비스 지연/장애 시 전체 트랜잭션 블로킹 위험

[Sprint 2: 이벤트 주도 아키텍처(EDA) + AI 지능화 구조]
Client ──(REST)──> Gateway ──(REST)──> Enrollment ──(REST)──> Payment
                                                                  │
                                                        (payment.completed)
                                                                  ▼
Recommend <──(enrollment.completed)── Enrollment <──(Kafka Event)─┘
(Gemini AI)                           (ACTIVE 자동 전환)
- 특징: Kafka 비동기 메시징으로 서비스 간 결합도 분리, 장애 격리 및 멱등성 보장, Polyglot AI 연동
```

---

## 🧪 5. Sprint 2 E2E 통합 검증 결과 요약

1. **Eureka 서비스 등록**: `AUTH-SERVER`, `API-GATEWAY`, `USER-SERVICE`, `COURSE-SERVICE`, `ENROLLMENT-SERVICE`, `PAYMENT-SERVICE`, `RECOMMEND-SERVICE` **7개 서비스 모두 `UP` 확인**
2. **도입 신청 & 결제 흐름**: `POST /api/enrollments` (User: 5, Course: 1) ➜ 상태: `PENDING` 생성
3. **Kafka 비동기 처리**: `Payment Service` 결제 성공 ➜ `payment.completed` 발행 ➜ `Enrollment Service` 수신 ➜ **`ACTIVE` 상태 자동 전환 & `enrollmentCount` 42 → 43 증가** 확인
4. **AI 맞춤 추천**: `GET /api/recommend/5` 호출 시 이미 도입한 1번 복지(건강검진)가 **추천 목록에서 제외**되고 관심 카테고리(`MENTAL`) 심리상담 프로그램이 Top 3로 추천됨 확인

---

## 🚀 6. 향후 발전 방향 및 로드맵 (Sprint 3 & Sprint 4)

```text
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ [현재 완료: Sprint 1 & 2]                                                              │
│  - 8대 복지 카테고리 & 16종 실데이터 구축                                               │
│  - 결제 & Kafka 비동기 이벤트 기반 복지 자동 활성화 (PENDING -> ACTIVE)                  │
│  - 기업 프로필 기반 Gemini AI 추천 & Fallback 챗봇 기본 엔진 구축                        │
└────────────────────────────────────────────────────────────────────────────────────────┘
                                           │
                                           ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ [Sprint 3: AI/LLM 지능화 고도화 & 정밀 컨설팅]                                          │
│  1. AI 챗봇 대화 컨텍스트 누적 및 정밀 니즈 분석 (다중 턴 대화)                        │
│  2. 기업 1인당 복지 예산 대비 최적 복지 조합(Basket) 추천 알고리즘                      │
│  3. LLM 기반 복지 도입 기대효과(ROI, 직원 만족도, 이탈률 감소) 보고서 생성              │
└────────────────────────────────────────────────────────────────────────────────────────┘
                                           │
                                           ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ [Sprint 4: 분산 트랜잭션 예외 처리 & 관리자 대시보드 & 최종 발표 산출물]                │
│  1. 결제 취소/환불 시 보상 트랜잭션 (Saga 패턴: ACTIVE -> CANCELLED 상태 전이)          │
│  2. 공급사용/HR담당자용 복지 도입 통계 및 이용률 모니터링 API                           │
│  3. 전체 Docker 환경 안정화 & 로그 관측성 점검                                          │
│  4. 6단계 발표 보고서(PPT/Word) 작성:                                                  │
│     (Pain Point ➜ AI 솔루션 ➜ 스프린트 구분 ➜ 아키텍처 ➜ API 명세 ➜ 동작 화면 캡처)     │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 📝 7. 결론

Sprint 2를 통해 **Welfit 플랫폼은 단순 CRUD 수준을 넘어 Kafka 비동기 이벤트 기반의 분산 아키텍처(EDA)와 Google Gemini LLM 기반의 AI 추천 파이프라인을 완전히 갖춘 실무형 MSA 플랫폼으로 진화**했습니다.

위 로드맵에 따라 Sprint 3(AI 정밀화) 및 Sprint 4(운영 안정성 & 최종 발표자료)를 순차적으로 완성해 나가면 최고의 완성도로 프로젝트를 마칠 수 있습니다.
