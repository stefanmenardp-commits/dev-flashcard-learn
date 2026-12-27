from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.models import Vocabulary
from backend.models.schemas import AnswerRequest, AnswerResponse, FlashcardResponse, StatsResponse
from backend.services.leitner_method import apply_answer, get_next_card, get_stats

router = APIRouter(
    prefix="/api/session_cart",
    tags=["Session"],
)


@router.get("/next", response_model=FlashcardResponse)
def next_flashcard(
    tag: str | None = Query(default=None, description="Filtrer par catégorie (optionnel)"),
    db: Session = Depends(get_db),
):
    """Retourne un mot à réviser aujourd'hui (tirage aléatoire pondéré)."""
    word = get_next_card(db, tag=tag)
    if not word:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucun mot à réviser aujourd'hui.",
        )

    return FlashcardResponse(
        id=word.id,
        lang_1_word=word.lang_1_word,
        lang_2_words=[t.lang_2_word for t in word.translations],
        tag=word.tag,
        detail=word.detail,
        level=word.level,
        last_reviewed=word.last_reviewed,
    )


@router.post("/{word_id}/answer", response_model=AnswerResponse)
def answer_flashcard(
    word_id: int,
    payload: AnswerRequest,
    db: Session = Depends(get_db),
):
    """Valide la réponse de l'utilisateur : +1 si correct, retour à 1 si faux."""
    word = db.query(Vocabulary).filter(Vocabulary.id == word_id).first()
    if not word:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mot introuvable (id={word_id}).",
        )

    updated = apply_answer(db, word, payload.is_correct)
    return AnswerResponse(
        id=updated.id,
        lang_1_word=updated.lang_1_word,
        new_level=updated.level,
        mastered=(updated.level >= 6),
        last_reviewed=updated.last_reviewed,
    )


@router.get("/stats", response_model=StatsResponse)
def session_stats(db: Session = Depends(get_db)):
    """Retourne la progression globale (nombre de mots par niveau et par catégorie)."""
    return get_stats(db)