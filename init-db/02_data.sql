-- Welfit 기업 복지 플랫폼 초기 샘플 데이터
-- 8개 카테고리별 실감나는 복지 프로그램 및 테스트 계정 구성

-- 1. 사용자 계정 생성 (INSTRUCTOR: 복지 공급사, STUDENT: 기업 HR 담당자)
-- 비밀번호는 모두 'password' (BCrypt: $2a$10$dXJ3SW6G7P50lGmMkkmwe.20cQQubK3.HZWzG3YB1tlRy.fqvM/BG)
INSERT INTO users (id, email, password, name, role, created_at, updated_at) VALUES
(1, 'vendor1@welfit.com', '$2a$10$dXJ3SW6G7P50lGmMkkmwe.20cQQubK3.HZWzG3YB1tlRy.fqvM/BG', '(주)한국헬스케어네트워크', 'INSTRUCTOR', NOW(), NOW()),
(2, 'vendor2@welfit.com', '$2a$10$dXJ3SW6G7P50lGmMkkmwe.20cQQubK3.HZWzG3YB1tlRy.fqvM/BG', '(주)마인드케어EAP솔루션', 'INSTRUCTOR', NOW(), NOW()),
(3, 'vendor3@welfit.com', '$2a$10$dXJ3SW6G7P50lGmMkkmwe.20cQQubK3.HZWzG3YB1tlRy.fqvM/BG', '(주)에듀테크글로벌', 'INSTRUCTOR', NOW(), NOW()),
(4, 'vendor4@welfit.com', '$2a$10$dXJ3SW6G7P50lGmMkkmwe.20cQQubK3.HZWzG3YB1tlRy.fqvM/BG', '(주)웰빙라이프케어', 'INSTRUCTOR', NOW(), NOW()),
(5, 'hr@kakao.com', '$2a$10$dXJ3SW6G7P50lGmMkkmwe.20cQQubK3.HZWzG3YB1tlRy.fqvM/BG', '카카오 HR 복지기획팀', 'STUDENT', NOW(), NOW()),
(6, 'hr@toss.com', '$2a$10$dXJ3SW6G7P50lGmMkkmwe.20cQQubK3.HZWzG3YB1tlRy.fqvM/BG', '비바리퍼블리카 People팀', 'STUDENT', NOW(), NOW()),
(7, 'hr@samsung.com', '$2a$10$dXJ3SW6G7P50lGmMkkmwe.20cQQubK3.HZWzG3YB1tlRy.fqvM/BG', '삼성전자 인사지원그룹', 'STUDENT', NOW(), NOW())
ON DUPLICATE KEY UPDATE id=id;

-- 2. 기업 HR 프로필 샘플 데이터 (AI 맞춤 추천 연동)
INSERT INTO company_profiles (id, user_id, industry, employee_count, average_age, location, budget_per_employee, interest_category, created_at, updated_at) VALUES
(1, 5, 'IT / 플랫폼', 250, 31.50, '경기 성남시 판교', 300000.00, 'MENTAL', NOW(), NOW()),
(2, 6, '핀테크 / 스타트업', 120, 29.00, '서울 강남구 테헤란로', 400000.00, 'EDUCATION', NOW(), NOW()),
(3, 7, '전자 / 제조업', 1500, 42.00, '경기 수원시 영통구', 500000.00, 'HEALTH', NOW(), NOW())
ON DUPLICATE KEY UPDATE id=id;

-- 3. 복지 프로그램(Courses) 샘플 데이터 (8개 카테고리 x 2개 = 총 16개)
INSERT INTO courses (id, title, description, category, price, instructor_id, enrollment_count, status, created_at, updated_at) VALUES
-- HEALTH (건강검진 / 의료)
(1, '[프리미엄] 전국 100대 종합병원 임직원 종합 건강검진 패키지', '전국 주요 대학병원 및 전문 검진센터 연계 80여 종 정밀 검사, VIP 전용 예약 및 가족 우대 할인 지원', 'HEALTH', 500000.00, 1, 42, 'ACTIVE', NOW(), NOW()),
(2, '[덴탈케어] 임직원 및 가족 맞춤형 치과/안과 비급여 의료 지원', '스케일링 연 2회 무료, 임플란트 및 시력교정(라식/라섹) 제휴 병원 단체 할인 혜택', 'HEALTH', 150000.00, 1, 28, 'ACTIVE', NOW(), NOW()),

-- FITNESS (운동 / 체력관리)
(3, '[올패스] 전국 2,000개 헬스/PT/요가/필라테스 통합 멤버십', '직장 및 거주지 인근 제휴 피트니스 센터를 모바일 바코드로 자유롭게 이용하는 무제한 운동 구독권', 'FITNESS', 120000.00, 4, 65, 'ACTIVE', NOW(), NOW()),
(4, '[오피스웰니스] 사내 척추 체형교정 & 찾아가는 스트레칭 PT', '전문 물리치료사 및 트레이너가 주 2회 사내로 방문하여 거북목, 허리 통증 케어 세션 진행', 'FITNESS', 800000.00, 4, 19, 'ACTIVE', NOW(), NOW()),

