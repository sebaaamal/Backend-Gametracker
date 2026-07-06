from pydantic import BaseModel, field_validator
from typing import Optional, List
from datetime import datetime
from uuid import UUID


class GameNoteCreate(BaseModel):
    content: str


class GameNoteResponse(BaseModel):
    id: UUID
    content: str
    created_at: datetime

    class Config:
        from_attributes = True


class UserGameCreate(BaseModel):
    rawg_game_id: int
    game_name: str
    game_cover_url: Optional[str] = None
    status: str = "wishlist"
    user_rating: Optional[int] = None
    review: Optional[str] = None
    hours_played: Optional[int] = None

    @field_validator("status")
    @classmethod
    def status_must_be_valid(cls, v):
        if v not in ["playing", "completed", "wishlist"]:
            raise ValueError("status debe ser: playing, completed o wishlist")
        return v

    @field_validator("user_rating")
    @classmethod
    def rating_range(cls, v):
        if v is not None and not (1 <= v <= 10):
            raise ValueError("user_rating debe estar entre 1 y 10")
        return v


class UserGameUpdate(BaseModel):
    status: Optional[str] = None
    user_rating: Optional[int] = None
    review: Optional[str] = None
    hours_played: Optional[int] = None
    game_cover_url: Optional[str] = None

    @field_validator("status")
    @classmethod
    def status_must_be_valid(cls, v):
        if v is not None and v not in ["playing", "completed", "wishlist"]:
            raise ValueError("status debe ser: playing, completed o wishlist")
        return v


class UserGameResponse(BaseModel):
    id: UUID
    user_id: UUID
    rawg_game_id: int
    game_name: str
    game_cover_url: Optional[str]
    status: str
    user_rating: Optional[int]
    review: Optional[str]
    hours_played: Optional[int]
    added_at: datetime
    updated_at: datetime
    notes: List[GameNoteResponse] = []

    class Config:
        from_attributes = True


class StatsResponse(BaseModel):
    total_games: int
    playing: int
    completed: int
    wishlist: int
    total_hours: int
    average_rating: Optional[float]
