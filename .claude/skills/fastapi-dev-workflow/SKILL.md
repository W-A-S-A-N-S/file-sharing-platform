---
name: fastapi-dev-workflow
description: FastAPI 프로젝트 개발 워크플로우 가이드. 사용자와의 대화형 요구사항 수집, 단계별 개발 및 승인 프로세스, 테스트 방식 제안을 통한 협업 개발 방식을 제공. FastAPI Standard 최신 버전, Python 3.12, SQLAlchemy 2.0+, 비동기 처리, JWT 인증, 파일 처리 등 모범 사례 적용.
---

# FastAPI Development Workflow

FastAPI 프로젝트를 사용자와 협업하며 단계적으로 개발하는 스킬입니다.

## Core Principles

### 1. 대화형 요구사항 수집
- 사용자가 서비스를 제안하면 구체적인 질문을 통해 요구사항을 수집
- 기능 범위, 데이터 모델, API 엔드포인트, 인증 방식 등을 명확히 파악
- 한 번에 너무 많은 질문을 하지 않고, 핵심부터 점진적으로 질문

### 2. 사용자 주도 실행
- **터미널 작업은 사용자가 직접 수행**
- Claude는 실행할 명령어와 그 이유를 제시
- 실제 실행은 사용자의 환경에서 이루어짐

### 3. 단계별 개발 및 승인
- 작업을 논리적 단위로 분할 (예: 데이터 모델 → 인증 → CRUD → 파일 처리)
- 각 단계마다:
  1. 코드 작성 및 제공
  2. 테스트 방법 제안
  3. 사용자의 테스트 및 승인 대기
  4. 승인 후 다음 단계 진행

## Technical Standards

### Environment
- **Python**: 3.12
- **FastAPI**: Standard 버전 최신 (설치: `pip install "fastapi[standard]"`)
- **SQLAlchemy**: 2.0 이상

### Project Structure
```
project_root/
├── main.py              # 앱 엔트리포인트
├── .env                 # 환경 변수
├── requirements.txt     # 의존성
├── app/
│   ├── __init__.py
│   ├── models/         # SQLAlchemy 모델
│   ├── schemas/        # Pydantic 스키마
│   │   ├── requests/   # 요청 스키마
│   │   └── responses/  # 응답 스키마
│   ├── routers/        # 라우터 (기능별)
│   ├── services/       # 비즈니스 로직
│   ├── auth/           # 인증/인가
│   ├── database.py     # DB 설정
│   └── config.py       # 설정 관리
```

### Core Libraries
```python
# 필수
fastapi[standard]      # 최신 standard 버전
sqlalchemy>=2.0        # ORM
pydantic>=2.0          # 데이터 검증
pydantic-settings      # 설정 관리

# 인증
pyjwt                  # JWT 토큰
bcrypt                 # 비밀번호 해싱

# 환경 변수
python-dotenv          # .env 파일 로드

# 비동기 파일 처리
aiofiles               # 비동기 파일 I/O
```

### Lifecycle Management
```python
from contextlib import asynccontextmanager
from fastapi import FastAPI

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 시작 시
    print("Application startup")
    yield
    # 종료 시
    print("Application shutdown")

app = FastAPI(lifespan=lifespan)
```

### SQLAlchemy 2.0 Syntax
```python
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

# 올바른 2.0 문법
async def get_user(db: AsyncSession, user_id: int):
    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

# 트랜잭션 관리
async def create_user(db: AsyncSession, user_data: dict):
    user = User(**user_data)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user
```

### Performance Optimization
- 모든 I/O 작업은 비동기 처리 (`async`/`await`)
- 데이터베이스 쿼리 최적화 (eager loading, indexing)
- 커넥션 풀 설정
- 응답 캐싱 (필요시)

### API Documentation
```python
@router.post(
    "/users",
    response_model=UserResponse,
    status_code=201,
    summary="사용자 생성",
    description="""
    새로운 사용자를 생성합니다.
    
    - **email**: 유효한 이메일 형식이어야 합니다
    - **password**: 최소 8자, 영문/숫자/특수문자 포함
    - **name**: 2-50자 사이
    
    Returns:
        생성된 사용자 정보 (비밀번호 제외)
    """,
    tags=["users"]
)
async def create_user(user: UserCreate, db: AsyncSession = Depends(get_db)):
    ...
```

### Pydantic Schema Validation
```python
from pydantic import BaseModel, EmailStr, Field, field_validator

# 요청 스키마
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=100)
    name: str = Field(min_length=2, max_length=50)
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError('대문자 포함 필요')
        if not any(c.isdigit() for c in v):
            raise ValueError('숫자 포함 필요')
        return v

# 응답 스키마
class UserResponse(BaseModel):
    id: int
    email: EmailStr
    name: str
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)
```

### JWT Authentication
```python
import jwt
from datetime import datetime, timedelta
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def hash_password(password: str) -> str:
    return pwd_context.hash(password)
```

