import enum
from sqlalchemy import (
    Column, Integer, BigInteger, SmallInteger, String, 
    Boolean, Text, DateTime, Numeric, ForeignKey, Enum as SQLEnum
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.db.databases import Base

class Gender(str, enum.Enum):
    M = "M"
    F = "F"

class Role(str, enum.Enum):
    PENDING = "PENDING"
    STAFF = "STAFF"
    ADMIN = "ADMIN"

class Department(str, enum.Enum):
    MEDICAL = "MEDICAL"
    DEV = "DEV"
    RESEARCH = "RESEARCH"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), unique=True, index=True)
    hashed_password = Column(String(255), nullable=False, comment="해쉬화 된 비밀번호 저장")
    name = Column(String(20))
    phone_number = Column(String(20), unique=True, comment="유저 휴대폰 번호")
    gender = Column(SQLEnum(Gender), nullable=False, comment="성별 선택")
    department = Column(SQLEnum(Department), nullable=False, comment="부서 선택")
    role = Column(SQLEnum(Role), nullable=False, comment="부여된 역할 권한")
    is_active = Column(Boolean, nullable=False, default=True, comment="계정 활성화 여부")
    created_at = Column(DateTime, nullable=False, server_default=func.now(), comment="유저 생성 일시")
    updated_at = Column(DateTime, onupdate=func.now(), comment="유저 정보 수정 일시")
    xray_images = relationship("XrayImage", back_populates="uploader")


class Patient(Base):
    __tablename__ = "patients"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(30), nullable=False, comment="환자 성명")
    age = Column(SmallInteger, nullable=False)
    gender = Column(SQLEnum(Gender), nullable=True, comment="환자 성별")
    phone = Column(String(11), nullable=False, comment="환자 연락처, 국내 전화번호로 한정")
    created_at = Column(DateTime, nullable=False, server_default=func.now(), comment="환자 정보 등록 일시")
    updated_at = Column(DateTime, onupdate=func.now(), comment="환자 정보 수정 일시")
    medical_records = relationship("MedicalRecord", back_populates="patient", cascade="all, delete-orphan")


class MedicalRecord(Base):
    __tablename__ = "medical_records"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    patient_id = Column(BigInteger, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, comment="환자 정보 테이블 FK")
    chart_number = Column(String(50), nullable=False, unique=True, comment="환자 진료 차트 번호")
    symptoms = Column(Text, nullable=False, comment="환자 증상 기록")
    created_at = Column(DateTime, nullable=False, server_default=func.now(), comment="진료 정보 등록 일시")
    updated_at = Column(DateTime, onupdate=func.now(), comment="진료 정보 수정 일시")
    patient = relationship("Patient", back_populates="medical_records")
    xray_images = relationship("XrayImage", back_populates="record", cascade="all, delete-orphan")
    ai_analysis_results = relationship("AiAnalysisResult", back_populates="record", cascade="all, delete-orphan")


class XrayImage(Base):
    __tablename__ = "xray_images"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    record_id = Column(BigInteger, ForeignKey("medical_records.id", ondelete="CASCADE"), nullable=False, comment="진료 기록 id")
    uploader_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, comment="X-ray 이미지를 업로드한 유저의 id")
    image_url = Column(String(2048), nullable=False, comment="이미지 url")
    shooting_datetime = Column(DateTime, nullable=False, comment="X-ray 촬영일시")
    created_at = Column(DateTime, nullable=False, server_default=func.now(), comment="X-ray 이미지 등록 일시")
    record = relationship("MedicalRecord", back_populates="xray_images")
    uploader = relationship("User", back_populates="xray_images")


class AiAnalysisResult(Base):
    __tablename__ = "ai_analysis_results"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    record_id = Column(BigInteger, ForeignKey("medical_records.id", ondelete="CASCADE"), nullable=False, comment="진료 기록 id")
    is_pneumonia = Column(Boolean, nullable=False, comment="폐렴 진단 여부")
    confidence = Column(Numeric(5, 2), nullable=False, comment="AI 예측 신뢰도")
    heatmap_url = Column(String(255), nullable=False, comment="AI가 판별한 병변 표시 이미지 url")
    ai_model = Column(String(50), nullable=False, comment="AI 예측에 사용된 모델명 혹은 모델파일")
    created_at = Column(DateTime, nullable=False, server_default=func.now(), comment="AI 폐렴 예측 결과 생성일시")
    updated_at = Column(DateTime, onupdate=func.now(), comment="수정 일시")
    record = relationship("MedicalRecord", back_populates="ai_analysis_results")
