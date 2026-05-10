# FastAPI 프로젝트 아키텍처 및 개발 가이드

## 1. 각 디렉터리의 역할 및 작성 파일 내용

본 프로젝트는 계층형 아키텍처(Layered Architecture) 패턴을 채택하여 유지보수성과 확장성을 높였습니다.

- **`app/core/`**
  - **역할:** 애플리케이션의 핵심 설정, 보안, 데이터베이스 연결 등 전역적으로 사용되는 공통 모듈을 관리합니다.
  - **작성 파일:** 환경 변수 설정(`config.py`), 데이터베이스 세션(`db/databases.py`), 보안/인증 관련 설정(`security.py`), 예외 처리(`exceptions.py`) 등.

- **`app/models/`**
  - **역할:** 데이터베이스 테이블과 1:1로 매핑되는 ORM(Object-Relational Mapping) 모델 클래스들이 위치합니다. (SQLAlchemy 사용)
  - **작성 파일:** `user.py`, `post.py`와 같이 실제 데이터베이스 테이블 구조와 관계(Relations)를 정의하는 클래스 파일.

- **`app/repositories/`**
  - **역할:** 데이터베이스 접근(Data Access) 로직을 전담합니다. 쿼리를 실행하여 데이터를 생성, 조회, 수정, 삭제(CRUD)합니다.
  - **작성 파일:** `user_repository.py`와 같이 특정 모델에 대한 데이터베이스 I/O 작업을 수행하는 클래스/함수 파일. 비즈니스 로직은 포함하지 않습니다.

- **`app/schemas/`**
  - **역할:** 클라이언트와 API 간에 주고받는 데이터의 구조(Request/Response)를 정의하고 유효성을 검증합니다. (Pydantic 사용)
  - **작성 파일:** `user_schema.py`와 같이 데이터 형, 길이 검증, 정규식 등이 포함된 Pydantic 모델 파일(DTO 역할).

- **`app/services/`**
  - **역할:** 애플리케이션의 핵심 **비즈니스 로직**을 담당합니다. API 라우터로부터 요청을 받아 조건에 따라 가공하고, Repository를 호출하여 DB 작업을 지시합니다.
  - **작성 파일:** `user_service.py` 등 데이터 검증 성공 후 실제로 수행되어야 하는 회원가입, 패스워드 암호화 등의 로직을 담은 파일.

- **`app/apis/`**
  - **역할:** API 엔드포인트(URL 경로)와 HTTP 메서드(GET, POST 등)를 정의하는 컨트롤러/라우터 계층입니다.
  - **작성 파일:** `user_api.py`와 같이 `@router.get(...)` 데코레이터를 이용해 라우팅을 담당하며, Service 계층의 함수를 호출하고 결과를 반환합니다.

---

## 2. 주요 파일의 역할

- **`app/main.py`**
  - FastAPI 애플리케이션의 진입점(Entry Point)입니다.
  - `FastAPI()` 인스턴스를 생성하고, 정적 파일 경로 마운트, 미들웨어 등록, 그리고 작성된 API 라우터들(`app.include_router`)을 연결합니다.

- **`app/core/config.py`**
  - 애플리케이션에서 사용할 다양한 환경 변수와 설정값(비밀키, DB 접속 정보, JWT 만료 시간 등)을 정의합니다.
  - 주로 `pydantic-settings`의 `BaseSettings`를 상속받아 `.env` 파일의 값을 자동으로 불러와 타입 힌팅과 함께 제공하는 역할을 합니다.

- **`pyproject.toml`**
  - 모던 파이썬 프로젝트의 메타데이터와 패키지 의존성을 관리하는 표준 설정 파일입니다.
  - 설치해야 할 라이브러리 목록뿐만 아니라, 린터(linter), 포매터(formatter), 빌드 시스템(Poetry, uv, Hatch 등)의 설정을 함께 명시합니다.

