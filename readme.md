# Welfit

기업 HR 담당자가 복지 프로그램을 탐색·도입·관리하고 맞춤 추천을 받는 B2B MSA 플랫폼입니다.

# The following practice code is intended for educational purposes only. For contact :  audit@korea.ac.kr, Sungryel Lim Ph.D

# This practice code is not a completed commercial version but has been developed for educational purposes; supplementation is required depending on the deployment objective for use as a commercial service.

# 전체 백엔드 기동 순서 (depends_on 기반)
MariaDB / Kafka (인프라)
  → Eureka (서비스 등록)
    → Auth Server (인증)
      → API Gateway + 4개 서비스
        → Recommend Service

# 공통 이미지 파일 로드 (API Gateway, Auth Server)
docker load -i infra-images.tar

# 로컬 환경 변수 준비
cp .env.example .env

# msa-lecture/auth-server:1.0 등 태그 확인
docker images

## 프로젝트 루트에서 (초기 트러블슈팅/리빌드 고려, 캐시 없이 빌드, 컨테이너는 묶어서 백그라운드로 실행)
docker compose build --no-cache
docker compose up -d

## 또는 한줄로
docker compose build --no-cache && docker compose up -d

# 로그 확인
## 전체 로그 한번에 보기
docker compose logs -f

## 또는 개별 컨테이너 로그 보기
docker compose logs -f [서비스명]

docker compose logs -f mariadb
docker compose logs -f kafka
docker compose logs -f eureka-server
docker compose logs -f auth-server
docker compose logs -f api-gateway
docker compose logs -f user-service
docker compose logs -f course-service
docker compose logs -f enrollment-service
docker compose logs -f payment-service
docker compose logs -f recommend-service

# 전체 종료 (또는 컨테이너 빌드 중, 실패 시에 기존 컨테이너 정리)
docker compose down

# 서버 기동 상태 확인
http://localhost:8761/

# 프론트엔드 실행
## 로컬 실행 방법
cd vue-frontend
npm install
npm run dev

## 브라우저에서 접속
http://localhost:3000 

---

## AI 맞춤 복지 추천 채팅

기업 HR 담당자가 채팅창에 회사 규모, 업종, 임직원 특성, 복지 고민과 예산 등을 자유롭게 입력하면 Gemini가 현재 판매 가능한 복지 프로그램을 비교하여 추천합니다.

### 주요 시나리오

1. 복지 공급업체가 건강검진, 심리 상담, 운동 지원, 교육, 식대, 리조트, 육아 지원 등의 상품을 등록합니다.
2. 등록된 상품은 MariaDB의 `courses` 테이블에 저장됩니다.
3. 기업 HR 담당자가 마이페이지의 **AI 맞춤 복지 추천** 채팅창에 회사 상황을 입력합니다.
4. Recommend Service가 Course Service를 통해 DB에 등록된 상품과 해당 기업의 기존 도입 이력을 조회합니다.
5. Gemini가 실제 등록 상품 중 최대 3개를 선정하고 추천 이유와 적합도 점수를 반환합니다.
6. 이미 도입한 상품과 DB에 존재하지 않는 상품은 추천 결과에서 제외됩니다.

```text
HR 담당자 채팅 입력
  → API Gateway
  → Recommend Service
  → Course/Enrollment Service 조회
  → MariaDB의 실제 복지 상품 및 도입 이력
  → Gemini 분석
  → 추천 답변과 상품 카드 표시
```

### Gemini 환경 변수

`recommend-service` 폴더에 예제 파일을 복사합니다.

```bash
cd recommend-service
cp .env.example .env
```

생성한 `.env`에 Google AI Studio에서 발급한 키를 입력합니다.

```env
GEMINI_API_KEY=발급받은_API_키
GEMINI_MODEL=gemini-3.5-flash
```

API 키가 포함된 `.env` 파일은 Git에 커밋하지 않습니다.

### 채팅 추천 API

```http
POST /api/recommend/chat/{userId}
Authorization: Bearer {accessToken}
Content-Type: application/json
```

요청 예시:

```json
{
  "message": "서울의 IT 회사이고 직원은 150명입니다. 최근 스트레스가 높아져 적합한 복지를 추천해 주세요.",
  "history": []
}
```

응답 예시:

```json
{
  "reply": "임직원의 스트레스 관리를 위해 등록된 심리 상담 프로그램을 추천합니다.",
  "recommendedCourses": [
    {
      "id": 1,
      "title": "임직원 심리 상담",
      "score": 0.95,
      "reason": "IT 기업 임직원의 직무 스트레스 관리에 적합합니다."
    }
  ]
}
```

실제 응답의 상품 객체에는 카테고리, 가격, 공급업체 ID, 도입 수 등의 필드도 포함됩니다.

### 동작 확인

먼저 공급업체 계정으로 복지 상품을 하나 이상 등록해야 합니다. DB에 활성화된 상품이 없으면 AI는 추천 가능한 상품이 없다고 안내합니다.

```bash
cd recommend-service
.venv/bin/python -m scripts.test_gemini_recommendation
```

추천 서비스 Swagger 문서:

http://localhost:8085/docs
