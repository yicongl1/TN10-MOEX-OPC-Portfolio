# Étude de cas — Suivi des réserves et localisation assistée

**Stage TN10 · UTC Génie Urbain × ARTXBAT · Sept. 2025 – Fév. 2026**

> Version publique et anonymisée. Le rapport original, les slides, les plans et les photos de chantier sont conservés dans `archive/` et ne sont pas publiés.

---

## 1. Contexte

Le stage s'est déroulé au sein d'ARTXBAT, en appui à la **maîtrise d'œuvre d'exécution (MOEX)** et à l'**OPC** (ordonnancement, pilotage et coordination). Trois opérations ont été suivies, avec des configurations très différentes :

- une construction neuve ;
- une réhabilitation en milieu urbain dense ;
- une réhabilitation lourde dans un **immeuble de grande hauteur (IGH)** occupé, à Paris La Défense.

Le cas d'étude principal est celui de l'IGH : réhabilitation de plateaux de bureaux aux **niveaux 34 à 39**. Les contraintes y sont fortes :

- accès réglementés et badges ;
- logistique encadrée, quai de livraison partagé ;
- forte coactivité entre lots ;
- espaces répétitifs, avec les mêmes trames de plafond et équipements techniques ;
- délais courts et phases OPR concentrées.

Dans ce contexte, la MOEX/OPC ne se contente pas de constater l'avancement. Elle doit rendre l'information **actionnable** : localiser, décrire, attribuer, suivre et faire valider.

---

## 2. Rôle et missions

Les missions se sont organisées autour de trois blocs.

### 2.1 Suivi opérationnel du chantier

- participation aux réunions, prise de notes et clarification des points techniques ;
- contrôle des effectifs par lot et rapprochement avec l'avancement attendu ;
- constats terrain, photos et relevés ;
- suivi des accès, badges, autorisations et zones techniques ;
- coordination logistique : quai, livraisons, stockage, bennes, circulation ;
- suivi de l'avancement par niveau et par zone, avec tableaux de synthèse ;
- rédaction de mails de clarification, de relance et de traçabilité.

### 2.2 Qualité et réserves

- identification et consolidation des réserves par lot ;
- structuration dans une plateforme de suivi mobile ;
- mise à jour des statuts : à lever, levé entreprise, levé MOE, contesté, refusé ;
- exploitation des filtres et statistiques pour préparer les relances ;
- participation aux visites OPR et à la diffusion de versions consolidées ;
- mise en place d'un formulaire de contestation pour organiser le traitement contradictoire.

### 2.3 Déploiement de l'outil de suivi

- analyse des intervenants et des lots à intégrer ;
- complétion et vérification du tableau des utilisateurs ;
- préparation de plans PDF nettoyés et découpés par zone ;
- définition du workflow de validation à trois niveaux : entreprise, MOE, MOA ;
- configuration des sessions : suivi de chantier, OPR, réception ;
- coordination avec l'éditeur de l'outil ;
- présentation aux entreprises, partage des tutoriels et organisation de la formation.

---

## 3. Le problème : une réserve sans localisation perd son utilité

Une réserve est un **écart entre l'état constaté et l'état attendu** : élément manquant, finition à reprendre, prestation incomplète, réglage à refaire.

Pour être exploitable, elle doit contenir :

1. une **localisation** : niveau, zone, plan, point de repère ;
2. une **description** technique ;
3. un **responsable** : lot et entreprise ;
4. un **délai** ou une date butoir ;
5. une **preuve** : photo, historique, statut.

En phase OPR, le volume augmente fortement. Sur des plateaux répétitifs, les mêmes défauts se reproduisent plusieurs dizaines de fois. La tentation est de créer une **réserve générale** : une seule fiche pour plusieurs occurrences.

### Le paradoxe

La réserve générale réduit le temps de saisie, mais elle supprime souvent la localisation individuelle. L'entreprise peut traiter une partie des occurrences et en oublier d'autres. La MOE ne sait plus combien de points étaient concernés au départ, ni lesquels ont réellement été levés.

On déplace donc la charge :

- moins de temps de création ;
- plus de temps de vérification, de relance et de discussion ;
- un risque accru d'oubli, de doublon et de non-traitement.

La question centrale devient :

> **Comment améliorer l'efficacité du suivi des réserves répétitives en phase OPR, en réduisant la charge de saisie et de contrôle, tout en conservant une localisation suffisamment précise pour garantir l'exécution complète ?**

---

## 4. Expérimentation : localiser automatiquement des zones candidates

L'objectif n'était pas de remplacer le contrôle humain, mais de tester si une photo pouvait être transformée en **information de localisation** exploitable.

Deux pipelines OpenCV ont été développés.

### 4.1 Cas A — rosace manquante

