from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.models_sql import Vocabulary
from backend.models.schemas import WordResponse, AnswerRequest, AnswerResponse, StatsResponse
from backend.services.leitner_method import apply_answer, next_card, get_stats

# Création du routeur
router = APIRouter(
    # toutes les routes de ce fichier commenceront automatiquement par /api/session_cart
    prefix="/api/session_cart",
    # regroupe visuellement ces routes sous une section Session dans http://localhost:8000/docs
    tags=["Session"],
)

# Déclaration de la route GET et de la fonction pour retourner le prochain mot à afficher
    # @router.get("/word", ...) : expose l'endpoint GET /api/session_cart/next.
    # response_model=WordResponse : garantit que la réponse renvoyée respecte exactement la structure WordResponse de Pydantic
@router.get("/next", response_model=WordResponse)
    # tag = nom du paramètre avec pour type soit chaine de caractère OU 
def next_flashcard(
    # db: Session = Depends(get_db) : db = le nom du paramètre, Session = le type attendu (une session) et pour la valeur (Depends(get_db)) par défaut c'est FastAPI appelle get_db() pour fournir une session PostgreSQL prête à l'emploi, et la fermera automatiquement à la fin de la requête.
    db: Session = Depends(get_db),
):
    """Retourne un mot à réviser aujourd'hui (tirage aléatoire pondéré)."""
    word = next_card(db)
    if not word:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucun mot à réviser aujourd'hui.",
        )

    return WordResponse(
        id=word.id,
        lang_1_word=word.lang_1_word,
        # On indique dans une liste toutes les traductions du mot, en les récupérant dans la table translations
            # On fait la boucle "for t in word.translations", puis dans la boucle on récupère le mot traduit "lang_2_word"
        lang_2_word=[t.lang_2_word for t in word.translations],
        tag=word.tag,
        detail=word.detail,
        level=word.level,
        created_at=word.created_at,
        last_reviewed=word.last_reviewed,
    )

# Déclaration de la route POST et de la fonction pour vérifier la réponse ET modifie le classement du mot selon si c'est bon ou mauvais
    # @router.post("/{word_id}/answer", ...) : expose l'endpoint POST /api/session_cart/{word_id}/answer.
    # response_model=WordResponse : garantit que la réponse renvoyée respecte exactement la structure WordResponse de Pydantic
@router.post("/{word_id}/answer", response_model=AnswerResponse)
    # word_id = le nom du paramètre avec comme valeur int
    # payload = le nom du paramètre, correspond au retour du front end avec l'id ET si la réponse est correcte via booléen
    # Connexion à la db
def answer_flashcard(
    word_id: int,
    payload: AnswerRequest,
    db: Session = Depends(get_db),
):
    """Valide la réponse de l'utilisateur : +1 si correct, retour à 1 si faux."""
    # Récupération des informations dans la BDD du mot à trouver
    word = db.query(Vocabulary).filter(Vocabulary.id == word_id).first()
    # Si aucun retour de la requête SQL, alors le mot n'existe pas
    if not word:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mot introuvable (id={word_id}).",
        )

    # Appel de la fonction spécifique apply_answer, qui permet de modifier le level ET la date d'apparition SELON la réponse
    updated = apply_answer(db, word, payload.is_correct)

    # Retour de l'appel API
    return AnswerResponse(
        id=updated.id,
        lang_1_word=updated.lang_1_word,
        new_level=updated.level,
        last_reviewed=updated.last_reviewed,
    )

# Déclaration de la route GET et de la fonction pour afficher le nombre de mots par level et des mots déjà vu et à voir
    # @router.get("/stats", ...) : expose l'endpoint GET /api/session_cart/stats
    # response_model=StatsResponse : garantit que la réponse renvoyée respecte exactement la structure StatsResponse de Pydantic 
@router.get("/stats", response_model=StatsResponse)
def session_stats(db: Session = Depends(get_db)):
    """Retourne la progression globale (nombre de mots par niveau) et affichage des mots déjà vu et à voir."""
    # Appel de la fonction spécifique qui s'occupe de récupérer les différentes statistiques
    return get_stats(db)