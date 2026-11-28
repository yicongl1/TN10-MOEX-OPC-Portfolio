![TN10 MOEX / OPC — Construction Site Coordination](assets/moex-opc-banner.svg)

# TN10 — Suivi des réserves et localisation assistée sur chantier

**Stage de fin d'études · UTC Génie Urbain × ARTXBAT · Sept. 2025 – Fév. 2026**

[Français](README.md) · [中文](README.zh.md)

> Comment rendre les réserves de chantier plus **actionnables** en phase OPR, sans perdre la **localisation** qui permet de les contrôler ?

## Project snapshot

| 3 operations | Levels 34–39 | 3-step validation | 2 OpenCV pipelines |
|:---:|:---:|:---:|:---:|
| New build, urban renovation, and high-rise refurbishment | Main case-study floors | Contractor → MOE → Client | Sprinkler trim and ceiling-plenum candidate localization |

<sub>These figures describe the internship context and documented experiments; they do not imply sole responsibility for all operations or production-ready computer vision.</sub>

---


Ce dépôt présente la démarche terrain, l'expérimentation de vision par ordinateur et les compétences mobilisées pendant mon stage de fin d'études en **MOEX / OPC** (maîtrise d'œuvre d'exécution et ordonnancement, pilotage, coordination).

Le projet portait sur la réhabilitation de plateaux de bureaux dans un **immeuble de grande hauteur à Paris La Défense** (niveaux 34 à 39). Le nom du projet, le client, les entreprises et les données de chantier ont été volontairement anonymisés dans la partie publique.

