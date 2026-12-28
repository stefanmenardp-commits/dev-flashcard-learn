# Packages utilisés

# APIRouter : permet de regrouper des routes liées dans un fichier séparé (au lieu de tout mettre dans main.py).
# Depends : outil d'injection de dépendances de FastAPI (utilisé ici pour ouvrir/fermer automatiquement la connexion à la base de données).
# HTTPException : permet d'arrêter la fonction et de renvoyer proprement une erreur HTTP au client (ex. 409 ou 400).
# status : contient des constantes lisibles pour les codes HTTP (HTTP_201_CREATED, HTTP_409_CONFLICT, etc.).
# File : 
# Upload file :
# func : donne accès aux fonctions SQL natives dans SQLAlchemy (ici func.lower() pour mettre en minuscules côté PostgreSQL).
# Session : le type Python représentant une session de travail avec la base de données.
# Imports locaux : get_db (connexion BDD), Translation et Vocabulary (tes tables SQLAlchemy), WordCreate et WordResponse (tes schémas Pydantic).
    # parse_vocabulary_file (script pour mener le parsing du fichier importé)

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.models_sql import Translation, Vocabulary
from backend.models.schemas import WordCreate, WordResponse
from backend.services.file_parser import parse_vocabulary_file, make_key

# Création du routeur
router = APIRouter(
    # toutes les routes de ce fichier commenceront automatiquement par /api/import
    prefix="/api/import",
    # regroupe visuellement ces routes sous une section Import dans http://localhost:8000/docs
    tags=["Import"],
)

# Déclaration de la route POST et de la fonction pour ajouter seulement un mot via l'application
    # @router.post("/word", ...) : expose l'endpoint POST /api/import/word.
    # response_model=WordResponse : garantit que la réponse renvoyée respecte exactement la structure WordResponse de Pydantic
    # status_code=status.HTTP_201_CREATED : renvoie le code HTTP 201 Created quand la création réussit (standard REST).
@router.post("/word", response_model=WordResponse, status_code=status.HTTP_201_CREATED)
    # payload: WordCreate : payload = le nom du paramètre, WordCreate = le type attendu (le modèle Pydantic à respecter)
    # db: Session = Depends(get_db) : db = le nom du paramètre, Session = le type attendu (une session) et pour la valeur (Depends(get_db)) par défaut c'est FastAPI appelle get_db() pour fournir une session PostgreSQL prête à l'emploi, et la fermera automatiquement à la fin de la requête.
