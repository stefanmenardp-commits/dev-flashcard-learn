# La class Field permet d'indiquer des règles de validation (obligatoire, optionnel, etc.)
from pydantic import BaseModel, Field
from typing import List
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

# 1. Le modèle de base commun (manque juste les id lang_1 et lang_2, la date de creation et la date dernière apparition)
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

# 2. Modèle pour la création d'un mot (hérite de tout WordBase, rien à répéter)
    # Héritage du modèle de base, on reprend tous les champs
    # Contrôle le contenu des champs saisies lors de la création d'un mot
class WordCreate(WordBase):
    pass

# 3. Modèle de réponse standard (ajoute id, la date de création et la date)
    # Contrôleur de la sortie, formate et garantie ce qui en sort
    # On affiche tous les champs en sortie (petit projet, pas besoin de segmenter le contenu de la sortie)
class WordResponse(WordBase):
    id: int
    created_at: datetime | None = None
    last_reviewed: datetime | None = None

    model_config = {"from_attributes": True}

# 4. Modèle pour la modification d'un mot (tout optionnel, car modification possible que d'un champ par exemple)
    # Pas d'héritage, car règle de validation différente
    # Contrôle le contenu des champs saisies lors de la modification du champ d'un mot
class WordUpdate(BaseModel):
    lang_1_word: str | None = Field(default=None, min_length=1, examples=["apple"])
    lang_2_word: List[str] | None = Field(default=None, min_length=1, examples=[["pomme", "fruit"]])
    tag: Tag | None = None
    detail: str | None = None
    level: int | None = Field(default=None, ge=1, le=6)