-- MENTAL (심리상담 / 멘탈케어)
(5, '[1:1 비밀보장] 전문 임상심리사 임직원 심리상담 EAP 프로그램', '직무 스트레스, 번아웃, 대인관계 고민을 전문 심리상담사와 대면/비대면으로 해결하는 1:1 상담', 'MENTAL', 250000.00, 2, 53, 'ACTIVE', NOW(), NOW()),
(6, '[마인드풀니스] 부서 맞춤형 힐링 명상 & 스트레스 진단 워크숍', '뇌파 기반 스트레스 측정과 팀 단위 힐링 명상, 사내 멘탈 웰빙 문화 조성을 위한 집단 프로그램', 'MENTAL', 450000.00, 2, 22, 'ACTIVE', NOW(), NOW()),

-- EDUCATION (교육 / 자기계발)
(7, '[무제한패스] IT 실무 & 생성형 AI 비즈니스 온라인 교육 구독', '최신 개발, 데이터 사이언스, AI 실무 활용, 직무 공통 역량을 무제한 학습할 수 있는 온라인 플랫폼', 'EDUCATION', 300000.00, 3, 78, 'ACTIVE', NOW(), NOW()),
(8, '[글로벌어학] 1:1 원어민 화상 비즈니스 영어 & 제2외국어 코칭', '실제 비즈니스 미팅, 프레젠테이션, 영문 이메일 첨삭을 맞춤형으로 지도하는 화상 어학 프로그램', 'EDUCATION', 200000.00, 3, 35, 'ACTIVE', NOW(), NOW()),

-- FAMILY (가족케어 / 자녀돌봄)
(9, '[패밀리케어] 영유아 자녀 돌봄 전문 시터 매칭 & 긴급 보육 지원', '신원 검증된 전문 돌봄 교사 매칭, 야근이나 출장 시 긴급 보육 및 등하원 도우미 지원 서비스', 'FAMILY', 350000.00, 4, 31, 'ACTIVE', NOW(), NOW()),
(10, '[진로진학] 중고등 자녀 입시 컨설팅 & 맞춤형 1:1 멘토링', '명문대 멘토단의 과목별 학습 코칭 및 전문 입시 컨설턴트의 1:1 진학 진로 설계 상담 지원', 'FAMILY', 400000.00, 3, 17, 'ACTIVE', NOW(), NOW()),

-- CULTURE (문화 / 여가)
(11, '[컬처패스] 매월 영화/뮤지컬/전시회 티켓 & 도서 구입비 지원', 'CGV/메가박스 영화 관람권, 인기 뮤지컬/연극 할인, 예스24/교보문고 자기계발 도서비 정기 지원', 'CULTURE', 80000.00, 4, 88, 'ACTIVE', NOW(), NOW()),
(12, '[원데이클래스] 퇴근 후 리프레시 취미 클래스 정기 구독', '도예, 가죽공예, 베이킹, 플라워 레슨 등 매월 원하는 취미 클래스를 체험하는 힐링 프로그램', 'CULTURE', 100000.00, 4, 46, 'ACTIVE', NOW(), NOW()),

-- TRAVEL (휴양 / 여행)
(13, '[휴양시설] 전국 프리미엄 호텔 & 리조트 법인 회원가 지원', '아난티, 롯데호텔, 한화/소노 리조트 등 전국 30여 개 최고급 휴양 시설을 임직원 단독 특가로 이용', 'TRAVEL', 200000.00, 4, 95, 'ACTIVE', NOW(), NOW()),
(14, '[워케이션] 제주/강릉 거점 오피스 & 오션뷰 숙소 워케이션 패키지', '초고속 인터넷과 모니터가 완비된 공유오피스 및 감성 숙소를 결합한 1주일 워케이션 지원 프로그램', 'TRAVEL', 600000.00, 4, 40, 'ACTIVE', NOW(), NOW()),

-- FOOD (식음료 / 사내간식)
(15, '[스낵큐레이션] 사내 맞춤형 스낵바 & 프리미엄 원두커피 머신', '매주 임직원 취향에 맞춘 인기 간식 자동 배송 및 고급 에스프레소 머신 무상 렌탈 관리 서비스', 'FOOD', 500000.00, 4, 62, 'ACTIVE', NOW(), NOW()),
(16, '[모바일식대] 전국 제휴 식당 & 배달앱 모바일 식대 결제 시스템', '종이 식권과 법인카드 없이 모바일 앱 바코드로 주변 식당에서 식대 결제 및 영수증 자동 정산', 'FOOD', 200000.00, 4, 71, 'ACTIVE', NOW(), NOW())
ON DUPLICATE KEY UPDATE id=id;
