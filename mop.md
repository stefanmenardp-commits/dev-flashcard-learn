# Docker

- Installation + sous windows ajout du mode machine virtuel Linux WSL
- Création d'un fichier "docker-compose.yaml" correspond au chef d'orchestre, indiquer toutes les images pour tous les services que l'on veut créer dans des conteneurs, avec les caractéristiques d'installation (avec tel nom, telle structure, tel mdp, etc.)
- Création d'un fichier "dockerfile", correspond à la recette de cuisine pour 1 seule image (par exemple l'API FastAPI). Il dit à Docker : « Pars de Python 3.12, copie mon code, installe mes bibliothèques (requirements.txt), et lance uvicorn. ».
- Création d'un fichier ".dockerignore". Le .dockerignore dit simplement à Docker : « Ignore ces fichiers quand tu fais le docker build et que tu copies les fichiers dans l'image. ». Utile lors des builds des images via le Dockerfile.

Donc en gros dans le processus :
    - Docker file permet décrire comment créer une image d'un environnement (par exemple celui pour Fast API)
    - Docker build pour construire cette image
    - Docker compose up -d pour lancer les conteneurs avec les dernières versions des images build précèdemment

## Commandes - cycles de vie

A lancer depuis le dossier ou se trouve le fichier "docker-compose.yaml"

- docker compose up -d
    - Lancer en arrière-plan le conteneur (création + démarrage)
- docker compose stop
    - Arrêter le conteneur sans rien supprimer
- docker compose restart
    - Redémarrer le conteneur
- docker compose down
    - Arrêter et supprimer le conteneur (mais garde tes données si tu as un volume)
- docker compose down -v
    - Arrêter, supprimer le conteneur et les données sur le volume
- docker build -t <mon-api-flashcards>
    - Reconstruire une nouvelle version d'une image (par exemple fastapi)



## Commandes - Surveiller et débugger

- docker ps
    - Voir les conteneurs en cours d'exécution
- docker ps -a
    - Voir tous les conteneurs, qu'importe leur état
- docker compose logs -f
    - Voir les logs (identifier les erreurs provenant d'exécution de script)

## Commandes - Tester l'image Postgre

- docker exec -it <nom_du_conteneur> psql -U <ton_user> -d <ta_bdd>
    - Ouvrir le terminal SQL pour tester le contenu SQL du la BDD sur le conteneur
- \dt
    - Pour lister les tables dans le terminal SQL
- \d <nom_table>
    - Pour voir la structure d'une table spécifique
- \q
    - Pour quitter le terminal SQL

## Commandes - Nettoyage disque
 
- docker volume ls
    - Voir les volumes existants
- docker system prune
    - Suppression des images, conteneurs arrêtés


# Git


# Arborescence d'un projet

- Dossier "db" - **Pour la création des tables postgre + les données de base pour tester (s'exècute à la première création d'un container Postgre sous Docker si demandé dans le docker-compose)**
    - Fichier "init.sql" - **Pour le code SQL à exécuter pour la création des tables + intégration de données tests**


- Fichier .env - Pour les données d'environnement (clé API, login, etc.)
- Fichier docker-compose.yaml - **permet de créer un service sous docker avec les caractéristiques souhaitées (par exemple un container comportant Postgre avec les caractéristiques souhaitées)**
