# 파일 공유 플랫폼

Google Drive에서 영감을 받은 풀스택 파일 공유 및 협업 플랫폼입니다.

[한국어 문서](README.ko.md) | [English](README.md)

## 기능

### 인증 및 사용자 관리
- JWT 인증을 통한 사용자 등록 및 로그인
- bcrypt를 이용한 안전한 비밀번호 해싱
- 보안 강화를 위한 토큰 갱신 메커니즘

### 파일 관리
- 파일 업로드/다운로드 (최대 500MB)
- 다양한 파일 형식 지원 (이미지, 비디오, 오디오, 문서)
- 파일명으로 검색
- 파일 메타데이터 관리 (이름 변경, 업데이트)
- 미디어 파일 스트리밍
- 자동 파일 유형 감지

### 협업 및 공유
- 공개/비공개 파일 설정
- 세밀한 권한 시스템 (읽기/쓰기)
- 특정 사용자와 파일 공유
- 선택적 만료 시간이 있는 공개 공유 링크
- 인증 없이 사용 가능한 공유 링크

## 기술 스택

### 백엔드
- **Python 3.12**
- **FastAPI** (fastapi[standard] 사용)
- **SQLAlchemy 2.0** (비동기 ORM)
- **SQLite** with aiosqlite (비동기 드라이버)
- **JWT 인증** (pyjwt)
- **bcrypt** 비밀번호 해싱
- **aiofiles** 비동기 파일 작업

### 프론트엔드
- **React 19.1.1**
- **Vite** (빌드 도구 & 개발 서버)
- **React Router** 클라이언트 사이드 라우팅
- **Axios** API 통신
- **ES6+** / JSX

## 프로젝트 구조

```
file-sharing-platform/
├── backend/                    # FastAPI 백엔드
│   ├── main.py                # 애플리케이션 진입점
│   ├── app/
│   │   ├── models/            # SQLAlchemy 모델
│   │   │   ├── user.py
│   │   │   ├── file.py
│   │   │   ├── file_permission.py
│   │   │   ├── shared_link.py
│   │   │   └── refresh_token.py
│   │   ├── schemas/           # Pydantic 스키마
│   │   │   ├── requests/      # 요청 DTO
│   │   │   └── responses/     # 응답 DTO
│   │   ├── routers/           # API 엔드포인트
│   │   │   ├── auth.py
│   │   │   ├── files.py
│   │   │   ├── permissions.py
│   │   │   └── shared_links.py
│   │   ├── services/          # 비즈니스 로직
│   │   │   ├── user_service.py
│   │   │   ├── file_service.py
│   │   │   ├── permission_service.py
│   │   │   └── shared_link_service.py
│   │   ├── auth/              # 인증
│   │   │   ├── jwt.py
│   │   │   ├── password.py
│   │   │   └── dependencies.py
│   │   ├── database.py        # 데이터베이스 설정
│   │   └── config.py          # 설정 관리
│   ├── requirements.txt
│   ├── .env
│   └── uploads/               # 업로드된 파일 저장소
├── frontend/                   # React 프론트엔드
│   ├── src/
│   │   ├── main.jsx           # React 앱 진입점
│   │   ├── App.jsx            # 메인 컴포넌트
│   │   ├── api/
│   │   │   └── client.js      # Axios API 클라이언트
│   │   └── components/
│   │       ├── Login.jsx
│   │       ├── FileUpload.jsx
│   │       ├── FileList.jsx
│   │       ├── FileEdit.jsx
│   │       ├── FilePreview.jsx
│   │       └── FilePermissions.jsx
│   ├── package.json
│   ├── vite.config.js
│   └── .env
└── README.md
```

## 시작하기

### 백엔드 설정

1. 백엔드 디렉토리로 이동:
```bash
cd backend
```

2. 가상환경 생성:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

3. 의존성 설치:
```bash
pip install -r requirements.txt
```

4. 다음 내용으로 `.env` 파일 생성:
```env
DATABASE_URL=sqlite+aiosqlite:///./file_sharing.db
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
MAX_FILE_SIZE=524288000
UPLOAD_DIR=uploads
```

5. 서버 실행:
```bash
uvicorn main:app --reload
# 또는
fastapi dev main.py
```

백엔드 서버: http://localhost:8000
API 문서: http://localhost:8000/docs

### 프론트엔드 설정

1. 프론트엔드 디렉토리로 이동:
```bash
cd frontend
```