### File Handling
```python
import aiofiles
from fastapi import UploadFile, HTTPException
from pathlib import Path

# 파일 검증
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".pdf"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

async def validate_file(file: UploadFile):
    # 확장자 검증
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, "지원하지 않는 파일 형식")
    
    # 크기 검증
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(400, "파일 크기 초과")
    
    await file.seek(0)  # 포인터 리셋
    return content

# 안전한 파일명 생성
def safe_filename(filename: str) -> str:
    import re
    name = Path(filename).stem
    ext = Path(filename).suffix
    safe_name = re.sub(r'[^a-zA-Z0-9_-]', '_', name)
    return f"{safe_name}_{int(time.time())}{ext}"

# 청크 단위 저장
async def save_file_chunks(file: UploadFile, destination: Path):
    async with aiofiles.open(destination, 'wb') as f:
        while chunk := await file.read(8192):  # 8KB 청크
            await f.write(chunk)
```

### REST API Principles
- 적절한 HTTP 메서드 사용 (GET, POST, PUT, PATCH, DELETE)
- 리소스 기반 URL 설계 (`/users/{id}`, `/posts/{id}/comments`)
- 적절한 상태 코드 반환 (200, 201, 400, 401, 404, 500)
- 일관된 응답 구조
- 페이지네이션, 필터링, 정렬 지원

### Environment Variables (.env)
```python
# .env 파일
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DATABASE_URL=postgresql+asyncpg://user:pass@localhost/dbname

# config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    database_url: str
    
    model_config = ConfigDict(env_file=".env")

settings = Settings()
```

## Development Workflow

### Phase 1: 요구사항 수집
질문 예시:
- "어떤 주요 기능이 필요한가요? (예: 사용자 관리, 게시물, 댓글 등)"
- "인증이 필요한가요? JWT 방식을 사용할까요?"
- "어떤 데이터를 저장해야 하나요?"
- "파일 업로드가 필요한가요? 어떤 타입의 파일인가요?"
- "외부 API와 연동이 필요한가요?"

### Phase 2: 프로젝트 설정
제안할 명령어:
```bash
# 가상환경 생성 및 활성화
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
pip install "fastapi[standard]" sqlalchemy[asyncio] pydantic pydantic-settings \
    pyjwt bcrypt python-dotenv aiofiles asyncpg

# 프로젝트 구조 생성
mkdir -p app/{models,schemas/{requests,responses},routers,services,auth}
touch main.py .env requirements.txt app/__init__.py
```

### Phase 3: 단계별 개발
각 단계에서:
1. **코드 제공**: 해당 단계의 완전한 코드
2. **테스트 방법 제안**:
   ```bash
   # 서버 실행
   fastapi dev main.py
   
   # API 문서 확인
   # http://localhost:8000/docs
   
   # 테스트 요청 예시
   curl -X POST http://localhost:8000/api/users \
     -H "Content-Type: application/json" \
     -d '{"email":"test@example.com","password":"Test1234!"}'
   ```
3. **사용자 테스트 대기**: "테스트가 완료되면 다음 단계로 진행하겠습니다."
4. **피드백 반영**: 문제가 있으면 수정, 없으면 다음 단계

권장 단계 순서:
1. 데이터베이스 설정 및 모델
2. 기본 스키마 및 설정
3. 인증 시스템 (필요시)
4. 기본 CRUD 엔드포인트
5. 파일 처리 (필요시)
6. 추가 비즈니스 로직

## Testing Guidelines

사용자에게 제안할 테스트 방법:
- **대화형 문서**: FastAPI 자동 문서(`/docs`) 활용
- **curl 명령어**: 터미널에서 직접 테스트
- **HTTPie**: 더 읽기 쉬운 HTTP 클라이언트
- **Postman/Insomnia**: GUI 기반 테스트 도구

각 엔드포인트별 구체적인 테스트 케이스 제공:
- 정상 케이스
- 유효성 검증 실패 케이스
- 인증 실패 케이스 (필요시)
- 에러 처리 케이스

## Quality Checklist

각 단계 완료 전 확인:
- [ ] 모든 I/O 작업이 비동기로 처리되는가?
- [ ] SQLAlchemy 2.0 문법을 정확히 사용하는가?
- [ ] 트랜잭션이 올바르게 관리되는가?
- [ ] Pydantic 검증이 충분한가?
- [ ] API 문서에 상세한 설명이 있는가?
- [ ] REST 원칙을 준수하는가?
- [ ] 보안 정보가 .env에 있는가?
- [ ] 에러 처리가 적절한가?
- [ ] 파일 검증이 안전한가? (해당시)

## Example Interaction Pattern

```
Claude: 어떤 서비스를 만들고 싶으신가요?

User: 블로그 서비스를 만들고 싶어요.

Claude: 좋습니다! 몇 가지 질문이 있습니다:
1. 사용자 인증이 필요한가요?
2. 게시물에 어떤 정보가 필요한가요? (제목, 내용, 이미지 등)
3. 댓글 기능이 필요한가요?

[사용자 답변 후]

Claude: 알겠습니다. 단계별로 진행하겠습니다.
먼저 프로젝트 설정부터 시작할게요.

다음 명령어를 실행해주세요:
[명령어 제공]

[사용자 실행 후]

Claude: 이제 데이터베이스 모델을 작성하겠습니다.
[코드 제공]

테스트 방법:
1. 서버 실행: fastapi dev main.py
2. http://localhost:8000/docs 접속하여 API 문서 확인

테스트 완료 후 알려주시면 다음 단계로 진행하겠습니다.
```

## Notes

- 사용자의 경험 수준에 맞춰 설명 상세도 조절
- 에러 발생 시 구체적인 해결 방법 제시
- 모범 사례를 따르되 사용자의 요구사항을 우선시
- 각 단계에서 배운 내용을 다음 단계에 적용
