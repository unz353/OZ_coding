import re
from typing import List, Optional
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field, field_validator

router = APIRouter(prefix="/practice_api", tags=["Users"])

user_list = [
	{
		"id": 1,
		"name": "홍길동",
		"age": 24,
		"email": "gildong24@example.com",
		"password": "Password1234!!"
	},
	{
		"id": 2,
		"name": "장문복",
		"age": 21,
		"email": "moonluck12@example.com",
		"password": "Check1321!"
	},
	{
		"id": 3,
		"name": "임우진",
		"age": 31,
		"email": "limousine33@example.com",
		"password": "lwsPAssword12@"
	}
]

# 응답용 모델 (비밀번호 제외)
class UserResponse(BaseModel):
    id: int
    name: str
    age: int
    email: str

# 생성용 모델 (입력값 검증 포함)
class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=10)
    age: int = Field(..., ge=14)
    email: str = Field(..., max_length=30, pattern=r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
    password: str = Field(..., min_length=8, max_length=20)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if not re.match(r"^(?=.*[a-z])(?=.*[A-Z])(?=.*[\W_]).+$", v):
            raise ValueError("비밀번호는 대소문자와 특수문자를 각각 1개 이상 포함해야 합니다.")
        return v

# 수정용 모델 (모든 항목 Optional, 입력값 검증 포함)
class UserUpdate(BaseModel):
    age: Optional[int] = Field(None, ge=14)
    email: Optional[str] = Field(None, max_length=30, pattern=r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
    password: Optional[str] = Field(None, min_length=8, max_length=20)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not re.match(r"^(?=.*[a-z])(?=.*[A-Z])(?=.*[\W_]).+$", v):
            raise ValueError("비밀번호는 대소문자와 특수문자를 각각 1개 이상 포함해야 합니다.")
        return v


@router.get("/users", response_model=List[UserResponse])
def get_users():
    return user_list


@router.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int):
    for user in user_list:
        if user["id"] == user_id:
            return user
            
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")


@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate):
    # 이메일 중복 검증
    if any(existing_user["email"] == user.email for existing_user in user_list):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")
        
    # 가장 큰 id 값을 찾아 +1 적용 (데이터가 없을 경우 1)
    new_id = max((u["id"] for u in user_list), default=0) + 1
    new_user = user.model_dump()
    new_user["id"] = new_id
    user_list.append(new_user)
    return new_user


@router.patch("/users/{user_id}", response_model=UserResponse)
def update_user(user_id: int, user_update: UserUpdate):
    # 입력되지 않은 필드는 무시하여 추출
    update_data = user_update.model_dump(exclude_unset=True)
    
    if not update_data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="At least one field must be provided for update")
        
    for i, user in enumerate(user_list):
        if user["id"] == user_id:
            user_list[i].update(update_data)
            return user_list[i]
            
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int):
    for i, user in enumerate(user_list):
        if user["id"] == user_id:
            del user_list[i]
            return
            
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")