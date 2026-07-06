from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.game import UserGame, GameNote
from app.schemas.game import UserGameCreate, UserGameUpdate, GameNoteCreate
from uuid import UUID
from typing import Optional, List


def get_user_games(db: Session, user_id: str, status: Optional[str] = None, search: Optional[str] = None):
    query = db.query(UserGame).filter(UserGame.user_id == user_id)
    if status:
        query = query.filter(UserGame.status == status)
    if search:
        query = query.filter(UserGame.game_name.ilike(f"%{search}%"))
    return query.order_by(UserGame.added_at.desc()).all()


def get_user_game(db: Session, game_id: str, user_id: str):
    return db.query(UserGame).filter(
        UserGame.id == game_id,
        UserGame.user_id == user_id
    ).first()


def get_game_by_rawg_id(db: Session, rawg_game_id: int, user_id: str):
    return db.query(UserGame).filter(
        UserGame.rawg_game_id == rawg_game_id,
        UserGame.user_id == user_id
    ).first()


def create_user_game(db: Session, game_data: UserGameCreate, user_id: str) -> UserGame:
    db_game = UserGame(**game_data.model_dump(), user_id=user_id)
    db.add(db_game)
    db.commit()
    db.refresh(db_game)
    return db_game


def update_user_game(db: Session, game: UserGame, game_update: UserGameUpdate) -> UserGame:
    update_data = game_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(game, key, value)
    db.commit()
    db.refresh(game)
    return game


def delete_user_game(db: Session, game: UserGame):
    db.delete(game)
    db.commit()


def get_user_stats(db: Session, user_id: str) -> dict:
    games = db.query(UserGame).filter(UserGame.user_id == user_id).all()
    total = len(games)
    playing = sum(1 for g in games if g.status == "playing")
    completed = sum(1 for g in games if g.status == "completed")
    wishlist = sum(1 for g in games if g.status == "wishlist")
    total_hours = sum(g.hours_played or 0 for g in games)
    ratings = [g.user_rating for g in games if g.user_rating is not None]
    avg_rating = round(sum(ratings) / len(ratings), 1) if ratings else None
    return {
        "total_games": total,
        "playing": playing,
        "completed": completed,
        "wishlist": wishlist,
        "total_hours": total_hours,
        "average_rating": avg_rating
    }


# ─── Notas ───
def get_game_notes(db: Session, user_game_id: str, user_id: str):
    game = db.query(UserGame).filter(UserGame.id == user_game_id, UserGame.user_id == user_id).first()
    if not game:
        return None
    return db.query(GameNote).filter(GameNote.user_game_id == user_game_id).all()


def create_note(db: Session, note_data: GameNoteCreate, user_game_id: str) -> GameNote:
    note = GameNote(content=note_data.content, user_game_id=user_game_id)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


def delete_note(db: Session, note_id: str, user_id: str):
    note = db.query(GameNote).join(UserGame).filter(
        GameNote.id == note_id,
        UserGame.user_id == user_id
    ).first()
    if note:
        db.delete(note)
        db.commit()
    return note
