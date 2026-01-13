import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import Column, Integer, String, DateTime, Text
from datetime import datetime
from dotenv import load_dotenv

# Use absolute path for secrets.env
base_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(base_dir, "secrets.env"))

DATABASE_URL = os.getenv("DATABASE_URL")

# Fix for SQLAlchemy asyncpg and Neon SSL
if DATABASE_URL:
    if DATABASE_URL.startswith("postgresql://"):
        DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://", 1)
    
    # Remove query parameters that might confuse asyncpg
    if "?" in DATABASE_URL:
        DATABASE_URL = DATABASE_URL.split("?")[0]

engine = create_async_engine(
    DATABASE_URL, 
    connect_args={"ssl": True} if "neon.tech" in DATABASE_URL else {},
    echo=False
)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
Base = declarative_base()

class ChatLog(Base):
    __tablename__ = "chat_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    user_message = Column(Text)
    bot_response = Column(Text)
    selected_text = Column(Text, nullable=True)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def log_chat(user_msg, bot_resp, selected_txt=None):
    async with AsyncSessionLocal() as session:
        log = ChatLog(user_message=user_msg, bot_response=bot_resp, selected_text=selected_txt)
        session.add(log)
        await session.commit()
