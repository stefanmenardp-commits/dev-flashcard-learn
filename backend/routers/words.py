from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_
from sqlalchemy.orm import Session, selectinload

from backend.core.database import get_db
from backend.core.models_sql import Translation, Vocabulary
from backend.models.schemas import Tag, WordResponse, WordUpdate

# Création du routeur
router = APIRouter(
    # toutes les routes de ce fichier commenceront automatiquement par /api/words
    prefix="/api/words",
    # regroupe visuellement ces routes sous une section Words dans http://localhost:8000/docs
    tags=["Words"],
)

# Fonction pour afficher les réponses des différentes fonctionnalités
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


# Déclaration de la route GET et de la fonction pour récupérer tous les tags existants (pour pouvoir filtrer dessus sur l'application)
@router.get("/tags", response_model=list[str])
def get_existing_tags(db: Session = Depends(get_db)):
    rows = (
        db.query(Vocabulary.tag)
        .filter(Vocabulary.tag.isnot(None), Vocabulary.tag != "")
        .distinct()
        .order_by(Vocabulary.tag.asc())
        .all()
    )
    return [row[0] for row in rows]

# Déclaration de la route GET et de la fonction pour mener le listing, la recherche textuel et le filtre (par tag et level)
    # @router.get("/", ...) : expose l'endpoint GET /api/words/
    # response_model=List[WordResponse] : garantit que la réponse renvoyée respecte exactement la structure WordResponse de Pydantic
        # Model sous format liste, car affichage de tous les mots que l'on recherche 
# 1. LISTER + RECHERCHER + FILTRER (tag, level)
@router.get("/", response_model=List[WordResponse])
    # Paramètre qui attend la valeur d'un mot recherché
    # Paramètre qui attend un tag sélectionné
    # Paramètre qui attend un level sélectionné
    # Connexion à la db PostGre
def list_words(
    search: str | None = Query(default=None, description="Recherche sur le mot ou ses traductions"),
    tag: Tag | None = Query(default=None, description="Filtrer par catégorie"),
    level: int | None = Query(default=None, ge=1, le=6, description="Filtrer par niveau (1 à 6)"),
    db: Session = Depends(get_db),
):
    # Permet de charger à l'avance les relations avec une autre table, plus performant (Les traductions lié au mot d'origine)
    query = db.query(Vocabulary).options(selectinload(Vocabulary.translations))

    # Si une valeur dans le paramètre de recherche de mot
    if search:
        # Suppression des espaces au début à la fin sur le mot indiqué dans la recherche
        pattern = f"%{search.strip()}%"
        # outerjoin pour chercher aussi dans les traductions, distinct() pour éviter les doublons
        query = query.outerjoin(Translation).filter(
            or_(
                Vocabulary.lang_1_word.ilike(pattern),
                Translation.lang_2_word.ilike(pattern),
            )
        ).distinct()

    # Si une valeur dans le paramètre tag
    if tag is not None:
        # Affiche uniquement les lignes avec le tag souhaité
        query = query.filter(Vocabulary.tag == tag.value)

    # Si une valeur dans le paramètre level
    if level is not None:
        query = query.filter(Vocabulary.level == level)

    # On affiche le résultat de la requête SQL final avec un trie ascendant et avec une sortie sous format de liste
    words = query.order_by(Vocabulary.lang_1_word.asc()).all()
    # Return qui envoi le message en sortie avec la fonction qui reprend le schèma de validation, pour chaque ligne de la requête SQL
    return [to_word_response(w) for w in words]


# 2. RÉCUPÉRER UN SEUL MOT PAR ID - Pour afficher le contenu spécifique d'un mot (peut etre utile aussi pour pré remplir le formulaire de modification)
@router.get("/{word_id}", response_model=WordResponse)
def get_word(word_id: int, db: Session = Depends(get_db)):
    word = (
        db.query(Vocabulary)
        .options(selectinload(Vocabulary.translations))
        .filter(Vocabulary.id == word_id)
        # .first car on veut afficher sous un format de liste, car plusieurs valeurs (scalar, qu'une valeur)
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
    # Paramètre word_id pour la récupération des valeurs du mot que l'utilisateur souhaite modifier (envoi via le front)
    # Saisie des valeurs des champs que l'utilisateur souhaite changer (via le modèle de validation pour la saisie)
    # Connexion à la DB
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

    # Modifier le mot de la langue à apprendre (avec vérification de doublon insensible à la casse)
        # Si dans le modèle de saisie, lang_1_word avec une valeur ALORS on fait un contrôle de doublon PUIS remplacement de la valeur dans le SQL
    if payload.lang_1_word is not None:
        new_lang_1_word = payload.lang_1_word.strip()
        if not new_lang_1_word:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Le mot ne peut pas être vide.",
            )
        duplicate = (
            db.query(Vocabulary)
            .filter(
                func.lower(Vocabulary.lang_1_word) == new_lang_1_word.lower(),
                Vocabulary.id != word_id,
            )
            .first()
        )
        if duplicate:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Le mot '{new_lang_1_word}' existe déjà.",
            )
        # Changement de la valeur dans le SQL
        word.lang_1_word = new_lang_1_word

    # Modifier les traductions (remplacement complet grâce à cascade="all, delete-orphan")
    if payload.lang_2_word is not None:
        # Contraction d'un bloc for et if for t in payload.lang_2_word: if t and t.strip(): append(t.strip)
            # En résumé : On rempli la liste cleaned_translations avec des mots traduits existants OU pas qu'avec des espaces 
        cleaned_translations = [t.strip() for t in payload.lang_2_word if t and t.strip()]
        if not cleaned_translations:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Au moins une traduction valide est requise.",
            )
        # Changement de la valeur dans le SQL
        word.translations = [Translation(lang_2_word=t) for t in cleaned_translations]

    if payload.tag is not None:
        # Changement de la valeur dans le SQL
        word.tag = payload.tag.value

    if "detail" in payload.model_fields_set:
        # Contraction du if, si detail.strip() n'est pas vide ou None, alors on intègre la valeur detail SINON None
            # Changement de la valeur dans le SQL
        word.detail = payload.detail.strip() if payload.detail else None

    if payload.level is not None:
        # Changement de la valeur dans le SQL
        word.level = payload.level

    # Exécution des changements de valeur dans la DB PostGre
    db.commit()
    db.refresh(word)
    
    return to_word_response(word)


# 4. SUPPRIMER UN MOT
@router.delete("/{word_id}", status_code=status.HTTP_204_NO_CONTENT)
    # Récupération de l'id du mot que l'utilisateur souhaite supprimer (envoyé par le front via clique bouton supprimer)
    # Connexion à la DB
def delete_word(word_id: int, db: Session = Depends(get_db)):
    # Récupération du mot à supprimer
    word = db.query(Vocabulary).filter(Vocabulary.id == word_id).first()
    if not word:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mot introuvable.",
        )
    # Exécution de l'action de suppression dans la DB
    db.delete(word)
    db.commit()
    return None