→ **[Lire l'étude de cas détaillée](docs/etude-de-cas.fr.md)**

---

## Le problème

En phase OPR, le nombre de réserves augmente fortement. Sur des plateaux répétitifs, les mêmes défauts reviennent d'un espace à l'autre : rosaces de sprinklage manquantes, ouvertures de plénum non refermées, finitions à reprendre, etc.

Une réserve n'est réellement utile que si elle répond à quatre questions :

- **Où ?** niveau, zone, plan, point de repère ;
- **Quoi ?** description technique du défaut ;
- **Qui ?** lot et entreprise responsable ;
- **Quand ?** délai ou date butoir.

La pratique de la **« réserve générale »** consiste à regrouper plusieurs défauts identiques dans une seule fiche pour gagner du temps de saisie. Sur le papier, c'est efficace. Sur le terrain, la fiche perd sa localisation précise : l'entreprise peut traiter une partie des occurrences et en oublier d'autres, sans que la MOE puisse vérifier facilement l'exhaustivité.

**Le paradoxe observé :** on simplifie la création de la réserve, mais on déplace la charge vers la vérification, les relances et les allers-retours.

---

## La démarche

```mermaid
flowchart LR
    A[Constat terrain<br/>photo + zone] --> B[Réserve structurée<br/>localisation · lot · description · délai]
    B --> C[Reprise entreprise]
    C --> D[Contrôle MOE]
    D -->|conforme| E[Levée]
    D -->|non conforme| B
```

1. **Suivi terrain MOEX/OPC** : réunions, constats, photos, contrôle des effectifs, accès, badges, logistique, avancement par niveau et par zone.
2. **Structuration des réserves** : sessions, plans, lots, entreprises, statuts et statistiques dans une plateforme de suivi mobile.
3. **Déploiement de l'outil** : comptes utilisateurs, plans découpés par zone, workflow de validation à trois niveaux, sessions de suivi, formation des entreprises.
4. **Expérimentation vision** : deux pipelines OpenCV pour tester la localisation automatique de zones candidates.
5. **Recul critique** : identifier ce que l'automatisation peut réellement apporter — et ce qu'elle ne peut pas remplacer.

### Workflow at a glance

![MOEX OPC workflow](assets/moex-workflow-fr.svg)

---

## Le prototype OpenCV

Deux cas d'usage ont servi de support expérimental.

### Cas A — Rosace manquante

L'image de test comporte une annotation rouge manuelle. Le pipeline :

1. convertit l'image en **HSV** ;
2. isole les deux plages de rouge ;
3. nettoie le masque par morphologie ;
4. extrait les contours ;
5. convertit le contour principal en **boîte englobante**.

Cette chaîne valide la logique « segmentation → contour → localisation ». Elle ne détecte pas encore le défaut lui-même : l'annotation rouge sert de **proxy** pour tester la chaîne de traitement.

### Cas B — Plénum non refermé

Le pipeline est plus proche d'une situation réelle, sans annotation :

1. renforcement des joints sombres par **blackhat** ;
2. détection des arêtes avec **Canny** ;
3. extraction des lignes horizontales et verticales avec **HoughLinesP** ;
4. reconstruction d'une trame de plafond ;
5. évaluation de chaque cellule (intensité, variance, énergie de texture) ;
6. recherche de fentes sombres allongées dans les cellules atypiques.

### Ce que les essais montrent

- Sur le cas simple, la localisation est **stable** lorsque le signal visuel est fort et peu ambigu.
- Sur le cas plénum, des **zones candidates** émergent, mais les détections restent **fragmentées** et sensibles aux ombres, gaines et variations d'éclairage.
- La notion de réserve est **métier** : un écart visuel n'est pas forcément une non-conformité contractuelle.
- L'automatisation pertinente est une **assistance** : proposer une zone, pré-remplir une fiche, puis laisser la MOE valider.

> Le prototype n'est pas un produit. Il n'y a ni dataset annoté, ni entraînement supervisé, ni métriques de précision/rappel. Le dépôt documente une **preuve de concept** et ses limites.

### Aperçu sur données synthétiques

Les images ci-dessous sont générées par `examples/make_samples.py`. **Aucune photo de chantier n'est publiée.**

| Cas A — annotation rouge | Cas B — ouverture de plafond |
|---|---|
| ![Détection rosace](examples/output/rosace_detected.png) | ![Détection plénum](examples/output/plenum_detected.png) |

---

## Livrables publics

- **[Soutenance publique — PPTX](deliverables/soutenance-publique/soutenance-publique.pptx)** : 15 diapositives, version anonymisée.
- **[Soutenance publique — PDF](deliverables/soutenance-publique/soutenance-publique.pdf)** : version imprimable.
- **[Discours public](deliverables/soutenance-publique/discours-public.md)** : texte de soutenance, 6–7 minutes.
- **[Poster public — PDF](deliverables/poster-public/poster-public.pdf)** : poster A3 anonymisé.

[![Aperçu du poster public](deliverables/poster-public/poster-public.png)](deliverables/poster-public/poster-public.pdf)

---

## Lancer le code

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt

python examples/make_samples.py
python src/reserve_localization.py rosace examples/sample_rosace.png
python src/reserve_localization.py plenum examples/sample_plenum.png
```

Les résultats sont écrits dans `examples/output/`. Les tests de fumée :

```bash
python -m unittest discover -s tests -v
```

---

## Structure du dépôt

```text
.
├─ README.md                     # cette page
├─ README.zh.md                  # version chinoise
├─ docs/
│  ├─ etude-de-cas.fr.md         # étude de cas détaillée (FR)
│  └─ case-study.zh.md           # étude de cas détaillée (ZH)
├─ deliverables/
│  ├─ soutenance-publique/       # PPTX, PDF, discours
│  └─ poster-public/             # poster A3, PDF
├─ src/
│  └─ reserve_localization.py    # pipelines OpenCV + CLI
├─ examples/
│  ├─ make_samples.py            # génération des images synthétiques
│  ├─ sample_*.png               # entrées de démonstration
│  └─ output/                    # résultats de démonstration
├─ tests/
│  └─ test_smoke.py
├─ requirements.txt
├─ .gitignore
└─ archive/                      # matériel confidentiel — ignoré par Git
```

---

## Confidentialité

Les éléments suivants ne sont **pas publiés** :

- rapport de stage, mémoire et Annexes ;
- slides de soutenance, discours et poster ;
- évaluation du stage et documents scolaires ;
- plans, CCTP, photos de chantier et données client ;
- notes de travail contenant des noms d'entreprises ou de personnes.

Ils sont conservés dans `archive/`, exclu du dépôt par `.gitignore`. Cette séparation permet de garder une trace locale du travail sans exposer les informations du client ou de l'entreprise.

Si une autorisation de publication est obtenue ultérieurement, il suffit de déplacer les fichiers concernés hors de `archive/` et de vérifier leur contenu avant commit.

---

## Compétences démontrées

- **Suivi d'exécution MOEX/OPC** : accès, logistique, coactivité, avancement, réunions, constats.
- **Pilotage qualité** : réserves, OPR, statuts, preuves de reprise, contrôle.
- **Structuration de données** : plans, lots, entreprises, sessions, tableaux de bord.
- **Déploiement d'outil** : comptes, workflow, formation, coordination.
- **Python / OpenCV** : segmentation, morphologie, contours, détection de lignes, heuristiques.
- **Communication technique** : comptes rendus, mails de clarification, restitution orale et écrite.

---

## Auteur

**Yicong LI** — élève-ingénieur à l'UTC, Génie Urbain.

Projet réalisé chez **ARTXBAT** dans le cadre du TN10. Les contenus publics sont une reformulation pédagogique et anonymisée du travail réalisé.
