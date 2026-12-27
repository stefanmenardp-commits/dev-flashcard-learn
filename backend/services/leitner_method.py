import random
from datetime import datetime, timezone
from sqlalchemy import func, or_
from sqlalchemy.orm import Session
from backend.core.database import get_db

from backend.models import Vocabulary

# Poids de tirage par niveau : plus le niveau est bas, plus le mot a de chances de sortir
LEVEL_WEIGHTS = {
    '1':16,
    '2':12,
    '3':10,
    '4':8,
    '5':6,
    
}

def next_card(db: Session = Depends(get_db)):
    """ Tire aléatoirement via pondération un mot éligible (< au lvl 6 + pas encore affiché aujourd'hui)"""
    # Récupération de la date du jour avec toutes les valeurs à 0
    today_start = datetime.now(timezone.utc).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    # Filtre pour récupérer toutes les lignes que l'on va pouvoir afficher
        # Mots qui ne doivent pas être de lvl 6 ou avoir déjà été affiché
    query = (
        db.query(Vocabulary)
            # Inférieur au level 6
        .filter(Vocabulary.level < 6
            # Date de dernier affichage vide OU inférieur à la journée actuelle
        or_(
            Vocabulary.last_reviewed.is_(None),
            Vocabulary.last_reviewed < today_start
        )
    )






def get_next_card(db: Session, tag: str | None = None) -> Vocabulary | None:
    """Tire aléatoirement un mot éligible (niveau < 6 et pas encore révisé aujourd'hui)."""
    today_start = datetime.now(timezone.utc).replace(
        hour=0, minute=0, second=0, microsecond=0
    )

    query = db.query(Vocabulary).filter(
        Vocabulary.level < 6,
        or_(
            Vocabulary.last_reviewed.is_(None),
            Vocabulary.last_reviewed < today_start,
        ),
    )

    # Récupération du résultat de la requête SQL sous forme de liste (query.all())
    eligible_words = query.all()
    # Si liste vide, alors aucun mot éligible a être affiché, retour None
    if not eligible_words:
        return None

    # Tirage aléatoire pondéré selon le niveau de chaque mot
    weights = [LEVEL_WEIGHTS.get(word.level, 1) for word in eligible_words]
    return random.choices(candidates, weights=weights, k=1)[0]


def apply_answer(db: Session, word: Vocabulary, is_correct: bool) -> Vocabulary:
    """Met à jour le niveau du mot (+1 si juste, retour à 1 si faux) et la date de révision."""
    if is_correct:
        word.level = min(word.level + 1, 6)  # 6 = appris / maîtrisé
    else:
        word.level = 1

    word.last_reviewed = datetime.now(timezone.utc)
    db.commit()
    db.refresh(word)
    return word


def get_stats(db: Session) -> dict:
    """Calcule la répartition des mots par niveau et par catégorie (tag)."""
    total = db.query(func.count(Vocabulary.id)).scalar() or 0

    by_level_rows = (
        db.query(Vocabulary.level, func.count(Vocabulary.id))
        .group_by(Vocabulary.level)
        .order_by(Vocabulary.level)
        .all()
    )
    by_level = {str(level): count for level, count in by_level_rows}

    by_tag_rows = (
        db.query(Vocabulary.tag, func.count(Vocabulary.id))
        .group_by(Vocabulary.tag)
        .order_by(Vocabulary.tag)
        .all()
    )
    by_tag = {tag: count for tag, count in by_tag_rows}

    return {
        "total_words": total,
        "by_level": by_level,
        "by_tag": by_tag,
    }