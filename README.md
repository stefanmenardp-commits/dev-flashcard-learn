# Documentation de l'application Flashcard pour l'apprentissage d'anglais

Ce projet provient d'un besoin personnel de s'améliorer en anglais. Avec le souhait de mettre en place des exercices d'appretnissage au quotidien, pour mémoriser du vocabulaire en anglais. Il existait des applications du genre, mais payantes avec un surplus de fonctionnalités dont je n'avais pas réellement besoin.

L'objectif était également de suivre les avancées de mon domaine dans la Data Analyse en 2026, qui est de réaliser du Generative Data Apps. Ce qui correspond à créer des applications venant répondre à un besoin en particulier, effectuer du sur mesure, tout cela à l'aide de l'IA Générative. Dans le domaine de la Data, ça a pour but de remplacer des dashboard BI traditionnel (Looker, PowerBI, Tableau), par des applications sur mesures, dynamiques et hébergées hors ces plateformes.

# Besoins

Le besoin est simpliste, une application avec :
- des imports flexibles et illimités de vocabulaire
- une méthode de flashcard simple et efficace, sans fonctionnalité superflus
- une liberté d'utilisation, pas de pression mise sur l'utilisateur

# Fonctionnalités

Les fonctionnalités se segmentent en plusieurs parties, de l'import au suivi de la progression. Voici la liste des fonctionnalités globales : 

- Importation du vocabulaire
- Apprentissage
- Suivi de la progression
- Visualiser et modifier le vocabulaire

## Importation

Concernant l'importation de données, elle est présente sous 2 formes :
- En masse - importation d'un fichier Excel ou Spreadsheet contenant le vocabulaire, avec les en-têtes attendues (word_en, words_fr, tag)
- Individuelle - importation à l'aide d'un formulaire sur l'application pour ajouter un nouveau vocabulaire 

## Apprentissage

L'apprentissage se représente sous une forme de **session libre**, sans contrainte d'utilisation et de mots limités à deviner.

La méthode de flashcard reprend le fonctionnement commun, avec :
- Affichage d'une carte avec le mot en Anglais
    - Possibilité d'écouter la prononciation du mot
- Réflexion de l'utilisateur réfléchit
- Affichage de la traduction
- Validation de la connaissance du mot par l'utilisateur via bouton

A propos du classement des mots, reprise en partie de la méthode Leitner :
- 5 niveaux possibles
    - Niveau 1 par défaut
    - Si atteint le niveau 6, alors le mot est validé pour de bon et ne retombe plus
- Si le mot est bien traduit -> Le mot se classe au niveau supérieur (+1)
- A l'inverse, si mal traduit -> Le mot retourne au niveau 1

Enfin, pour la règle d'affichage des mots : 
- Sélection aléatoire, en utilisant de la pondération par niveau
    - Les mots classés au niveau les plus bas tombent plus souvent
- Par session quotidienne, un mot ne peut apparaitre qu'une seule fois

## Suivi de la progression

La suivi de la progression est uniquement présent avec la présence du nombre de mots par niveau de classement.

## Visualiser et modifier vocabulaire

Pour apporter une flexibilité, il est possible de visualiser, filtrer et rechercher des mots dans tout le vocabulaire existant. De plus, la modification est possible sur le contenu, la suppression ou la rénitialisation du classement du mot dans les 5 niveaux.

# Architecture BDD

En suivant les fonctionnalités souhaitées, l'architecture n'est pas complexe, voici le diagramme entité relation (Entity Relationship Diagram : ERD) :

Cardinalités numériques pour les liaisons entre entité : 

- 1 à 1 : 1 — 1
- 1 à plusieurs : 1 — 1..*
- 0 à plusieurs : 1 — 0..*
- 0 ou 1 : 0..1
- Plusieurs à plusieurs : 0..* — 0..* (ou 1..* — 1..* si la participation est obligatoire)

# Stack technique