L'image de test comporte une annotation rouge manuelle autour de la zone concernée. Le pipeline :

1. convertit l'image BGR en **HSV** ;
2. définit deux plages de rouge, proches de 0° et de 180° ;
3. combine les deux masques ;
4. applique une fermeture puis une ouverture morphologique ;
5. extrait les contours externes ;
6. filtre les petites aires ;
7. convertit chaque contour en **boîte englobante**.

**Résultat :** lorsque le signal visuel est fort, la boîte est stable et directement exploitable comme zone candidate.

**Limite :** le pipeline détecte l'annotation rouge, pas le défaut lui-même. Il valide la chaîne « segmentation → contour → localisation », mais ne constitue pas un détecteur de rosaces manquantes en production.

### 4.2 Cas B — plénum non refermé

Le second cas est plus proche d'une situation réelle, sans annotation.

Pipeline :

1. conversion en niveaux de gris et flou gaussien ;
2. **blackhat** avec un noyau rectangulaire large pour renforcer les joints sombres ;
3. **Canny** pour extraire les arêtes ;
4. **HoughLinesP** pour détecter les segments horizontaux et verticaux ;
5. fusion des positions proches pour reconstruire une trame ;
6. découpage de l'image en cellules ;
7. calcul d'indicateurs par cellule : moyenne, écart-type, énergie du Laplacien ;
8. sélection des cellules atypiques ;
9. dans ces cellules, recherche de fentes sombres allongées par blackhat, seuillage Otsu, morphologie et filtrage par aire, ratio et contraste local.

**Résultat :** des zones candidates émergent, mais les détections sont fragmentées. Plusieurs rectangles peuvent correspondre à une seule ouverture. Les ombres, gaines, câbles et variations d'éclairage produisent des faux positifs.

**Interprétation :** la variabilité visuelle d'un chantier est trop forte pour des règles fixes. La notion de réserve est **métier** : un contraste sombre n'est pas forcément une non-conformité.

---

## 5. Ce que l'expérimentation démontre

### 5.1 Un résultat méthodologique

Le prototype montre qu'une photo peut être transformée en **entité géométrique** : masque, contour, boîte, cellule. C'est la première brique d'une assistance à la saisie.

### 5.2 Une limite opérationnelle

Une détection isolée ne suffit pas. Pour être utile, il faut :

- un **dataset annoté** représentatif ;
- une **typologie de défauts** par lot ;
- un **protocole de validation** ;
- une **intégration** dans l'outil de suivi ;
- une **validation humaine** avant toute attribution contractuelle.

### 5.3 Une perspective : l'apprentissage supervisé

Une approche par apprentissage permettrait de mieux absorber la variabilité des angles, de la lumière et des contextes. La démarche réaliste serait :

1. collecter des photos OPR avec leurs libellés, lots et statuts ;
2. annoter des boîtes ou des masques ;
3. entraîner un modèle de détection (YOLO, RetinaNet ou équivalent) ;
4. valider sur un échantillon indépendant ;
5. intégrer le modèle comme **suggestion** dans l'outil, avec validation MOE.

Cela n'a pas été fait pendant le stage, faute de temps et de dataset structuré. Le mémoire le présente comme perspective, pas comme résultat.

---

## 6. Recommandations opérationnelles

1. **Conserver une localisation individuelle** pour chaque occurrence, même lorsque plusieurs défauts sont regroupés.
2. **Standardiser la description** par typologie de défaut et par lot.
3. **Séparer** la création de la réserve et sa validation : l'outil peut pré-remplir, l'humain confirme.
4. **Mesurer les levées validées**, pas seulement les reprises déclarées.
5. **Utiliser les statistiques** pour cibler les lots, les zones et les séries de reprises.
6. **Tester l'automatisation sur des cas visuellement répétitifs**, avec un jeu de validation indépendant.
7. **Garder la responsabilité humaine** : une réserve engage des responsabilités contractuelles.

---

## 7. Compétences mobilisées

- **Gestion de chantier** : accès, logistique, coactivité, planning, OPR.
- **Pilotage qualité** : réserves, statuts, preuves, contrôle.
- **Organisation de données** : plans, lots, entreprises, sessions, tableaux de bord.
- **Déploiement d'outil** : comptes, workflow, formation, coordination.
- **Python / OpenCV** : segmentation, morphologie, contours, Hough, heuristiques.
- **Communication** : réunions, mails, restitution écrite et orale.

---

## 8. Confidentialité

Cette étude de cas est une **reformulation publique**. Elle ne contient :

- ni nom de client ou de projet ;
- ni nom d'entreprise ou de personne ;
- ni plan, CCTP ou photo de chantier ;
- ni volume exact de réserves ou donnée commerciale.

Les livrables originaux et les données de terrain sont conservés dans `archive/`, exclu du dépôt Git.
