from datetime import datetime
import os

import pytz
from dotenv import load_dotenv
from sqlalchemy import Column, DateTime, Integer, Text, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///chat_logs.db")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

IST = pytz.timezone("Asia/Kolkata")


def current_ist_time():
    return datetime.now(IST)


class ChatLog(Base):
    __tablename__ = "chat_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    user_msg = Column(Text)
    ai_msg = Column(Text)
    timestamp = Column(DateTime, default=current_ist_time)
