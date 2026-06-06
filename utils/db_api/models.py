from sqlalchemy import (Column, Integer, String, DateTime, BigInteger, ForeignKey, Boolean, Float, Text, Constraint)

from utils.db_api.database import db


class User(db.Model):
    __tablename__ = "users"
    id = Column(Integer, autoincrement=True, primary_key=True, unique=True)
    telegram_id = Column(BigInteger, unique=True)
    full_name = Column(String(length=100))
    created = Column(DateTime(True), onupdate=db.func.now())


class Transaction(db.Model):
    __tablename__ = "transactions"
    id = Column(Integer, autoincrement=True, primary_key=True, unique=True)
    user_id = Column(ForeignKey('users.telegram_id', ondelete="CASCADE"), nullable=False)
    transaction_type = Column(String(length=100))
    delta = Column(Float, nullable=False)
    currency = Column(String(length=10))
    order_id = Column(Text, nullable=False, unique=True)
    timestamp = Column(DateTime(True), onupdate=db.func.now())


class PrankId(db.Model):
    __tablename__ = "pranksids"
    id = Column(Integer, autoincrement=True, primary_key=True, unique=True)
    prank_name = Column(String(length=100))
    file_id = Column(String(length=200))
    audio_id = Column(String(length=100), unique=True)


class PromoCode(db.Model):
    __tablename__ = "promocodes"
    id = Column(Integer, autoincrement=True, primary_key=True, unique=True)
    code = Column(String(length=100), unique=True)
    used = Column(Boolean, default=False)


class Prank(db.Model):
    __tablename__ = "pranks"
    id = Column(Integer, autoincrement=True, primary_key=True, unique=True)
    user_id = Column(ForeignKey('users.telegram_id', ondelete="CASCADE"), nullable=False)
    prank_name = Column(String(length=100))
    audio_id = Column(String(length=100))
    phone_number = Column(String(length=100))
    call_id = Column(String(length=100), nullable=True)
    success = Column(Boolean, default=False)
    timestamp = Column(DateTime(True), onupdate=db.func.now())


class Referral(db.Model):
    __tablename__ = "referrals"
    id = Column(BigInteger, autoincrement=True, primary_key=True, unique=True)
    referrer_id = Column(ForeignKey("users.telegram_id", ondelete="CASCADE"), nullable=True)
    timestamp = Column(DateTime(True), onupdate=db.func.now())


class Constants(db.Model):
    __tablename__ = "constants"
    id = Column(BigInteger, autoincrement=True, primary_key=True, unique=True)
    key = Column(String(length=100), unique=True)
    value = Column(Boolean)
