from fastapi import Depends
import random
from datetime import datetime, timezone, date
from sqlalchemy import func, or_
from sqlalchemy.orm import Session
from backend.core.database import get_db
from backend.core.models_sql import Vocabulary

# Poids de tirage par niveau : plus le niveau est bas, plus le mot a de chances de sortir
LEVEL_WEIGHTS = {
    '1':16,
    '2':12,
    '3':10,
    '4':8,
    '5':6,
    
}

# Fonction pour la partie "Choix du prochain mot à mémoriser"
def next_card(db: Session = Depends(get_db)):
    """ Tire aléatoirement via pondération un mot éligible (< au lvl 6 + pas encore affiché aujourd'hui)"""
    # Récupération de la date du jour avec toutes les valeurs à 0
    today_start = datetime.now(timezone.utc).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    # Filtre pour récupérer toutes les lignes que l'on va pouvoir afficher
        # Mots qui ne doivent pas être de lvl 6 ou avoir déjà été affiché
    eligible_words = (
        db.query(Vocabulary)
            
        .filter(
            # Inférieur au level 6
            Vocabulary.level < 6,
            # Date de dernier affichage vide OU inférieur à la journée actuelle
            or_(Vocabulary.last_reviewed.is_(None),
            Vocabulary.last_reviewed < today_start)
            )
        # Récupération du résultat de la requête SQL sous forme de liste (query.all())
        .all()
    )

    # Si liste vide, alors aucun mot éligible a être affiché, retour None
    if not eligible_words:
        return None

    # Tirage aléatoire pondéré selon le niveau de chaque mot
        # Compression de la création d'un tableau créé via une boucle for
            # weights = []
            # for word in eligible_words:
                # weights = LEVEL_WEIGHTS.get(word.level, 1)
    weights = [LEVEL_WEIGHTS.get(word.level, 1) for word in eligible_words]
    return random.choices(eligible_words, weights=weights, k=1)[0]

# Fonction pour tester la validité de la réponse ET augmenter le niveau de classement du mot
    # Recoit la session à la DB pour agir sur elle
    # Recoit la structure de la table SQL pour effectuer des modifications
    # Recoit un booléen, provenant du front end qui indique si réponse est VRAI ou FAUSSE
def apply_answer(db: Session, word: Vocabulary, is_correct: bool) -> Vocabulary:
    """Met à jour le niveau du mot (+1 si juste, retour à 1 si faux) et la date de révision."""
    # Si l'utilisateur connaissait le mot, alors on augmente le level
    if is_correct:
        word.level = word.level + 1 
    # Sinon on le repasse à 1
    else:
        word.level = 1

    # Création de la requête qui indique la date au moment de validation
    word.last_reviewed = datetime.now(timezone.utc)

    # Push de la modification dans la BDD postgre
    db.commit()
    db.refresh(word)

    return word

# Fonction pour récupérer le nombre de mots présent dans les niveaux
def get_stats(db: Session) -> dict:
    """Calcule la répartition des mots par niveau"""

    # Requête SQL pour récupérer le total des mots existants
    total_words = db.query(func.count(Vocabulary.id)).scalar()

    # Requête SQL pour récupérer le total des mots considérés comme appris (lvl 6)
    total_learned_words = (
        db.query(func.count(Vocabulary.id))
        .filter(Vocabulary.level == 6)
        # scalar renvoi uniquement la valeur brut (pas sous forme de liste)
        .scalar()
    )

    # Requête SQL pour obtenir le total de mots visionnés aujourd'hui
        # Variable avec la date du jour sous format DATE (yyyy-mm-dd)
    today = date.today()
    total_reviewed_today_words = (
        db.query(func.count(Vocabulary.id))
        .filter(func.date(Vocabulary.last_reviewed) == today)
        .scalar()
    )

    # Requête SQL pour obtenir le total de mots restants à visionner
    total_remaining_today_words = (
        db.query(func.count(Vocabulary.id))
        # Filtre pour écarter les lignes qui sont au level 6 ET qui ont une date de révision à None OU inférieur à aujourd'hui
        .filter(
            Vocabulary.level < 6,
            or_(func.date(Vocabulary.last_reviewed) < today,
            Vocabulary.last_reviewed.is_(None))
            )
        .scalar()
    )

    # Requête SQL pour récupérer le nombre de mots par level
    by_level_rows = (
        db.query(Vocabulary.level, func.count(Vocabulary.id))
        .group_by(Vocabulary.level)
        .order_by(Vocabulary.level)
        # .all utile pour afficher sous forme de liste car plusieurs résultats qui vont sortir 
        .all()
    )
    # Création dictionnaire
    by_level = {}
    # Boucle pour compléter le dictionnaire avec la réponse SQL sous forme de liste (liste de plusieurs dictionnaires)
    for level, count in by_level_rows:
        # Pour chaque key level du dictionnaire, on indique sa valeur qui est le count de la requête SQL
        by_level[str(level)] = count

    return {
        "total_words": total_words,
        "learned_words": total_learned_words,
        "reviewed_today": total_reviewed_today_words,
        "remaining_today": total_remaining_today_words,
        "by_level": by_level
    }