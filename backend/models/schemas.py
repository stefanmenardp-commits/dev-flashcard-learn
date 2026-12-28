# La class Field permet d'indiquer des règles de validation (obligatoire, optionnel, etc.)
from pydantic import BaseModel, Field
from typing import List, Dict
from enum import Enum
from datetime import datetime

# Vu le projet :
    # Possibilité de créer un modèle de contrôle commun avec la majorité des champs
    # Puis héritage du modèle commun ET ajout si besoin de champ supplémentaire à contrôler

# 0. Class qui permet de créer une liste à respecter pour le champ Tag
    # le paramètre str : indique le contenu du tag doit agir comme une chaine de caractère
    # le paramètre Enum : créé une liste de valeurs autorisées
class Tag(str, Enum):
    NOM = "Nom"
    ADJECTIF = "Adjectif"
    ADVERBE = "Adverbe"
    VERBE = "Verbe"
    EXPRESSION = "Expression"
    MOT_GRAMATICAL = "Mot grammatical"

# MODELES DE SAISIE (ENTREE)
# Le modèle de base commun (manque juste les id lang_1 et lang_2, la date de creation et la date dernière apparition)
    # Ce que doit remplir l'utilisateur
    # Vérifie ce qui rentre dans l'API lors des saisie
class WordBase(BaseModel):
    # (Présence obligatoire - via les ...)) Doit être de type chaine de caractère (str) et dans les règles de validation Field. ... = obligatoire sans valeur par défaut, min_length = attends au moins une valeur, examples = affichage dans la doc d'un exemple de ce qui est attendu
    lang_1_word: str = Field(..., min_length=1, examples=["apple"])
    # (Présence obligatoire - via les ...)
    lang_2_word: List[str] = Field(..., min_length=1, examples=[["pomme"]])
    # (Présence obligatoire - via les ...) Doit correspondre à une valeur dans la liste établie Tag ET est obligatoirement remplie
    tag: Tag = Field(..., examples=["Adjectif"])
    # (champ optionnel - via |) Detail est une chaine de caractère OU vide ET si none ALORS on intègre la valeur NONE
    detail: str | None = None
    # (Champ optionnel - via default) level doit être un integer, avec par défaut 1 si pas présent dans la saisie, si saisie, doit être en 1 et 6
    level: int = Field(default=1, ge=1, le=6, examples=[1])

# Modèle pour la création d'un mot (hérite de tout WordBase, rien à répéter)
    # Héritage du modèle de base, on reprend tous les champs
    # Contrôle le contenu des champs saisies lors de la création d'un mot
class WordCreate(WordBase):
    pass

# Modèle pour la modification d'un mot (tout optionnel, car modification possible que d'un champ par exemple)
    # Pas d'héritage, car règle de validation différente
    # Contrôle le contenu des champs saisies lors de la modification du champ d'un mot
class WordUpdate(BaseModel):
    lang_1_word: str | None = Field(default=None, min_length=1, examples=["apple"])
    lang_2_word: List[str] | None = Field(default=None, min_length=1, examples=[["pomme", "fruit"]])
    tag: Tag | None = None
    detail: str | None = None
    level: int | None = Field(default=None, ge=1, le=6)

# Modèle pour recevoir les informations du frontend sur l'identification du mot a apprendre et si la réponse est vrai ou fausse (l'utilisateur clique sur un bouton pour indiquer s'il le connaissait)
    # Pas d'héritage, car saisie minime et différente
class AnswerRequest(BaseModel):
     word_id: int
     is_correct: bool


# MODELE DE REPONSE (SORTIE)

# Modèle de réponse standard avec tous les champs (ajoute id, la date de création et la date)
    # Contrôleur de la sortie, formate et garantie ce qui en sort
    # On affiche tous les champs en sortie (petit projet, pas besoin de segmenter le contenu de la sortie)
class WordResponse(WordBase):
    id: int
    created_at: datetime | None = None
    last_reviewed: datetime | None = None

    model_config = {"from_attributes": True}

# Modèle de réponse spécifique pour la réponse à une carte
    # Contrôleur de la sortie, formate et garantie ce qui en sort
    # On affiche uniquement les champs en rapport avec la réponse et les changements sur le mot (level + date d'apparition)
class AnswerResponse(BaseModel):
        id: int
        # (Présence obligatoire - via les ...)) Doit être de type chaine de caractère (str) et dans les règles de validation Field. ... = obligatoire sans valeur par défaut, min_length = attends au moins une valeur, examples = affichage dans la doc d'un exemple de ce qui est attendu
        lang_1_word: str = Field(..., min_length=1, examples=["apple"])
        # (Champ optionnel) Doit être de type int OU vide. Si pas indiqué, valeur None
        new_level: int | None = Field(default=None, ge=1, le=6)
        last_reviewed: datetime | None = None

# Modèle de réponse spécifique pour l'affichage des statistiques, des nombres par level
    # Contrôleur de la sortie, formate et garantie ce qui en sort
    # On affiche uniquement les champs pour les stats, utile à l'utilisateur pour voir ou il en est
class StatsResponse(BaseModel):
     # (Obligatoire) On attend un int, pour obtenir le nombre de mots totaux
     total_words: int
     # (Obligatoire) On attend un int, pour obtenir le nombre de mots appris, au lvl 6
     learned_words: int
     # (Obligatoire) On attend un int, pour obtenir le nombre de mots vus aujourd'hui
     reviewed_today: int
     # (Obligatoire) On attend un int, pour obtenir le nombre de mots restant à réviser aujourd'hui
     remaining_today: int
     # (Obligatoire) On attend un diction avec int (level) et int (nombre de mots par level)
     by_level: Dict[int, int]