2. 의존성 설치:
```bash
npm install
```

3. `.env` 파일 생성:
```env
VITE_API_BASE_URL=http://localhost:8000
```

4. 개발 서버 실행:
```bash
npm run dev
```

프론트엔드 서버: http://localhost:5173

### 테스트 계정

애플리케이션에 사전 설정된 테스트 계정:
- **이메일**: `sans@sans.com`
- **비밀번호**: `Test1234`

## API 엔드포인트

### 인증
- `POST /auth/register` - 신규 사용자 등록
- `POST /auth/login` - 로그인 및 JWT + 리프레시 토큰 발급
- `POST /auth/refresh` - 액세스 토큰 갱신
- `GET /auth/me` - 현재 사용자 정보 조회

### 파일
- `POST /files/upload` - 파일 업로드
- `GET /files/` - 내 파일 목록 조회 (페이지네이션)
- `GET /files/search?q=` - 파일 검색
- `GET /files/{id}` - 파일 정보 조회
- `GET /files/{id}/download` - 파일 다운로드
- `GET /files/{id}/stream` - 파일 스트리밍
- `PATCH /files/{id}` - 파일 정보 수정
- `DELETE /files/{id}` - 파일 삭제

### 권한
- `POST /files/{id}/permissions` - 권한 추가
- `GET /files/{id}/permissions` - 권한 목록 조회
- `PATCH /files/{id}/permissions/{pid}` - 권한 수정
- `DELETE /files/{id}/permissions/{pid}` - 권한 삭제

### 공유 링크
- `POST /files/{id}/shared-links` - 공유 링크 생성
- `GET /files/{id}/shared-links` - 공유 링크 목록 조회
- `GET /shared/{token}` - 공유 링크로 파일 정보 조회 (인증 불필요)
- `GET /shared/{token}/download` - 공유 링크로 다운로드
- `GET /shared/{token}/stream` - 공유 링크로 스트리밍
- `PATCH /files/{id}/shared-links/{lid}/deactivate` - 링크 비활성화
- `DELETE /files/{id}/shared-links/{lid}` - 링크 삭제

## 환경 변수

### 백엔드 (`backend/.env`)
```env
DATABASE_URL=sqlite+aiosqlite:///./file_sharing.db
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
MAX_FILE_SIZE=524288000  # 500MB (바이트)
UPLOAD_DIR=uploads
```

### 프론트엔드 (`frontend/.env`)
```env
VITE_API_BASE_URL=http://localhost:8000
```

## 데이터베이스 모델

### User (사용자)
- id, email (고유), hashed_password, name, created_at
- 관계: files, refresh_tokens

### File (파일)
- id, filename, original_filename, file_path, file_size, file_type, mime_type
- is_public, owner_id, created_at, updated_at
- 파일 유형: IMAGE, VIDEO, AUDIO, DOCUMENT, OTHER
- 관계: owner, permissions, shared_links

### FilePermission (파일 권한)
- id, file_id, user_id, permission (READ/WRITE), created_at
- (file_id, user_id)에 대한 고유 제약

### SharedLink (공유 링크)
- id, file_id, token (고유), is_active, created_at, expires_at
- 인증 없이 공개 액세스 허용

### RefreshToken (리프레시 토큰)
- 보안 강화를 위한 토큰 로테이션 지원

## 개발 노트

### 백엔드
- async/await를 사용한 완전한 비동기 처리
- SQLAlchemy 2.0 문법 사용
- Pydantic v2 유효성 검증
- 리프레시 토큰 로테이션을 사용한 JWT
- Bcrypt 비밀번호 해싱
- 파일 업로드 검증 (크기, 유형, 실행 파일 차단)
- 개발을 위한 CORS 활성화

### 프론트엔드
- 최신 훅을 사용한 React 19
- 빠른 개발 및 빌드를 위한 Vite
- 로컬 스토리지를 사용한 토큰 기반 인증
- 이미지, 비디오, 오디오 파일 미리보기
- 권한 관리 UI
- 링크 생성을 통한 공개 공유

## 보안 기능

- 비밀번호 요구사항 (최소 8자, 대문자, 소문자, 숫자 포함)
- JWT 토큰 만료 (기본 30분)
- 리프레시 토큰 로테이션
- 실행 파일 업로드 차단
- CORS 설정
- bcrypt를 사용한 안전한 비밀번호 해싱

## 라이선스

MIT

## 저자

Claude Code로 제작
