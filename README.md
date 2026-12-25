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
- Saisie de la traduction en Français
- Affichage des réponses
- Validation du mot ou non et passage au suivant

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