- **`uv.lock`**
  - `uv` 패키지 매니저를 통해 생성된 종속성 잠금(Lock) 파일입니다.
  - `pyproject.toml`에 명시된 라이브러리 및 그 하위 의존성 라이브러리들의 **정확한 버전**을 기록하여, 다른 환경에서도 100% 동일한 패키지 환경이 구성되도록 보장합니다.

---

## 3. 데이터베이스 연결 설정 (`app/core/db/databases.py`)

이 파일은 SQLAlchemy를 이용해 애플리케이션이 데이터베이스와 통신할 수 있도록 엔진(Engine)과 세션(Session)을 구성합니다.

1. **Engine 생성:** `create_engine(DATABASE_URL)`을 통해 데이터베이스와 커넥션 풀을 생성합니다.
2. **Session 생성:** `sessionmaker(bind=engine)`을 사용하여 트랜잭션 단위로 데이터베이스 작업을 수행할 수 있는 Session 클래스를 만듭니다.
3. **Base Class 정의:** 모델들이 상속받을 `declarative_base()` 객체를 생성하여, SQLAlchemy가 테이블 구조를 인식하게 합니다.
4. **의존성 주입(Dependency):** FastAPI 엔드포인트에서 데이터베이스 세션을 쉽게 주입받고 작업 후 반환할 수 있도록 `get_db()` 제너레이터 함수를 구현합니다.

---

## 4. SQLAlchemy 모델 작성 및 Alembic 마이그레이션 수행

### 모델 작성 (SQLAlchemy)

`app/models/` 디렉터리에 `Base`를 상속받는 파이썬 클래스를 정의합니다.

```python
# 예시: app/models/user.py
from sqlalchemy import Column, Integer, String
from app.core.db.databases import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
```

### 마이그레이션 수행 (Alembic)

모델의 변경사항(생성, 수정, 삭제)을 실제 DB 테이블에 반영(마이그레이션)하는 도구입니다.

1. **Alembic 초기화:** `alembic init alembic` 명령어로 설정 디렉터리를 생성합니다.
2. **환경 설정:** `alembic/env.py` 파일 내에서 모델의 메타데이터를 인식하도록 설정합니다. (`target_metadata = Base.metadata`)
3. **리비전(스크립트) 생성:** 모델 변경 후 터미널에서 다음 명령어를 실행해 마이그레이션 스크립트를 자동 생성합니다.
   - `alembic revision --autogenerate -m "create user table"`
4. **DB 적용 (Upgrade):** 생성된 스크립트를 실제 데이터베이스에 반영합니다.
   - `alembic upgrade head`

---

## 5. API 구현 흐름

요구사항이 접수되면 통상적으로 다음과 같은 흐름으로(Bottom-Up 또는 Top-Down) 개발을 진행합니다.

1. **Schema 정의 (`app/schemas/`)**
   - API가 클라이언트로부터 어떤 데이터를 받고, 어떤 데이터를 반환할지 Pydantic 모델을 작성하여 스펙을 확정합니다.
2. **DB Model 정의 (`app/models/`)**
   - 새로운 데이터 테이블이 필요하다면 SQLAlchemy 모델을 작성하고, Alembic으로 데이터베이스를 마이그레이션 합니다.
3. **Repository 구현 (`app/repositories/`)**
   - 해당 데이터를 조회하고 조작할 수 있는 DB 쿼리 함수(CRUD)를 작성합니다.
4. **Service 구현 (`app/services/`)**
   - 작성한 Repository 함수를 호출하고, 추가적인 비즈니스 규칙(비밀번호 해싱, 예외 처리 등)을 적용하는 함수를 작성합니다.
5. **API Endpoint 구현 (`app/apis/`)**
   - FastAPI 라우터(`@router`)를 생성하고, Endpoint 경로를 지정합니다.
   - 클라이언트의 Request 파라미터(`Schema` 형태)를 받아 `Service`에 전달하고, 그 결과를 반환합니다.
6. **Router 등록 (`app/main.py`)**
   - 새로 만든 라우터를 `main.py`의 `app.include_router()`에 등록하여 서버에서 실행되게 합니다.
