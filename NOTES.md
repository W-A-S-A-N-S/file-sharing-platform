# 개발 노트

## 프로젝트 정보

### 프로젝트명
File Sharing Platform - Google Drive 영감 파일 공유 및 협업 플랫폼

### 개발 기간
2025-10-31 ~ 진행중

### 기술 스택
- **백엔드**: Python 3.12, FastAPI, SQLAlchemy 2.0, SQLite (async)
- **프론트엔드**: React 19.1.1, Vite, React Router, Axios
- **인증**: JWT + Refresh Token (bcrypt 해싱)
- **파일 처리**: aiofiles (비동기)

---

## 실행 방법

### 백엔드 실행
```bash
cd backend
.venv\Scripts\activate  # Windows
uvicorn main:app --reload
```
- URL: http://localhost:8000
- API Docs: http://localhost:8000/docs

### 프론트엔드 실행
```bash
cd frontend
npm run dev
```
- URL: http://localhost:5173

---

## 테스트 계정

- **이메일**: `sans@sans.com`
- **비밀번호**: `Test1234`

---

## 주요 구현 사항

### 백엔드 아키텍처
- **모델 기반 설계**: User, File, FilePermission, SharedLink, RefreshToken
- **계층 분리**: Models → Services → Routers
- **비동기 처리**: 모든 I/O 작업 async/await
- **SQLAlchemy 2.0**: 최신 문법 사용 (select() 스타일)
- **Pydantic v2**: 요청/응답 스키마 검증

### 인증 시스템
- JWT 액세스 토큰 (30분 만료)
- 리프레시 토큰 로테이션 (7일 만료)
- bcrypt 비밀번호 해싱
- 의존성 주입을 통한 인증 처리

### 파일 관리
- 최대 업로드 크기: 500MB
- 지원 타입: IMAGE, VIDEO, AUDIO, DOCUMENT, OTHER
- 실행 파일 차단 (.exe, .bat, .sh 등)
- 파일 스트리밍 지원 (미디어 파일)

### 권한 시스템
- READ: 파일 조회/다운로드
- WRITE: 파일 수정/삭제
- 소유자는 모든 권한 보유
- (file_id, user_id) 고유 제약

### 공유 링크
- 32자 랜덤 토큰 생성
- 선택적 만료 시간 설정
- 인증 없이 액세스 가능
- 활성화/비활성화 토글

---

## 데이터베이스

### 현재: SQLite (개발용)
- 파일: `file_sharing.db`
- 드라이버: aiosqlite (비동기)

### 프로덕션 고려사항
- PostgreSQL 전환 권장
- Connection pooling 설정 필요
- 마이그레이션 도구: Alembic

---

## 환경 변수

### 백엔드 (.env)
```env
DATABASE_URL=sqlite+aiosqlite:///./file_sharing.db
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
MAX_FILE_SIZE=524288000
UPLOAD_DIR=uploads
```

### 프론트엔드 (.env)
```env
VITE_API_BASE_URL=http://localhost:8000
```

---

## API 엔드포인트 요약

### 인증
- POST `/auth/register` - 회원가입
- POST `/auth/login` - 로그인
- POST `/auth/refresh` - 토큰 갱신
- GET `/auth/me` - 현재 사용자

### 파일
- POST `/files/upload` - 업로드
- GET `/files/` - 목록 (페이지네이션)
- GET `/files/search?q=` - 검색
- GET `/files/{id}` - 상세
- GET `/files/{id}/download` - 다운로드
- GET `/files/{id}/stream` - 스트리밍
- PATCH `/files/{id}` - 수정
- DELETE `/files/{id}` - 삭제

### 권한
- POST `/files/{id}/permissions` - 권한 추가
- GET `/files/{id}/permissions` - 권한 목록
- PATCH `/files/{id}/permissions/{pid}` - 권한 수정
- DELETE `/files/{id}/permissions/{pid}` - 권한 삭제

### 공유 링크
- POST `/files/{id}/shared-links` - 링크 생성
- GET `/files/{id}/shared-links` - 링크 목록
- GET `/shared/{token}` - 공개 조회
- GET `/shared/{token}/download` - 공개 다운로드
- GET `/shared/{token}/stream` - 공개 스트리밍
- PATCH `/files/{id}/shared-links/{lid}/deactivate` - 비활성화
- DELETE `/files/{id}/shared-links/{lid}` - 삭제

---

## 보안 고려사항

### 구현됨
- ✅ JWT 토큰 만료 시간
- ✅ Refresh token 로테이션
- ✅ 비밀번호 강도 검증 (8자+, 대/소문자, 숫자)
- ✅ bcrypt 해싱
- ✅ 실행 파일 업로드 차단
- ✅ 파일 크기 제한

### 추가 필요
- [ ] Rate limiting (DDoS 방지)
- [ ] HTTPS 강제
- [ ] 파일 바이러스 스캔
- [ ] SQL Injection 방어 재확인
- [ ] XSS 방어
- [ ] CSRF 토큰

---

## 알려진 이슈

1. **CORS 설정**: 현재 모든 origin 허용 (개발용)
   - 프로덕션에서는 특정 도메인만 허용 필요

2. **데이터베이스**: SQLite는 프로덕션 부적합
   - PostgreSQL/MySQL 전환 권장

3. **파일 스토리지**: 로컬 파일시스템 사용
   - AWS S3, Google Cloud Storage 고려

4. **에러 처리**: 일부 엔드포인트 개선 필요

---

## 성능 최적화 아이디어

- [ ] 파일 목록 캐싱 (Redis)
- [ ] 썸네일 생성 및 캐싱
- [ ] CDN 활용 (정적 파일)
- [ ] 데이터베이스 인덱스 최적화
- [ ] 페이지네이션 개선
- [ ] 파일 압축 전송

---

## 참고 자료

### FastAPI
- 공식 문서: https://fastapi.tiangolo.com/
- SQLAlchemy 2.0: https://docs.sqlalchemy.org/

### React
- React 19 문서: https://react.dev/
- Vite: https://vitejs.dev/

### 보안
- OWASP Top 10: https://owasp.org/www-project-top-ten/
- JWT 모범 사례: https://tools.ietf.org/html/rfc8725

---

## 팀 노트

### 코딩 컨벤션
- Python: PEP 8
- JavaScript: ESLint 설정 준수
- 커밋 메시지: Conventional Commits

### Git 브랜치 전략
- `main`: 프로덕션
- `develop`: 개발
- `feature/*`: 기능 개발
- `bugfix/*`: 버그 수정

---

*Last Updated: 2025-10-31*
