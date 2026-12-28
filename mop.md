# Docker

- Installation + sous windows ajout du mode machine virtuel Linux WSL
- Création d'un fichier "docker-compose.yaml" correspond au chef d'orchestre, indiquer toutes les images pour tous les services que l'on veut créer dans des conteneurs, avec les caractéristiques d'installation (avec tel nom, telle structure, tel mdp, etc.)
- Création d'un fichier "dockerfile", correspond à la recette de cuisine pour 1 seule image (par exemple l'API FastAPI). Il dit à Docker : « Pars de Python 3.12, copie mon code, installe mes bibliothèques (requirements.txt), et lance uvicorn. ».
- Création d'un fichier ".dockerignore". Le .dockerignore dit simplement à Docker : « Ignore ces fichiers quand tu fais le docker build et que tu copies les fichiers dans l'image. ». Utile lors des builds des images via le Dockerfile.

Donc en gros dans le processus :
    - Docker file permet décrire comment créer une image d'un environnement (par exemple celui pour Fast API)
    - Docker build pour construire cette image
    - Docker compose up -d pour lancer les conteneurs avec les dernières versions des images build précèdemment

Le "compose" dans les commandes permet uniquement d'agir sur ce qui est en lien avec le docker-compose du projet. Sans le "compose", on agit sur ce qu'il y a sur Docker de manière globale, sur tous les projets (docker compose images -> Permet de voir toutes les images du projet ET docker images -> Permet de voir toutes les images de tous les projets via Docker)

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
- docker compose build <mon-api-flashcards>
    - Reconstruire une nouvelle version d'une image spécifique à un service (par exemple fastapi)
- docker compose build
    - Reconstruit une nouvelle version des images de tous les services avec "build" dans le docker-compose.yaml
- docker compose up -d --build
    - Lance les conteneurs ET reconstruit une nouvelle versions des images de tous les services
- docker stop nom_conteneur_1 nom_conteneur_2
    - Stopper l'activité d'un conteneur spécifique ou plusieurs
- docker stop $(docker ps -q)
    - Stopper tous les conteneurs actifs
- docker start nom_conteneur_1 nom_conteneur_2
    - Démarrer un conteneur spécifique ou plusieurs
- docker start $(docker ps -a -q)
    - Démarrer tous les conteneurs stoppés

## Commandes - Surveiller et débugger

- docker ps
    - Voir les conteneurs en cours d'exécution
- docker ps -a
    - Voir tous les conteneurs, qu'importe leur état
- docker compose logs -f
    - Voir les logs (identifier les erreurs provenant d'exécution de script)
- docker compose logs <mon-api>
    - Voir les logs uniquement d'un service
- docker compose logs
    - Voir tous les logs
- docker compose images
    - Permet de lister les images liées au projet, exécuté dans le docker-compose.yaml
- docker images
    - Permet de lister toutes les images des projets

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

## Première connexion à un repository vide - si projet local -> Repository distant

Création du repository vide pour accueillir le projet, ainsi qu'ajout des entités du projet du local vers le projet distant.

- Créer repository manuellement sur Github OU Gitlab
- git init
    - Initialisation d'un projet git sur le projet local - Dans le dossier du projet sur le pc
- git add .
     - Ajout des fichiers
- git commit -m "xx"
    - Valider des fichiers sous un nom de version de modification (-m = message)
- git branch -M main
    - Force (-M = force le renommage de la branche, même si déjà une existante sous le même nom) le renommage de la branche actuelle 
- git checkout -b develop
    - Création d'une nouvelle branche à partir de la branche précédente main (-b = signifie branche et permet d'en créer une)
- git remote add origin https://github.com/TON_COMPTE/TON_REPO.git
    - Liaison du projet local au repository distant
- git push -u origin main
    - Push des données du projet local vers la branche main du repository distant
- git push -u origin develop
    - Push des données du projet local vers la branche develop du repository distant

## Première connexion à un repository déjà existant - Repository distant -> Projet local

- git init
- git clone https://github.com/TON_COMPTE/TON_REPO.git
- git fetch origin
    - Permet de récupérer les branches sur le repo distant, dans le cas que le local n’a plus à jour le contenu du repo distant
- git checkout develop
    - On se place sur la branche develop ou main (selon le projet)
- git pull origin develop
    - Pour s'assurer d'avoir les dernières modifications de la branche sur le projet local
- git checkout -b nom_branche
    - Créer une branche par fonctionnalité ET penser a merge régulièrement pour pas créer des incohérences entre les versions de code
- git checkout nom_branche
    - Permet de switch sur une branche avec son code modifié
- git add .
    - Tous les fichiers et dossiers   
    - git add mon_dossier/ -> un dossier spécifique 
    - git add mon_dossier/requirements.txt -> un fichier spécifique 
- git status (facultatif)
    - Voir les nouveaux fichiers à ajouter dans le repo distant
- git commit -m "xx"
    - Validation des fichiers sous un nom de version de modification
- git push origin nom_branche_traité  
    - Push des modifications de la branche local vers le repo distant
