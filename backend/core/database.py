# Importe le module standard os, qui permet notamment de lire les variables d’environnement du système.
# Importe create_engine, qui crée le point d’accès de SQLAlchemy à ta base de données. Il utilise l’URL de connexion pour savoir quel pilote et quelle base contacter.
# Outil du package SQLAlchemy : sessionmaker sert à créer une fabrique de sessions, pour ouvrir des interactions avec la base.
# Outil du package SQLAlchemy : declarative_base crée la classe de base dont tes modèles SQLAlchemy hériteront.
# Importe load_dotenv, une fonction du paquet python-dotenv qui lit les variables enregistrées dans un fichier .env.
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

# Importe load_dotenv, une fonction du paquet python-dotenv qui lit les variables enregistrées dans un fichier .env.
load_dotenv()

# Récupère la valeur de la variable d’environnement DATABASE_URL et la stocke dans DATABASE_URL.
DATABASE_URL = os.getenv("DATABASE_URL")

# Crée l’engine SQLAlchemy avec l’adresse de connexion de ta base. L’engine gère les connexions utilisées par SQLAlchemy
engine = create_engine(DATABASE_URL)
# Crée une fabrique qui permettra d’ouvrir des sessions liées à cet engine.
    # bind=engine : associe les sessions à la base configurée par engine.
    # autocommit=False : les changements ne sont pas validés automatiquement ; il faut appeler db.commit().
    # autoflush=False : SQLAlchemy n’envoie pas automatiquement les changements en attente à la base avant certaines requêtes.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Dépendance à injecter dans les routes FastAPI - Permet d'ouvrir une session pour communiquer avec la BDD Postgre (pour écrire dedans ou autre selon les fonctionnalités/routes (import data par exemple))
def get_db():
    # création d'une session
    db = SessionLocal()
    try:
        # fait un return de la session pour exécuter des tâches dessus
        yield db
    # Qu'importe, erreur ou réussite, on cloture toujours la session 
    finally:
        db.close()