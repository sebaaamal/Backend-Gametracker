import uuid
from sqlalchemy import Column, String, Integer, SmallInteger, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class UserGame(Base):
    __tablename__ = "user_games"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    rawg_game_id = Column(Integer, nullable=False)
    game_name = Column(String(255), nullable=False)
    game_cover_url = Column(Text, nullable=True)

    # Estado: "playing" | "completed" | "wishlist"
    status = Column(String(20), nullable=False, default="wishlist")
    user_rating = Column(SmallInteger, nullable=True)  # 1-10
    review = Column(Text, nullable=True)
    hours_played = Column(Integer, nullable=True)

    added_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relaciones
    user = relationship("User", back_populates="games")
    notes = relationship("GameNote", back_populates="game", cascade="all, delete-orphan")


class GameNote(Base):
    __tablename__ = "game_notes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_game_id = Column(UUID(as_uuid=True), ForeignKey("user_games.id", ondelete="CASCADE"), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    game = relationship("UserGame", back_populates="notes")
