from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_
from sqlalchemy.orm import Session, selectinload

from backend.core.database import get_db
from backend.models import Translation, Vocabulary
from backend.models.schemas import Tag, WordResponse, WordUpdate

router = APIRouter(
    prefix="/api/words",
    tags=["Words"],
)


def to_word_response(word: Vocabulary) -> WordResponse:
    """Convertit un objet SQLAlchemy Vocabulary en WordResponse."""
    return WordResponse(
        id=word.id,
        lang_1_word=word.lang_1_word,
        lang_2_word=[t.lang_2_word for t in word.translations],
        tag=word.tag,
        detail=word.detail,
        level=word.level,
        created_at=word.created_at,
        last_reviewed=word.last_reviewed,
    )


# 1. LISTER + RECHERCHER + FILTRER (tag, level)
@router.get("/", response_model=List[WordResponse])
def list_words(
    search: str | None = Query(default=None, description="Recherche sur le mot ou ses traductions"),
    tag: Tag | None = Query(default=None, description="Filtrer par catégorie"),
    level: int | None = Query(default=None, ge=1, le=6, description="Filtrer par niveau (1 à 6)"),
    db: Session = Depends(get_db),
):
    query = db.query(Vocabulary).options(selectinload(Vocabulary.translations))

    if search:
        pattern = f"%{search.strip()}%"
        # outerjoin pour chercher aussi dans les traductions, distinct() pour éviter les doublons
        query = query.outerjoin(Translation).filter(
            or_(
                Vocabulary.lang_1_word.ilike(pattern),
                Translation.lang_2_word.ilike(pattern),
            )
        ).distinct()

    if tag is not None:
        query = query.filter(Vocabulary.tag == tag.value)

    if level is not None:
        query = query.filter(Vocabulary.level == level)

    words = query.order_by(Vocabulary.lang_1_word.asc()).all()
    return [to_word_response(w) for w in words]


# 2. RÉCUPÉRER UN SEUL MOT PAR ID
@router.get("/{word_id}", response_model=WordResponse)
def get_word(word_id: int, db: Session = Depends(get_db)):
    word = (
        db.query(Vocabulary)
        .options(selectinload(Vocabulary.translations))
        .filter(Vocabulary.id == word_id)
        .first()
    )
    if not word:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mot introuvable.",
        )
    return to_word_response(word)


# 3. MODIFIER UN MOT (tous les champs possibles)
@router.put("/{word_id}", response_model=WordResponse)
def update_word(word_id: int, payload: WordUpdate, db: Session = Depends(get_db)):
    word = (
        db.query(Vocabulary)
        .options(selectinload(Vocabulary.translations))
        .filter(Vocabulary.id == word_id)
        .first()
    )
    if not word:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mot introuvable.",
        )

    # Modifier le mot anglais (avec vérification de doublon insensible à la casse)
    if payload.lang_1_word is not None:
        new_en = payload.lang_1_word.strip()
        if not new_en:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Le mot ne peut pas être vide.",
            )
        duplicate = (
            db.query(Vocabulary)
            .filter(
                func.lower(Vocabulary.lang_1_word) == new_en.lower(),
                Vocabulary.id != word_id,
            )
            .first()
        )
        if duplicate:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Le mot '{new_en}' existe déjà.",
            )
        word.lang_1_word = new_en

    # Modifier les traductions (remplacement complet grâce à cascade="all, delete-orphan")
    if payload.lang_2_word is not None:
        cleaned_translations = [t.strip() for t in payload.lang_2_word if t and t.strip()]
        if not cleaned_translations:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Au moins une traduction valide est requise.",
            )
        word.translations = [Translation(lang_2_word=t) for t in cleaned_translations]

    if payload.tag is not None:
        word.tag = payload.tag.value

    if "detail" in payload.model_fields_set:
        word.detail = payload.detail.strip() if payload.detail else None

    if payload.level is not None:
        word.level = payload.level

    db.commit()
    db.refresh(word)
    return to_word_response(word)


# 4. SUPPRIMER UN MOT
@router.delete("/{word_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_word(word_id: int, db: Session = Depends(get_db)):
    word = db.query(Vocabulary).filter(Vocabulary.id == word_id).first()
    if not word:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mot introuvable.",
        )
    db.delete(word)
    db.commit()
    return None


# 5. RÉINITIALISER UN MOT AU NIVEAU 1
@router.post("/{word_id}/reset", response_model=WordResponse)
def reset_word(word_id: int, db: Session = Depends(get_db)):
    word = (
        db.query(Vocabulary)
        .options(selectinload(Vocabulary.translations))
        .filter(Vocabulary.id == word_id)
        .first()
    )
    if not word:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mot introuvable.",
        )
    word.level = 1
    word.last_reviewed = None
    db.commit()
    db.refresh(word)
    return to_word_response(word)