def add_single_word(payload: WordCreate, db: Session = Depends(get_db)):
    # 1. Nettoyage de la saisie - Suppression des espaces inutiles au début et à la fin
    lang_1_word = payload.lang_1_word.strip()

    # 2. Vérifier si le mot existe à ajouter existe déjà (insensible à la casse : "Apple" == "apple") - Vérification des doublons
        # existing = () : Création d'une condition à tester
        # db.query(Vocabulary) : prépare un SELECT sur la table vocabulary.
        # .filter(func.lower(Vocabulary.en_version) == en_word.lower()) : (WHERE en SQL) compare le mot en minuscules côté base et côté Python, pour que "Apple" et "apple" soient considérés comme identiques.
        # .first() : récupère le premier résultat trouvé, ou None s'il n'existe pas. (Limit 1 en SQL)
    existing = (
        db.query(Vocabulary)
        .filter(func.lower(Vocabulary.lang_1_word) == lang_1_word.lower())
        .first()
    )
    # Si existing n'est pas None, on lève une HTTPException 409 Conflict : l'exécution s'arrête immédiatement et l'API renvoie le message JSON d'erreur.
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Le mot '{lang_1_word}' existe déjà en base.",
        )

    # 3. Créer le mot principal dans la langue d'apprentissage
        # Création d'une entité à ajouter dans la BDD
    new_word = Vocabulary(
        lang_1_word=lang_1_word,
        # utilisation d'une condition ternaire pour la condition "payload.tag.value if payload.tag is not None else None"
        # si payload.tag contient une valeur, on prend payload.tag.value SINON, on met None (AVANT)
        tag=payload.tag.value,
        # On ajoute le détail sur le mot de vocabulaire
        detail=payload.detail,
        # On ajoute le level souhaité pour le classement du mot (C'est 1 par défaut si on ne le rentre pas)
        level=payload.level,
    )
        # db.add(new_word) : prépare l'insertion dans la session.
    db.add(new_word)
        # db.flush() : envoie la requête INSERT à PostgreSQL sans valider définitivement la transaction. C'est indispensable ici pour que PostgreSQL génère et nous renvoie new_word.id, dont on a besoin juste après pour créer les traductions.
    db.flush() 

    # 4. Ajouter la traduction native du mot d'apprentissage dans une liste et dans la BDD Posgre (en évitant les chaînes vides / doublons)
        # On parcourt la liste des traductions envoyées (payload.lang_2_word).
    cleaned_translations = []
    for trad in payload.lang_2_word:
        # Pour chaque traduction trad, on enlève les espaces avec .strip().
        t = trad.strip()
        # La condition if t and t.lower() not in [...] ignore les chaînes vides ("", "   ") et les doublons dans la même requête (ex. ["pomme", "Pomme"]).
        if t and t.lower() not in [c.lower() for c in cleaned_translations]:
            # Chaque traduction valide est ajoutée dans la session SQLAlchemy, liée au mot grâce à vocabulary_id=new_word.id.
            db.add(Translation(vocabulary_id=new_word.id, lang_2_word=t))
            cleaned_translations.append(t)

    # Si après nettoyage il ne reste aucune traduction valide (if not cleaned_translations), db.rollback() annule l'insertion du mot principal faite lors du flush() et renvoie une erreur 400 Bad Request.
    if not cleaned_translations:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Au moins une traduction native valide est requise.",
        )

    # 5. Sauvegarder définitivement
        # db.commit() : sauvegarde définitivement le mot et ses traductions dans PostgreSQL.
        # db.refresh(new_word) : recharge l'objet new_word depuis la base pour avoir les valeurs à jour.
    db.commit()
    db.refresh(new_word)

    # return WordResponse(...) : renvoie le mot créé au format JSON au client.
    return WordResponse(
        id=new_word.id,
        lang_1_word=new_word.lang_1_word,
        lang_2_word=cleaned_translations,
        tag=new_word.tag,
        detail=new_word.detail,
        level=new_word.level,
        created_at=new_word.created_at,
        last_reviewed=new_word.last_reviewed,
    )

# Déclaration de la route POST pour l'import de donnée via fichier (.csv ou .xlsx)
# async def : nécessaire car la lecture du fichier uploadé (await file.read()) est asynchrone.
@router.post("/file", status_code=status.HTTP_201_CREATED)
    # Récupération du fichier envoyé par l'utilisateur
    # Connexion à la DB
async def import_words_from_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    # 1. Vérifier qu'un fichier a bien été envoyé
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Aucun fichier fourni.",
        )

    # 2. Lire le contenu binaire du fichier et le passer au service file_parser
    content = await file.read()

    try:
        rows = parse_vocabulary_file(file.filename, content)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )

    # 3. Charger en mémoire toutes les paires (mot, traductions) déjà en base
    existing_words = db.query(Vocabulary).all()
    seen_keys = {
        make_key(w.lang_1_word, [t.lang_2_word for t in w.translations])
        for w in existing_words
    }

    added = 0
    skipped = []

    for row in rows:
        key = make_key(row["lang_1_word"], row["lang_2_word"])
        if key in seen_keys:
            skipped.append({
                "line": row["line"],
                "word": row["lang_1_word"],
                "reason": "Déjà présent",
            })
            continue

        new_word = Vocabulary(
            lang_1_word=row["lang_1_word"],
            tag=row["tag"],
            detail=row["detail"],
            level=row["level"],
        )
        new_word.translations = [Translation(lang_2_word=t) for t in row["lang_2_word"]]
        db.add(new_word)
        seen_keys.add(key)  # <-- évite les doublons à l'intérieur du même CSV
        added += 1

    # 4. Sauvegarder tout d'un coup en base
    db.commit()

    return {
        "added": added,
        "skipped_count": len(skipped),
        "skipped": skipped,
    }