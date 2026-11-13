# Discours public — soutenance TN10

**Version anonymisée · 6 à 7 minutes · à adapter au temps imparti**

> Les numéros renvoient aux diapositives de `soutenance-publique.pptx`.

---

## Diapositive 1 — Ouverture

Bonjour.

Je vais présenter mon stage de fin d'études, réalisé chez ARTXBAT en maîtrise d'œuvre d'exécution et en OPC, c'est-à-dire en ordonnancement, pilotage et coordination.

Le projet portait sur la réhabilitation de plateaux de bureaux dans un immeuble de grande hauteur en Île-de-France. Pour des raisons de confidentialité, je ne donnerai ni le nom du projet, ni celui du client, ni celui des entreprises. Les chiffres et les images présentés sont anonymisés ou synthétiques.

Je ne vais pas raconter toutes mes missions. Je vais me concentrer sur un point précis : le suivi des réserves, et la manière dont on peut essayer de le rendre plus efficace.

---

## Diapositive 2 — Fil rouge

Trois questions structurent mon propos.

D'abord, le problème : pourquoi une réserve mal localisée devient difficile à contrôler.

Ensuite, la démarche : comment j'ai participé à structurer le suivi et à déployer un outil mobile.

Enfin, l'expérimentation : ce que j'ai essayé de faire avec OpenCV, et surtout ce que cela ne permet pas encore de faire.

---

## Diapositive 3 — Le problème

Sur ce type de chantier, les réserves sont l'outil central du pilotage qualité.

Une réserve, c'est un écart entre l'état réalisé et l'état attendu : un élément manquant, une finition à reprendre, une prestation incomplète.

Pour être utile, elle doit répondre à quatre questions : où, quoi, qui, quand. Où se situe le point, quel est le défaut, quel lot est responsable, et pour quelle échéance.

Le problème, c'est que ces quatre informations ne sont pas toujours aussi précises qu'on le croit.

---

## Diapositive 4 — Le point de friction

J'ai suivi trois opérations très différentes : une construction neuve, une réhabilitation en milieu urbain dense, et un IGH occupé.

Le cas principal portait sur six niveaux de bureaux répétitifs. En phase OPR, le volume de réserves augmente fortement, alors que le temps disponible pour les contrôler diminue.

Le sujet n'est donc pas seulement de saisir plus vite. Le sujet, c'est de rendre chaque point vérifiable.

---

## Diapositive 5 — La réserve générale

C'est là qu'apparaît la pratique de la « réserve générale ».

L'idée est simple : au lieu de créer une fiche par occurrence, on crée une seule fiche pour plusieurs défauts identiques. Par exemple, une fiche pour plusieurs reprises de peinture.

Sur le papier, c'est efficace : moins de fiches, moins de saisie.

Mais sur le terrain, la localisation individuelle disparaît souvent. L'entreprise peut traiter une partie des occurrences et en oublier d'autres. La MOE doit alors reconstruire le périmètre avant de pouvoir contrôler.

Autrement dit, on déplace la charge : moins de temps de création, mais plus de temps de vérification, de relance et de discussion.

---

## Diapositive 6 — La démarche

Face à ce constat, ma démarche a été double.

D'abord, continuer à faire du terrain : réunions, constats, photos, contrôle des effectifs, suivi des accès et de la logistique.

Ensuite, participer à la structuration du suivi : les réserves, les plans, les lots, les statuts, et le déploiement d'un outil mobile.

---

## Diapositive 7 — Le processus

Une réserve utile traverse cinq étapes.

Le constat terrain : on capture une photo, un niveau, une zone, un repère.

La réserve structurée : on renseigne le lot, l'entreprise, la description, le délai et la preuve.

La reprise : l'entreprise reçoit une demande localisée.

Le contrôle : la MOE vérifie la conformité sur le point exact.

La levée : la réserve est close après validation, avec un historique.

La localisation est le fil conducteur. Si elle casse à une étape, tout le reste se dégrade.

---

## Diapositive 8 — L'outil mobile

L'outil mobile que nous avons déployé structure la donnée à trois niveaux.

Le premier niveau, c'est la configuration : les sessions, les plans découpés par zone, les lots et les entreprises.

Le deuxième, c'est l'utilisation terrain : la saisie au moment du constat, les statuts, les filtres.

Le troisième, c'est le pilotage : les statistiques, les relances, les preuves.

Mais un outil ne pilote pas à la place de l'équipe. Il rend la donnée assez stable pour être partagée.

---

## Diapositive 9 — Le pilotage OPR

En OPR, le pilotage se lit sur trois axes.

La zone dit où agir. Le lot dit qui relancer. Le statut dit ce qui est réellement validé.

C'est pour cela qu'il faut distinguer « levé entreprise » et « levé MOE ». Une reprise déclarée n'est pas une reprise validée.

Le nombre de réserves, seul, ne dit rien. Ce qui compte, c'est l'écart entre ce qui est déclaré et ce qui est contrôlé.

---

## Diapositive 10 — L'expérimentation

J'ai ensuite exploré une piste complémentaire : la vision par ordinateur.

L'objectif n'était pas de remplacer le contrôle humain, mais de voir si une photo pouvait être transformée en information de localisation.

J'ai testé deux cas avec OpenCV.

---

## Diapositive 11 — Cas simple

Le premier cas est volontairement simple : une zone entourée en rouge sur une photo.

Le pipeline convertit l'image en HSV, isole les deux plages de rouge, nettoie le masque, extrait les contours, puis transforme le contour principal en boîte englobante.

Quand le signal visuel est fort, la localisation est stable et reproductible.

Mais il faut être clair : ce pipeline détecte l'annotation rouge, pas le défaut lui-même. C'est une brique méthodologique, pas un détecteur de rosaces manquantes.

---

## Diapositive 12 — Cas plénum

Le second cas est plus proche d'une situation réelle, sans annotation.

Le pipeline renforce les joints sombres, détecte les arêtes, reconstruit une trame de plafond, découpe l'image en cellules, puis cherche des fentes sombres allongées.

Des zones candidates émergent, mais elles sont fragmentées. Les ombres, les gaines et les câbles produisent des faux positifs.

Cela montre une chose importante : une réserve n'est pas un simple contraste sombre. C'est une notion métier, liée à un état attendu et à une exigence contractuelle.

---

## Diapositive 13 — Ce que le prototype fait et ne fait pas

Le prototype peut transformer une image en masque, en contour ou en cellule. Il peut proposer une zone que l'opérateur vérifie.

En revanche, il ne dispose pas d'un dataset annoté représentatif. Il ne distingue pas un défaut contractuel d'une ombre. Il ne mesure pas encore précision et rappel. Et il ne peut pas attribuer une responsabilité à une entreprise.

La validation humaine n'est donc pas une précaution. C'est une condition contractuelle.

---

## Diapositive 14 — La suite

La suite utile, c'est une assistance supervisée, pas une automatisation complète.

Il faudrait collecter des photos associées à un lot, un statut et une annotation. Standardiser une typologie de défauts. Entraîner un détecteur sur un jeu de validation indépendant. L'intégrer comme suggestion dans l'outil. Et mesurer les levées validées, pas seulement les reprises déclarées.

---

## Diapositive 15 — Conclusion

Pour conclure, ce stage m'a surtout appris que la valeur d'une réserve tient moins à son existence qu'à sa précision.

Le numérique améliore la traçabilité. L'automatisation peut réduire certaines charges. Mais elle doit rester au service du terrain, et ne jamais remplacer la responsabilité de la MOE.

La localisation reste la condition de l'efficacité.

Je vous remercie pour votre attention.