- Git merge (depuis gitlab via interface graphique, merge request -> Source branch ET Target Branch -> Compare branches and continue)
    - Sur le repo distant, permet de fusionner les modifications d'une branche de modification vers une branche principale (main ou develop)
    - Pull request -> Consiste à assigner une personne pour valider le Merge que l’on veut effectuer sur la branche pre prod OU prod - Pour éviter d’avoir des conflits par la suite - Juste assigner la personne en reviewer 

## Fonctionnement normal avec repository

- git fetch origin
    - Permet de récupérer les branches sur le repo distant, dans le cas que le local n’a plus à jour le contenu du repo distant
- git checkout develop
    - On se place sur la branche develop ou main (selon le projet)
- git pull origin develop
    - Pour s'assurer d'avoir les dernières modifications de la branche sur le projet local
- git checkout -b nom_branche
    - Créer une branche par fonctionnalité ET penser a merge régulièrement pour pas créer des incohérences entre les versions de code
- git checkout nom_branche
    - Permet de switch sur une branche avec son code modifié
- git add .
    - Tous les fichiers et dossiers   
    - git add mon_dossier/ -> un dossier spécifique 
    - git add mon_dossier/requirements.txt -> un fichier spécifique 
- git status (facultatif)
    - Voir les nouveaux fichiers à ajouter dans le repo distant
- git commit -m "xx"
    - Validation des fichiers sous un nom de version de modification
- git push origin nom_branche_traité  
    - Push des modifications de la branche local vers le repo distant
- Git merge (depuis gitlab via interface graphique, merge request -> Source branch ET Target Branch -> Compare branches and continue)
    - Sur le repo distant, permet de fusionner les modifications d'une branche de modification vers une branche principale (main ou develop)
    - Pull request -> Consiste à assigner une personne pour valider le Merge que l’on veut effectuer sur la branche pre prod OU prod - Pour éviter d’avoir des conflits par la suite - Juste assigner la personne en reviewer 



# Arborescence d'un projet

- Dossier "db" - **Pour la création des tables postgre + les données de base pour tester (s'exècute à la première création d'un container Postgre sous Docker si demandé dans le docker-compose)**
    - Fichier "init.sql" - **Pour le code SQL à exécuter pour la création des tables + intégration de données tests**


- Fichier .env - Pour les données d'environnement (clé API, login, etc.)
- Fichier docker-compose.yaml - **permet de créer un service sous docker avec les caractéristiques souhaitées (par exemple un container comportant Postgre avec les caractéristiques souhaitées)**

# Etapes mises en place fastAPI

Pour le commencement, indication des packages dont on aura besoin et installation :

- Créer fichier requirements.txt
- Indiquer tous les packages
- Installation via environnement virtuel sur le PC ou via Dockerfile (selon le projet)

## Backend

Le Backend va comprendre toute la partie arrière qui va permettre le bon fonctionnement :
    1 - Connexion entre les services (DB Postgre, etc.)
    2 - Les vérifications de données (bon type, etc.)
    3 - Le point d'entrée principales
    4 - Les différentes routes qui correspondent aux fonctionnalités
    5 - Les différents scripts python pour effectuer des tâches spécifiques, utile pour les fonctionnalités (méthode de classement, parse de fichier, etc.)

- (1) database.py : Créer backend/database.py. Ce fichier ouvre la connexion avec PostgreSQL et fournit une session à chaque requête API
- (1) models.py : Créer backend/models.py, tu déclares la structure de tes tables (SQLAlchemy) : vocabulary et translations en relation 1 à plusieurs
- (2) schemas.py : Créer backend/schemas.py, Pydantic vérifie que les données reçues par l'API (ou renvoyées au frontend) ont la bonne forme
- (3) main.py : Fichier qui démarre FastAPI, crée les tables si elles n'existent pas, connecte le dossier frontend/ et déclare tes premières routes. Créer l'instance de l'application, Initialiser ce qui doit tourner au démarrage (tables, middleware (CORS, etc.)), Brancher les fichiers statiques et les templates (si tu sers du HTML), Inclure les différents routeurs spécifiques et de base (routers/) (fonctionnalité)
- (4) import_data.py : Création du fichier qui sera une route appelée par le main, pour utiliser la fonctionnalité d'import data (de manière mot par mot OU import en masse) PUIS ajouter la route include dans le main.py
    - (5) file_parser.py : Création du script pour s'occuper du parsing des données du fichier pour l'import de données en masse
- (4) words.py : Création du fichier qui sera une route appelée par le main, pour utiliser la fonctionnalité de visualisation, filtre, recherche, modification et suppression d'un mot
- (4) session_cart.py : Création du fichier qui sera une route appelé par le main, pour utiliser la fonctionnalité d'affichage du mot suivant lors de l'utilisation de la partie apprentissage
    - (5) leitner_method.py : Création du script pour gérer le choix du prochain mot a afficher (méthode leitner avec pondération et respect de la logique de lvl 6 (mot appris définitivement) et déjà affiché)

## Frontend

