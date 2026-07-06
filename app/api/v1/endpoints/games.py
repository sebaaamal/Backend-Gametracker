from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from app.core.database import get_db
from app.core.security import get_current_user
from app.crud.game import (
    get_user_games, get_user_game, create_user_game,
    update_user_game, delete_user_game, get_user_stats,
    get_game_notes, create_note, delete_note, get_game_by_rawg_id
)
from app.schemas.game import (
    UserGameCreate, UserGameUpdate, UserGameResponse,
    StatsResponse, GameNoteCreate, GameNoteResponse
)

router = APIRouter()


@router.get("", response_model=List[UserGameResponse])
def list_games(
    status: Optional[str] = Query(None, description="Filtrar por: playing, completed, wishlist"),
    search: Optional[str] = Query(None, description="Buscar por nombre"),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Listar juegos del usuario autenticado."""
    return get_user_games(db, str(current_user.id), status=status, search=search)


@router.get("/stats", response_model=StatsResponse)
def get_stats(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    """Estadisticas del usuario: totales, horas jugadas, rating promedio."""
    return get_user_stats(db, str(current_user.id))


@router.post("", response_model=UserGameResponse, status_code=status.HTTP_201_CREATED)
def add_game(
    game_data: UserGameCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Agregar juego a la biblioteca personal."""
    existing = get_game_by_rawg_id(db, game_data.rawg_game_id, str(current_user.id))
    if existing:
        raise HTTPException(status_code=400, detail="El juego ya esta en tu biblioteca")
    return create_user_game(db, game_data, str(current_user.id))


@router.get("/{game_id}", response_model=UserGameResponse)
def get_game(game_id: str, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    """Obtener detalle de un juego en la biblioteca."""
    game = get_user_game(db, game_id, str(current_user.id))
    if not game:
        raise HTTPException(status_code=404, detail="Juego no encontrado")
    return game


@router.put("/{game_id}", response_model=UserGameResponse)
def update_game(
    game_id: str,
    game_update: UserGameUpdate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Actualizar estado, rating o resena de un juego."""
    game = get_user_game(db, game_id, str(current_user.id))
    if not game:
        raise HTTPException(status_code=404, detail="Juego no encontrado")
    return update_user_game(db, game, game_update)


@router.delete("/{game_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_game(game_id: str, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    """Eliminar juego de la biblioteca."""
    game = get_user_game(db, game_id, str(current_user.id))
    if not game:
        raise HTTPException(status_code=404, detail="Juego no encontrado")
    delete_user_game(db, game)


# ─── Notas ───

@router.get("/{game_id}/notes", response_model=List[GameNoteResponse])
def list_notes(game_id: str, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    notes = get_game_notes(db, game_id, str(current_user.id))
    if notes is None:
        raise HTTPException(status_code=404, detail="Juego no encontrado")
    return notes


@router.post("/{game_id}/notes", response_model=GameNoteResponse, status_code=status.HTTP_201_CREATED)
def add_note(
    game_id: str,
    note_data: GameNoteCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    game = get_user_game(db, game_id, str(current_user.id))
    if not game:
        raise HTTPException(status_code=404, detail="Juego no encontrado")
    return create_note(db, note_data, game_id)


@router.delete("/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_note(note_id: str, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    note = delete_note(db, note_id, str(current_user.id))
    if not note:
        raise HTTPException(status_code=404, detail="Nota no encontrada")
