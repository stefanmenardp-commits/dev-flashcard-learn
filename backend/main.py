# FastAPI sert à créer l’application web.
# Request représente la requête HTTP reçue — ici, elle est nécessaire pour transmettre la requête au template HTML.
# Importe l’outil qui permettrait de servir des fichiers statiques comme du CSS, du JavaScript ou des images.
# Importe l’intégration de FastAPI avec Jinja2, un moteur qui permet de générer des pages HTML à partir de templates.
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from .core.database import engine, Base
from .routers import import_data, words, session_cart

# Crée les tables automatiquement au démarrage
    # Demande à SQLAlchemy de créer dans la base les tables correspondant aux modèles qui héritent de Base, si elles n’existent pas déjà.
Base.metadata.create_all(bind=engine)

# Crée l’application FastAPI. Le titre apparaîtra notamment dans la documentation interactive, généralement accessible sur /docs.
app = FastAPI(title="Flashcard App")

# Connexion des fichiers statiques (JS/CSS) et des templates HTML
app.mount("/static", StaticFiles(directory="frontend/static"), name="static")
templates = Jinja2Templates(directory="frontend/templates")

# Route pour afficher la page d'accueil et les autres pages
    # Déclare une route HTTP GET à l’adresse /. Quand un navigateur demande la page d’accueil, FastAPI appelle la fonction juste en dessous.
@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")
    # Déclare une route http pour débuter les révisions
@app.get("/flashcard")
def flashcard_page(request: Request):
    return templates.TemplateResponse(request=request, name="flashcard.html")
    # 
@app.get("/vocabulary")
def vocabulary_page(request: Request):
    return templates.TemplateResponse(request=request, name="word.html")

@app.get("/import")
def import_page(request: Request):
    return templates.TemplateResponse(request=request, name="import.html")


# Routes disponibles correspondant à des fonctionnalités de l'application
app.include_router(words.router)
app.include_router(import_data.router)
app.include_router(session_cart.router)