L'objectif était de pratiquer le SGBD PostGre, ainsi que mettre en place un environnement API pour suivre ce qui se fait dans les solutions modernes Python.

- Python : Langage de programmation
- PostGreSQL : SGBD/BDD/Stockage (Backend)
- Fast API : Articulation de l'APP, appel des fonctionnalités via appel API (Backend)
- HTML / tailwind css : Interface graphique de l'application (Frontend)

# Arborescence du projet

```text
flashcard-app/
│
├── .env                        # Variables secrètes (mot de passe BDD, URL...) - NE PAS PUSH sur Git
├── .gitignore                  # Fichiers à ignorer par Git (.env, __pycache__, venv...)
├── .dockerignore               # Fichiers à ignorer par Docker lors des builds (.env, __pycache__, venv...)
├── docker-compose.yml          # Orchestration : PostgreSQL + FastAPI
├── Dockerfile                  # Recette pour construire l'image Python/FastAPI
├── requirements.txt            # Liste des dépendances Python (fastapi, uvicorn, sqlalchemy, pandas...)
├── README.md                   # Ta documentation
│
├──  db/                # Ajout de données statiques dans la BDD PostGre dès l'exécution du contenur (Utile seulement au début)
│   └── init.sql        # Fichier pour insérer des données statiques
├── backend/                    # === TOUT LE CODE PYTHON / FASTAPI ===
│   ├── __init__.py
│   ├── main.py                 # Point d'entrée de FastAPI (déclare l'app, les routes HTML et API) - Chef d'orchestre, aucune logique métier
│   ├── core/                   # Comprend les fichiers de configuration et de base de données (models_sql, connexion à la base de donnée, etc.)
│   │   ├── __init__.py
│   │   ├── database.py         # Connexion à PostgreSQL (SQLAlchemy engine & session)
│   │   └── models_sql.py       # Modèles BDD sous Python (les tables PostgreSQL : Vocabulaire, Traductions...)
│   ├── models/                 # Contient les modèles de contrôles de données (Pydantic)
│   │   ├── __init__.py         
│   │   └── schemas.py       # Schémas Pydantic (validation des données entrantes/sortantes de l'API)
│   ├── routers/                # Découpage des routes API par fonctionnalité
│   │   ├── __init__.py
│   │   ├── words.py       # CRUD mots, recherche, filtres, reset niveau
│   │   ├── import_data.py      # Import Excel/CSV + formulaire d'ajout individuel
│   │   └── session_cart.py          # Logique Flashcard (tirage pondéré, validation +1 / reset 1, stats)
│   │
│   └── services/               # Logique métier pure (pour garder les routers propres, ne pas alourdir le code)
│       ├── __init__.py
│       ├── leitner_method.py          # Algorithme de pondération et règles des 5 niveaux
│       └── file_parser.py      # Lecture Excel/Spreadsheet avec pandas/openpyxl
│
└── frontend/                   # === TOUTE L'INTERFACE UTILISATEUR ===
    ├── templates/              # Pages HTML (servies par FastAPI via Jinja2)
    │   ├── base.html           # Structure commune (Navbar, import Tailwind CSS, Footer)
    │   ├── index.html          # Tableau de bord / Suivi de progression (nb mots par niveau)
    │   ├── flashcard.html      # Interface d'apprentissage (carte, audio, saisie, validation)
    │   ├── word.html           # Liste des mots, recherche, filtre par niveau, édition/suppression
    │   └── import.html         # Formulaire d'ajout unitaire + zone d'upload Excel/CSV
    │
    └── static/                 # Fichiers statiques (JS, CSS custom, images/icônes)
        ├── js/
        │   ├── flashcard.js    # Appels API (fetch) pour la session, synthèse vocale (Web Speech API)
        │   └── word.js         # Appels API pour filtrer, modifier, supprimer sans recharger la page
        └── css/
            └── custom.css      # Petits styles en plus de Tailwind si besoin (ex: animation retournement carte)
```