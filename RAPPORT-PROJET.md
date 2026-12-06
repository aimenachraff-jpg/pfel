---
title: "PFEL — Plateforme d'apprentissage en ligne"
subtitle: "Rapport de projet"
author: "Chekalil Aimene Charef Eddine (Groupe 1) et Ouadaha Mustapha (Groupe 2)"
date: "6 décembre 2026"
lang: fr
---

```{=latex}
\newpage
```

# Résumé exécutif

**PFEL** est une plateforme d'apprentissage en ligne développée avec Python et Django pour un établissement d'enseignement unique. Elle couvre l'ensemble du cycle pédagogique : l'administrateur gère les comptes et les rôles, les enseignants créent et publient des cours, les étudiants s'inscrivent et suivent les supports, les devoirs sont soumis et notés, et chaque événement important génère une notification dans l'application.

Le projet a été réalisé dans le cadre du module **PFEL** du **Master 2 IAA** (2026), sous la responsabilité de **Mme Bendella**, par **Chekalil Aimene Charef Eddine** (Groupe 1) et **Ouadaha Mustapha** (Groupe 2).

L'application est délibérément un **monolithe Django** : gabarits rendus côté serveur, une seule base de données relationnelle et un petit système de conception CSS. Ce choix garde le projet simple à installer, à démontrer et à défendre à l'oral, tout en couvrant l'authentification, les autorisations, le téléversement de fichiers, l'intégrité relationnelle et les tests automatisés.

Le périmètre fonctionnel couvre **16 exigences** regroupées autour de trois rôles (administrateur, enseignant, étudiant) et d'un visiteur. Les 16 exigences sont implémentées. Les autorisations sont appliquées **côté serveur**, et pas seulement en masquant des boutons. Les fichiers téléversés sont stockés sous des noms aléatoires et servis uniquement par des vues qui vérifient les droits. La progression est calculée par cours à partir des supports terminés et des devoirs soumis.

**État de vérification :** la suite automatisée contient **54 tests** ; la dernière exécution du 6 décembre 2026 s'est terminée par **54 tests, 0 échec, 0 erreur** en environ 35 secondes (Python 3.10.11, Django 5.2.20, SQLite). Un test HTTP manuel antérieur a également confirmé les pages principales et le `403` attendu sur une page d'administration accédée par un étudiant.

| Élément | Valeur |
|---|---|
| Projet | PFEL — Plateforme d'apprentissage en ligne |
| Module | PFEL, Master 2 IAA, 2026 |
| Enseignante responsable | Mme Bendella |
| Pile technique | Python 3, Django 5.2, SQLite, gabarits HTML, une feuille CSS |
| Rôles | Administrateur, enseignant, étudiant, visiteur |
| Tests automatisés | 54 tests réussis |
| Dépôt | <https://github.com/aimenachraff-jpg/pfel> |
| Formats du rapport | Markdown (`RAPPORT-PROJET.md`) et PDF (`Rapport-Projet-PFEL.pdf`) |

# Contexte, objectifs et périmètre

## Contexte

Le projet a été réalisé pour le **module PFEL du programme Master 2 IAA (2026)**, sous la responsabilité de **Mme Bendella**. Il a été mené par **Chekalil Aimene Charef Eddine** (Groupe 1) et **Ouadaha Mustapha** (Groupe 2). Le sujet demande une plateforme d'apprentissage en ligne qui facilite la gestion des cours, les interactions entre enseignants et étudiants et le suivi des apprentissages. La cible est un établissement unique et une démonstration hébergée localement, et non un produit commercial multi-établissements.

## Objectifs

1. Fournir aux enseignants un processus clair de gestion des cours.
2. Offrir aux étudiants un point d'entrée simple pour trouver les cours, les supports, les échéances, les notes et les commentaires.
3. Donner aux administrateurs le contrôle des comptes et des rôles sans exposer d'opérations privilégiées à l'inscription publique.
4. Appliquer les règles de sécurité côté serveur : authentification, vérification des rôles, propriété des objets, protection CSRF et accès privé aux fichiers.
5. Garder une pile technique assez petite pour être installée en quelques commandes et expliquée lors d'une soutenance orale.
6. Prouver le comportement par une suite de tests automatisés, et pas uniquement par des clics manuels.

## Dans le périmètre

- Inscription, connexion et déconnexion ; l'inscription publique crée **uniquement des étudiants**.
- Administration des utilisateurs : création de comptes, changement de rôle, activation/désactivation.
- Création, modification, publication et contrôle des inscriptions aux cours.
- Catalogue étudiant avec recherche et auto-inscription.
- Supports de cours sous forme de fichiers ou de liens externes ; suivi de la consultation par étudiant.
- Devoirs avec date limite et note maximale ; soumission et nouvelle soumission de fichiers.
- Notation avec commentaires, indicateur de retard et verrouillage de la soumission après notation.
- Annonces de cours et notifications dans l'application.
- Tableaux de bord adaptés aux rôles et indicateurs de progression par cours.
- Téléchargement contrôlé des supports et des soumissions.
- Commande d'initialisation pour les données de démonstration et suite de 54 tests automatisés.

## Hors périmètre

Les éléments suivants ont été volontairement exclus pour garder le projet ciblé et défendable :

- Messagerie privée et forums de discussion.
- Quiz et évaluation automatique.
- Notifications par e-mail et réinitialisation du mot de passe par e-mail.
- Paiement, location multi-établissements, applications mobiles et API REST publique.
- Déploiement en production (HTTPS, proxy inverse, PostgreSQL, stockage objet, sauvegardes).
- Analyse antivirus et analyse de contenu des fichiers téléversés ; seules l'extension et la taille sont validées.

Ces exclusions sont des limites assumées, pas des oublis cachés. La section 14 explique leur impact et les prochaines étapes les plus utiles.

## Hypothèses

- Un établissement, une application web, un rôle par compte.
- Les notes utilisent une note maximale par devoir, par défaut **20** (barème algérien).
- Les étudiants peuvent soumettre après la date limite ; la soumission est **marquée en retard**, et l'enseignant décide de la pénalité. Une soumission notée ne peut plus être modifiée.
- La progression d'un cours est `(supports terminés + devoirs soumis) / (supports + devoirs)`, arrondie en pourcentage.
- La démonstration fonctionne localement avec SQLite et le serveur de développement Django.

# Acteurs et permissions

| Acteur | Description |
|:----------|:--------------------------------------------------------|
| Visiteur | Non authentifié. Peut consulter la page d'accueil, se connecter ou s'inscrire comme étudiant. |
| Étudiant | S'inscrit aux cours publiés, consulte les supports, les marque comme terminés, soumet des devoirs, consulte ses notes et ses notifications. |
| Enseignant | Possède des cours ; publie des supports, des devoirs et des annonces ; consulte les soumissions et les note. |
| Administrateur | Gère les utilisateurs et les rôles, voit tous les cours et peut gérer n'importe quel cours. Ne peut pas rétrograder ni désactiver son propre compte. |

Le diagramme complet des cas d'utilisation est reproduit à l'annexe D.1 ; quatre spécifications détaillées (soumettre, noter, s'inscrire, gérer les utilisateurs) se trouvent dans `docs/02-design.md`. La matrice ci-dessous donne une vue synthétique des mêmes permissions.

```{=latex}
\needspace{17\baselineskip}
```

| Capacité | Visiteur | Étudiant | Enseignant | Administrateur |
|---|---|---:|---:|---:|
| S'inscrire / se connecter | Oui | — | — | — |
| Parcourir le catalogue | — | Oui | — | — |
| S'inscrire / quitter un cours | — | Oui | — | — |
| Consulter un cours | — | Oui (inscrit, publié) | Oui (le sien) | Oui (tous) |
| Marquer un support terminé | — | Oui | — | — |
| Soumettre un devoir | — | Oui | — | — |
| Créer/modifier un cours | — | — | Oui (le sien) | Oui (tous) |
| Ajouter du contenu | — | — | Oui (le sien) | Oui (tous) |
| Noter les soumissions | — | — | Oui (les siennes) | Oui (toutes) |
| Voir les étudiants | — | — | Oui (les siens) | Oui (tous) |
| Gérer les utilisateurs | — | — | — | Oui |
| Recevoir des notifications | — | Oui | Oui | Oui |

**Comment les permissions sont appliquées.** `elearning/permissions.py` contient un décorateur `role_required` construit sur `login_required`, ainsi que des fonctions de vérification au niveau de l'objet :

- `owned_course(request, pk)` renvoie un cours uniquement si l'utilisateur est administrateur ou l'enseignant propriétaire ; sinon, elle lève `PermissionDenied` (`403`).
- `accessible_course(request, pk)` autorise un administrateur, l'enseignant propriétaire ou un étudiant inscrit à un cours **publié**. Tout autre utilisateur reçoit `403`.
- Les gabarits ne font que masquer les contrôles pour l'affichage. Les tests vérifient explicitement qu'un accès direct par URL est refusé : masquer un bouton n'est jamais la frontière de sécurité.

# Couverture des exigences fonctionnelles

Les 16 exigences fonctionnelles de `docs/01-requirements.md` sont implémentées.

| ID | Exigence | Implémentation | État |
|:---|:---------------------|:-----------------------------|:-----|
| F1 | Inscription (étudiant), connexion, déconnexion | `RegisterForm`, vues d'authentification Django, rôle forcé à étudiant | Réalisé |
| F2 | Créer/modifier/désactiver des utilisateurs et attribuer des rôles | `admin_users`, `admin_user_create`, `admin_user_edit` | Réalisé |
| F3 | Lister tous les cours | `admin_courses` | Réalisé |
| F4 | Créer, modifier, publier/dépublier un cours | `course_create`, `course_edit`, `course_toggle_publish` | Réalisé |
| F5 | Ajouter/supprimer un support (fichier ou lien) | `material_create`, `material_delete`, `MaterialForm.clean` | Réalisé |
| F6 | Créer/supprimer un devoir avec date limite et note maximale | `assignment_create`, `assignment_delete`, `AssignmentForm` | Réalisé |
| F7 | Publier des annonces de cours | `announcement_create` | Réalisé |
| F8 | Voir les étudiants inscrits et leur progression | `course_students` + `Course.progress_for` | Réalisé |
| F9 | Parcourir/rechercher le catalogue des cours publiés | `catalog` avec recherche par titre/code | Réalisé |
| F10 | S'inscrire/quitter un cours lorsque l'inscription est ouverte | `enroll`, `unenroll`, indicateur `open_enrollment` | Réalisé |
| F11 | Accéder aux supports, les marquer comme terminés | `course_detail`, `material_complete` (bascule) | Réalisé |
| F12 | Soumettre/re-soumettre un fichier avant la notation | `submit_assignment`, soumission unique par couple | Réalisé |
| F13 | Consulter les soumissions, noter de 0 à max, commenter | liste des soumissions + `GradeForm` | Réalisé |
| F14 | Voir les notes, commentaires, échéances et progression | `my_grades`, tableau de bord étudiant, page du cours | Réalisé |
| F15 | Recevoir des notifications pour les événements du cours | `notify()` + modèle `Notification` + vue `notifications` | Réalisé |
| F16 | Tableaux de bord adaptés aux rôles | `dashboard` dirige vers les gabarits admin/enseignant/étudiant | Réalisé |

# Exigences non fonctionnelles

| ID | Exigence | Mise en œuvre | Preuve |
|:---|:-----------------|:---------------------------------|:------------------------|
| N1 | Sécurité | Hachage PBKDF2, vérifications de rôle et d'objet côté serveur, middleware CSRF, échappement automatique des gabarits, `X-Frame-Options: DENY`, cookies HttpOnly | `RoleAccessTests`, `AssignmentAndGradeTests`, configuration |
| N2 | Confidentialité | Fichiers stockés hors des URL publiques avec des noms UUID aléatoires ; téléchargements via des vues contrôlées | `MaterialAndProgressTests`, `AssignmentAndGradeTests` |
| N3 | Validation | Formulaires et validateurs Django ; liste blanche d'extensions ; limite de 10 Mo ; plage de notes ; date limite future ; règle fichier-ou-lien | `forms.py`, `validators.py`, tests négatifs |
| N4 | Ergonomie | Un système de conception CSS responsive, tableaux de bord par rôle, navigation claire, messages de retour, badge de notifications | `static/css/style.css`, gabarits |
| N5 | Maintenabilité | Petite application Django, découpage clair des modules, 54 tests automatisés, documentation | `elearning/`, `docs/` |
| N6 | Portabilité | SQLite et une seule dépendance déclarée (`Django>=5.2,<7`) ; trois commandes pour démarrer | `requirements.txt`, README |
| N7 | Intégrité | Clés étrangères, contraintes d'unicité, `PROTECT` sur l'enseignant du cours, règles de validation, écritures ORM atomiques | `DatabaseConstraintTests` |

# Architecture et technologies

## Pile technique et justifications

| Couche | Choix | Justification |
|---|---|---|
| Langage | Python 3 | Lisible, largement utilisé dans l'enseignement, écosystème solide |
| Cadre applicatif | Django 5.2 | Authentification, ORM, formulaires, CSRF, migrations et administration intégrés |
| Base de données | SQLite | Base relationnelle sans configuration, idéale pour une démonstration locale |
| Interface | Gabarits Django + une feuille CSS | Aucun framework JavaScript à compiler ou à défendre ; moins de pièces mobiles |
| Fichiers | `FileField` Django + `FileResponse` contrôlé | Téléversements privés sans exposer `MEDIA_ROOT` |
| Tests | `TestCase` Django | Vraie base de données, vrais formulaires, vraies vérifications de permissions ; aucun mock nécessaire |

Le projet utilise le motif **Django MTV** (Model–Template–View). Il n'y a pas de build frontend séparé, pas de couche API et pas de dépendance JavaScript. Pour ce périmètre, c'est un avantage : chaque comportement est traçable jusqu'à une vue ou une méthode de modèle Python.

## Architecture des requêtes

```text
Navigateur
   | HTTP
   v
config/urls.py  ->  elearning/urls.py
                         |
                         v
                    views.py  --------------------------+
                    |      |                            |
                    v      v                            v
             forms.py   permissions.py            templates/*.html
                    |      |                            |
                    v      v                            |
               validators.py                         |
                         \                            /
                          v                          v
                     models.py (ORM Django)     static/css/style.css
                          |
                          v
                     db.sqlite3 + media/ (servis par FileResponse)
```

Points clés :

- `permissions.py` est consulté **avant** toute lecture ou modification de données.
- `forms.py` gère la validation des entrées, y compris le type et la taille des fichiers, les bornes de notes, les dates limites futures et la règle fichier-ou-lien.
- `models.py` gère les règles de données et les méthodes utiles comme `Course.progress_for()` et `Submission.is_graded`.
- `context.py` ajoute le nombre de notifications non lues à chaque page authentifiée.
- Les fichiers ne sont jamais liés directement depuis `MEDIA_ROOT` ; `download_material` et `download_submission` vérifient d'abord les droits.

## Structure du projet

```text
pfel/
├── manage.py                  Point d'entrée Django
├── requirements.txt           Django>=5.2,<7
├── README.md                  Installation, démonstration et limites
├── RAPPORT-PROJET.md          Source Markdown de ce rapport
├── Rapport-Projet-PFEL.pdf    Livrable PDF
├── .env.example               Variables d'environnement optionnelles
├── config/                    settings.py, urls.py, wsgi.py
├── elearning/
│   ├── models.py              User, Course, Enrollment, Material, ...
│   ├── views.py               Tous les gestionnaires de requêtes
│   ├── forms.py               Formulaires d'inscription, cours, supports, notes
│   ├── permissions.py         Décorateur de rôle + vérifications d'objet
│   ├── validators.py          Règles d'extension et de taille des fichiers
│   ├── urls.py                30 routes applicatives
│   ├── admin.py               Enregistrement dans l'admin Django
│   ├── context.py             Compteur de notifications non lues
│   ├── tests.py               54 tests automatisés
│   ├── migrations/            Schéma initial
│   └── management/commands/   seed_demo.py
├── templates/                 gabarits de base, d'inscription et de cours
├── static/css/style.css       Système de conception responsive unique
└── docs/                      Exigences, conception, rapport de tests, notes
```

# Modèle de données

## Entités

| Modèle | Rôle | Champs clés et contraintes |
|---|---|---|
| `User` | Utilisateur personnalisé avec un rôle | `username` unique, mot de passe haché, `role` parmi admin/enseignant/étudiant, `is_active` ; un superutilisateur est forcé au rôle administrateur |
| `Course` | Cours enseigné | `code` unique, titre, description, clé étrangère `teacher` (`PROTECT`), `is_published`, `open_enrollment` |
| `Enrollment` | Inscription d'un étudiant à un cours | Clés étrangères vers l'étudiant et le cours ; `UNIQUE(student, course)` |
| `Material` | Ressource du cours | Clé étrangère cours, titre, description, fichier facultatif, URL externe facultative ; le formulaire exige au moins un fichier ou un lien |
| `MaterialCompletion` | Support marqué comme terminé par un étudiant | Clés étrangères vers l'étudiant et le support ; `UNIQUE(student, material)` |
| `Assignment` | Devoir noté | Clé étrangère cours, titre, description, `due_date`, `max_grade >= 1` |
| `Submission` | Travail d'un étudiant pour un devoir | Clés étrangères vers le devoir et l'étudiant ; fichier, nom d'origine, commentaire, date de soumission, indicateur de retard, note nullable, commentaires, date de notation ; `UNIQUE(assignment, student)` |
| `Announcement` | Actualité du cours | Clé étrangère cours, auteur, titre, contenu, date de création |
| `Notification` | Message dans l'application | Clé étrangère utilisateur, message, lien facultatif, indicateur de lecture, date de création |

## Relations

```text
User 1 ---- * Course            (enseignant ; PROTECT)
User * ---- * Course            (via Enrollment ; CASCADE sur le cours)
Course 1 -- * Material 1 ---- * MaterialCompletion * ---- 1 User
Course 1 -- * Assignment 1 -- * Submission * ---- 1 User
Course 1 -- * Announcement * ---- 1 User   (auteur)
User 1 ---- * Notification
```

Le diagramme de classes UML correspondant se trouve à l'annexe D.2 et le diagramme entité-association à l'annexe D.4 ; le schéma relationnel complet est dans `docs/02-design.md`.

## Règles d'intégrité

- Un étudiant ne peut pas s'inscrire deux fois au même cours (contrainte d'unicité en base).
- Un étudiant a au plus une soumission par devoir ; une nouvelle soumission met à jour cette ligne.
- Un support ne peut être marqué terminé qu'une seule fois par étudiant.
- Les codes de cours sont uniques.
- La suppression d'un cours entraîne la suppression en cascade de ses inscriptions, supports, devoirs, soumissions et annonces.
- Un enseignant propriétaire de cours ne peut pas être supprimé tant que ces cours existent (`PROTECT`).
- Une note doit être comprise entre `0` et `max_grade` ; `max_grade` doit être au moins 1.
- Une soumission notée est verrouillée contre toute modification ultérieure par l'étudiant.
- L'inscription publique ne peut jamais créer un enseignant ou un administrateur.

# Processus clés

| Processus | Étapes principales | Règles appliquées |
|---|---|---|
| Inscription | Le visiteur saisit un nom d'utilisateur, un nom, un e-mail et un mot de passe | Rôle fixé à étudiant ; confirmation du mot de passe et validateurs Django ; connexion automatique |
| Création de cours | L'enseignant crée un cours, modifie les détails, le publie | Modification réservée au propriétaire ; code unique ; brouillons masqués aux étudiants |
| Inscription à un cours | L'étudiant recherche dans le catalogue et s'inscrit | Le cours doit être publié et `open_enrollment` doit être vrai ; doublon empêché |
| Supports | L'enseignant téléverse un fichier ou ajoute un lien ; l'étudiant le marque terminé | Fichier ou lien obligatoire ; extension et taille vérifiées ; terminaison idempotente/bascule |
| Soumission | L'étudiant téléverse un fichier avant ou après la date limite | Doit être inscrit et le cours publié ; fichier obligatoire ; indicateur de retard si dépassement ; travail noté verrouillé |
| Notation | L'enseignant ouvre le devoir, télécharge le travail, saisit la note et les commentaires | Seulement l'enseignant propriétaire ou l'admin ; note entre 0 et max ; étudiant notifié ; horodatage enregistré |
| Annonce | L'enseignant publie une actualité pour un cours | Seulement l'enseignant propriétaire ou l'admin ; étudiants inscrits notifiés |
| Notification | Le système crée des messages pour les utilisateurs concernés | Insertion en masse ; compteur non lu dans la navigation ; tout marquer comme lu sur la page des notifications |

## Séquence de soumission et de notation

![Séquence de soumission et de notation.](docs/figures/sequence.png){width=100%}

Le même flux est représenté avec ses points de décision dans le diagramme d'activité de l'annexe D.3.

## Calcul de la progression

`Course.progress_for(student)` compte :

- les supports que l'étudiant a terminés, plus
- les devoirs pour lesquels l'étudiant a une soumission,

divisés par le nombre total de supports et de devoirs du cours. Le résultat est arrondi à un pourcentage entier. Un cours sans support ni devoir renvoie `0` au lieu de diviser par zéro. La liste des étudiants de l'enseignant et le tableau de bord de l'étudiant utilisent la même méthode : les deux côtés voient donc le même chiffre.

## Notifications

Les notifications sont créées par `notify(users, message, link)`, qui utilise `bulk_create`. Événements notifiés :

- nouveau support, devoir ou annonce → étudiants inscrits ;
- nouvelle soumission → enseignant propriétaire ;
- nouvelle note → l'étudiant ;
- nouvelle inscription → l'enseignant propriétaire.

La barre de navigation affiche un badge non lu via `elearning/context.py` ; la page des notifications liste les 50 dernières et marque tout comme lu lors d'un POST.

# Décisions de conception et compromis

| Décision | Justification | Compromis |
|---|---|---|
| Monolithe Django, sans SPA | Moins de pièces mobiles ; authentification, formulaires, CSRF et ORM intégrés ; soutenance orale plus simple | Moins interactif qu'un frontend JavaScript |
| SQLite | Aucune configuration, relationnel, portable pour une démonstration | Inadapté à une forte concurrence ou aux écritures de production |
| `User` personnalisé avec un champ `role` | Un compte, un rôle ; vérifications simples ; pas de table de profil séparée | Moins flexible qu'un modèle RBAC complet |
| Inscription publique réservée aux étudiants | Empêche l'élévation de privilèges via le formulaire public | Les enseignants doivent être créés par un administrateur |
| Aides d'autorisation côté serveur | La sécurité ne peut pas dépendre de boutons masqués | Chaque nouvelle vue doit penser à utiliser les aides |
| Les soumissions en retard sont signalées, pas bloquées | Choix pédagogique : l'enseignant décide de la pénalité | L'enseignant doit remarquer l'indicateur de retard |
| Les soumissions notées sont verrouillées | Protège l'intégrité d'une note enregistrée | L'étudiant ne peut pas corriger un fichier après notation sans action de l'enseignant |
| Noms de fichiers aléatoires + téléchargements contrôlés | Le travail téléversé n'est ni devinable ni directement accessible | Django doit diffuser les fichiers ; pas de CDN/déport |
| Notifications dans l'application plutôt que par e-mail | Aucune dépendance SMTP, fonctionne hors ligne pour la démonstration | Les utilisateurs doivent se connecter pour voir les nouveautés |
| Une seule feuille CSS | Design cohérent et aucune étape de build | Moins d'outillage de composants qu'un framework |

# Sécurité et confidentialité

| Contrôle | Mise en œuvre | Vérification |
|---|---|---|
| Stockage des mots de passe | Hacheur PBKDF2 de Django ; aucun mot de passe en clair | Tests d'authentification ; test de mot de passe haché |
| Authentification | `login_required` sur les vues privées ; vues d'authentification Django | Tests de redirection anonyme |
| Autorisation par rôle | Décorateur `role_required(...)` | Étudiant → pages admin/enseignant : `403` ; enseignant → admin : `403` |
| Autorisation par objet | `owned_course` et `accessible_course` | Isolation entre enseignants, cours brouillon/non inscrit : `403`, notation par un non-propriétaire refusée |
| CSRF | `CsrfViewMiddleware` ; les formulaires POST incluent un jeton | Test d'application CSRF |
| Méthodes modifiant l'état | `@require_POST` sur les actions de bascule, suppression, inscription, désinscription et terminaison | Un GET sur une vue modifiante renvoie `405` |
| XSS | Échappement automatique des gabarits Django ; pas de `safe` sur le contenu utilisateur | Revue des formulaires et gabarits |
| Clickjacking | `X_FRAME_OPTIONS = "DENY"` | Configuration |
| Cookies de session | `SESSION_COOKIE_HTTPONLY = True` ; cookies sécurisés quand `DEBUG=0` | Configuration |
| Validation des fichiers | Liste blanche d'extensions, limite de 10 Mo, nom UUID aléatoire sur disque | `.exe` refusé, fichier trop volumineux refusé, nom d'origine conservé uniquement en métadonnée |
| Confidentialité des fichiers | `MEDIA_ROOT` non exposé par URL ; les téléchargements vérifient l'accès au cours/à la soumission | Tests de confidentialité des supports/soumissions |
| Injection SQL | Paramétrage de l'ORM Django ; pas de SQL brut | Revue de code |
| Auto-protection de l'admin | Impossible de désactiver ou rétrograder son propre compte | Règle de modification admin |
| Secrets | `DJANGO_SECRET_KEY` depuis l'environnement ; clé aléatoire générée en développement si absente ; `.env` ignoré | `.env.example`, `.gitignore` |
| IDOR | Chaque récupération d'objet est suivie d'une vérification de propriété/accès | Tests d'accès par rôle |

**Non couvert par l'implémentation actuelle :** limitation de débit, authentification à deux facteurs, vérification par e-mail, réinitialisation du mot de passe, analyse antivirus/contenu, en-têtes de sécurité au-delà de ceux listés, terminaison HTTPS et liste de contrôle de déploiement en production (`check --deploy`). Ce sont des étapes pertinentes pour un vrai déploiement, mais elles sortent du périmètre de la démonstration pédagogique.

# Interface utilisateur et routes

L'interface est rendue côté serveur et responsive. Une seule feuille CSS définit la mise en page, les cartes, les tableaux, les formulaires, les boutons, les messages d'alerte et un point de rupture mobile. Les principaux écrans sont :

- Page d'accueil avec nombre de cours et actions de connexion/inscription.
- Pages de connexion et d'inscription étudiante.
- Trois tableaux de bord adaptés aux rôles.
- Catalogue de cours avec recherche et actions d'inscription.
- Page de détail d'un cours avec supports, devoirs, annonces et progression.
- Formulaires de cours, support, devoir, annonce, soumission et notation.
- Page « Mes notes » de l'étudiant et page des notifications.
- Liste des utilisateurs, formulaire utilisateur et vue de tous les cours pour l'administrateur.

L'application expose **30 routes** dans `elearning/urls.py`, regroupées par rôle. Elles couvrent l'authentification publique, les tableaux de bord par rôle, la gestion des utilisateurs par l'administrateur, les opérations de cours/contenu/notation des enseignants sous `/teach/`, les opérations de catalogue/soumission/notes des étudiants et les téléchargements contrôlés. L'annexe A liste toutes les routes.

# Tests et vérification

## Stratégie

La suite utilise `TestCase` de Django, qui crée une base de test isolée et exerce le vrai routage URL, les vues, les formulaires, les permissions et les contraintes ORM. La couche de sécurité n'est pas mockée. Les tests sont regroupés par préoccupation :

| Classe de test | Tests | Objet |
|---|---:|---|
| `AuthTests` | 6 | Inscription, connexion/déconnexion, hachage du mot de passe, rôle étudiant uniquement, redirection anonyme |
| `RoleAccessTests` | 11 | Isolation des rôles, propriété, accès brouillon/non inscrit, CSRF, GET sur vues POST, tableaux de bord |
| `CourseTests` | 8 | Création de cours, code en double, bascule de publication, visibilité du catalogue, règles d'inscription |
| `MaterialAndProgressTests` | 6 | Permissions de téléversement/téléchargement, règle fichier-ou-lien, rejet extension/taille, transitions de progression |
| `AssignmentAndGradeTests` | 13 | Création, date limite, soumission/re-soumission, indicateur de retard, bornes de notation, verrouillage, confidentialité |
| `AnnouncementTests` | 3 | Restrictions d'auteur, notification aux inscrits uniquement, marquage comme lu |
| `DatabaseConstraintTests` | 7 | Unicité inscription/soumission/terminaison/code, cascade, `PROTECT`, rôle superutilisateur |
| **Total** | **54** | |

## Résultat d'exécution

Commande exécutée depuis la racine du projet le **6 décembre 2026** :

```bash
python manage.py test
```

```text
Found 54 test(s).
System check identified no issues (0 silenced).
Ran 54 tests in 34.600s

OK
```

Environnement : Windows, Python 3.10.11, Django 5.2.20, SQLite. La suite est plus lente qu'une suite de tests unitaires pure parce que les mots de passe sont réellement hachés et que la base est réellement créée puis détruite.

## Test manuel rapide

Un test HTTP manuel antérieur, consigné dans `docs/03-test-report.md`, a confirmé :

- `migrate` et `seed_demo` se terminent correctement ;
- la page d'accueil renvoie `200` ;
- la connexion étudiant renvoie `302` et la cible de redirection fonctionne ;
- le tableau de bord, le catalogue, la page de cours et les notes renvoient `200` ;
- `/manage/users/` en tant qu'étudiant renvoie `403`.

## Non exécuté

Les vérifications suivantes n'ont pas été réalisées et sont indiquées honnêtement dans le rapport de tests :

- Inspection visuelle dans de vrais navigateurs et sur un téléphone physique (le CSS est responsive par construction, pas audité visuellement).
- Audit d'accessibilité (WCAG), matrice multi-navigateurs et tests de charge/performance.
- Durcissement de production (`DEBUG=0`, HTTPS, `check --deploy`, en-têtes de proxy sécurisés).
- Analyse antivirus/contenu des fichiers téléversés.

# Guide d'installation et de démonstration

## Prérequis

- Python 3.10 ou plus récent.
- `pip`.
- Aucun serveur de base de données : SQLite est créé automatiquement.

## Windows

```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo --password "YourDemoPassword1!"
python manage.py runserver
```

## Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo --password "YourDemoPassword1!"
python manage.py runserver
```

Ouvrir <http://127.0.0.1:8000/>. La commande d'initialisation crée les comptes de démonstration et des cours d'exemple. Si aucun `--password` n'est fourni, un mot de passe aléatoire est généré et affiché une seule fois. Si les comptes existent déjà, la commande laisse leurs mots de passe inchangés.

## Comptes de démonstration

| Identifiant | Rôle | Remarques |
|---|---|---|
| `admin` | Administrateur | Également superutilisateur Django |
| `teacher1` | Enseignant | Possède AI101 et le brouillon NLP301 |
| `teacher2` | Enseignant | Possède DB201 |
| `student1` … `student4` | Étudiants | `student1`–`student3` sont inscrits à AI101 ; `student1` est aussi inscrit à DB201 |

Utiliser le mot de passe passé à `seed_demo` (ou celui affiché par la commande). Tous les comptes de démonstration partagent ce mot de passe jusqu'à modification.

## Scénario de démonstration en cinq minutes

1. **Enseignant :** se connecter en `teacher1` ; ouvrir **AI101** ; ajouter un support ; créer un devoir ; publier une annonce.
2. **Étudiant :** se connecter en `student4` ; ouvrir le catalogue ; s'inscrire à AI101 ; marquer un support comme terminé ; soumettre le devoir et observer la barre de progression.
3. **Enseignant :** ouvrir le devoir ; consulter la soumission ; saisir une note et des commentaires.
4. **Étudiant :** ouvrir **Mes notes** et la cloche de notifications pour voir la note et les commentaires.
5. **Administrateur :** se connecter en `admin` ; créer un compte enseignant ou changer un rôle ; montrer qu'un étudiant ne peut pas ouvrir `/manage/users/`.

## Réinitialiser la démonstration

```bash
# Arrêter le serveur : supprime la base locale et media/.
rm db.sqlite3
rm -rf media
python manage.py migrate
python manage.py seed_demo --password "YourDemoPassword1!"
```

Sur PowerShell, utiliser `Remove-Item db.sqlite3` et `Remove-Item -Recurse media` au lieu de `rm`.

# Limites et perspectives

| Limite | Impact | Étape recommandée |
|---|---|---|
| SQLite uniquement | Correct pour une démonstration ; pas pour des écritures concurrentes en production | Passer à PostgreSQL ; changement de configuration et migrations |
| Pas d'e-mail | Les utilisateurs doivent se connecter pour voir les notifications ; pas de réinitialisation de mot de passe | Ajouter SMTP/e-mail transactionnel et des vues de réinitialisation |
| Pas de quiz/forum | La communication est unidirectionnelle (annonces) plus les commentaires | Ajouter des quiz et un forum de cours si nécessaire pédagogiquement |
| Vérification des fichiers limitée à l'extension + taille | Un fichier malveillant avec une extension autorisée pourrait passer | Ajouter l'analyse du contenu et un antivirus ; restreindre par rôle |
| Pas d'audit visuel/accessibilité | La mise en page responsive peut poser problème sur certains appareils ou technologies d'assistance | Tests navigateur/appareil et audit WCAG 2.2 AA |
| Pas de durcissement production | `DEBUG` est actif par défaut ; pas de HTTPS/proxy | Ajouter les réglages de production, `check --deploy`, HTTPS et en-têtes sécurisés |
| Pas de limitation de débit/2FA | Résistance limitée au force brute et au bourrage d'identifiants | Ajouter une limitation et 2FA optionnelle pour les comptes staff |
| Pas d'API | Intégrations et clients mobiles non pris en charge | Ajouter une API REST avec permissions si nécessaire |
| Pas de tâches en arrière-plan | Les notifications sont synchrones et uniquement dans l'application | Ajouter une file de tâches pour l'e-mail et les traitements lourds |
| Pas de journal d'audit | Les changements administratifs ne sont pas historisés | Ajouter une piste d'audit en ajout seul pour les rôles et les notes |

Une feuille de route raisonnable est : (1) réglages de production et PostgreSQL, (2) notifications e-mail et réinitialisation du mot de passe, (3) accessibilité et tests navigateur, (4) analyse de contenu et limitation de débit, puis (5) quiz/forum/API comme extensions pédagogiques optionnelles.

# Contenu du livrable et dépôt

| Livrable | Emplacement | Objet |
|---|---|---|
| Rapport de projet (Markdown) | `RAPPORT-PROJET.md` | Source modifiable de ce document |
| Rapport de projet (PDF) | `Rapport-Projet-PFEL.pdf` | Rapport prêt à remettre à l'enseignante |
| Code de l'application | `config/`, `elearning/`, `templates/`, `static/` | Le projet Django |
| Tests automatisés | `elearning/tests.py` | 54 tests couvrant authentification, rôles, cours, fichiers, notation et contraintes |
| Initialisation de démonstration | `seed_demo.py` | Commande Django ; comptes et cours d'exemple reproductibles |
| Analyse des exigences | `docs/01-requirements.md` | Acteurs, F1–F16, N1–N7, hypothèses |
| Document de conception | `docs/02-design.md` | UML, ERD, schéma, architecture, séquence et activité |
| Sources des diagrammes | `docs/figures/` | Sources Mermaid/SVG et images rendues utilisées dans ce rapport |
| Rapport de tests | `docs/03-test-report.md` | Tests exécutés et zones explicitement non testées |
| Notes de présentation | `docs/04-presentation-notes.md` | Questions probables et réponses pour l'oral |
| Guide d'installation/démonstration | `README.md` | Démarrage rapide, scénario de démonstration et limites |
| Exemple de configuration | `.env.example` | Clé secrète, indicateur de debug, hôtes autorisés ; aucun identifiant réel |

**Dépôt :** <https://github.com/aimenachraff-jpg/pfel>

```bash
git clone https://github.com/aimenachraff-jpg/pfel.git
cd pfel
python -m venv venv
# Windows : .\venv\Scripts\activate
# Linux/macOS : source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo --password "YourDemoPassword1!"
python manage.py runserver
```

**Exclus du contrôle de version :** `venv/`, `db.sqlite3`, `media/`, `.env`, `__pycache__/` et `*.pyc`. La base et les fichiers téléversés sont des états locaux ; la commande d'initialisation recrée la démonstration. Aucun secret réel n'est commité ; `.env.example` ne contient que des valeurs fictives.

# Conclusion

PFEL atteint l'objectif central du sujet : il donne à un établissement unique un processus cohérent et basé sur les rôles pour les cours, les supports, les devoirs, la notation et le suivi des apprentissages. L'implémentation est assez petite pour être comprise de bout en bout, mais elle ne sacrifie pas l'essentiel : autorisation côté serveur, diffusion privée des fichiers, validation, intégrité relationnelle et tests automatisés.

Le projet est **prêt à être démontré localement** et **prêt à être remis** sous forme de code source et de rapport. Ses principales limites sont assumées : SQLite, notifications dans l'application, absence d'e-mail/quiz/forum et absence de durcissement production. Elles sont documentées plutôt que cachées, et chacune a une prochaine étape claire.

# Références

- Documentation Django : <https://docs.djangoproject.com/>
- Authentification et permissions Django : <https://docs.djangoproject.com/en/5.2/topics/auth/>
- OWASP Top 10 : <https://owasp.org/www-project-top-ten/>
- WCAG 2.2 : <https://www.w3.org/TR/WCAG22/>
- Exigences, conception et rapport de tests du projet : `docs/01-requirements.md`, `docs/02-design.md`, `docs/03-test-report.md`

```{=latex}
\appendix
```

# Plan des routes

Toutes les routes ci-dessous sont définies dans `elearning/urls.py` ; `config/urls.py` monte également l'administration Django à `/django-admin/`. Voici le plan complet (30 routes applicatives).

**Public et authentification**

- `GET /` — page d'accueil publique.
- `GET/POST /login/` — connexion Django.
- `POST /logout/` — déconnexion Django.
- `GET/POST /register/` — inscription publique d'un étudiant.

**Authentifié partagé**

- `GET /dashboard/` — tableau de bord adapté au rôle.
- `GET/POST /notifications/` — liste des notifications ; un POST marque tout comme lu.
- `GET /courses/<id>/` — détail d'un cours pour un administrateur, l'enseignant propriétaire ou un étudiant inscrit à un cours publié.

**Administrateur**

- `GET /manage/users/` — liste et recherche des utilisateurs.
- `GET/POST /manage/users/new/` — créer un utilisateur.
- `GET/POST /manage/users/<id>/edit/` — modifier le rôle et le statut.
- `GET /manage/courses/` — tous les cours.

**Enseignant (et administrateur)**

- `GET/POST /teach/courses/new/` — créer un cours.
- `GET/POST /teach/courses/<id>/edit/` — modifier un cours possédé.
- `POST /teach/courses/<id>/toggle/` — publier/dépublier.
- `GET /teach/courses/<id>/students/` — étudiants inscrits et progression.
- `GET/POST /teach/courses/<id>/materials/new/` — ajouter un support.
- `POST /teach/materials/<id>/delete/` — supprimer un support.
- `GET/POST /teach/courses/<id>/assignments/new/` — créer un devoir.
- `GET /teach/assignments/<id>/` — liste des soumissions et moyenne.
- `POST /teach/assignments/<id>/delete/` — supprimer un devoir.
- `GET/POST /teach/submissions/<id>/grade/` — noter une soumission.
- `GET/POST /teach/courses/<id>/announce/` — publier une annonce.

**Étudiant**

- `GET /catalog/` — catalogue des cours publiés avec recherche.
- `POST /courses/<id>/enroll/` — s'inscrire à un cours ouvert et publié.
- `POST /courses/<id>/unenroll/` — quitter un cours.
- `GET /grades/` — notes, commentaires et travaux en attente.
- `POST /materials/<id>/complete/` — basculer la terminaison d'un support.
- `GET/POST /assignments/<id>/submit/` — soumettre ou re-soumettre un travail.

**Fichiers**

- `GET /files/material/<id>/` — téléchargement contrôlé d'un support.
- `GET /files/submission/<id>/` — téléchargement contrôlé d'une soumission.

# Traçabilité exigences-tests

| Exigence | Couverture principale par les tests |
|---|---|
| F1 Inscription/connexion/déconnexion | `AuthTests` — inscription, rôle forcé, connexion/déconnexion, mauvais mot de passe, redirection anonyme |
| F2 Administration utilisateurs/rôles | `RoleAccessTests`, `DatabaseConstraintTests` — accès admin uniquement, rôle superutilisateur, auto-protection |
| F3 Liste de tous les cours | `RoleAccessTests` — accès à la page admin |
| F4 Création/modification/publication de cours | `CourseTests` — création par le propriétaire, code en double, bascule de publication, visibilité des brouillons |
| F5 Supports | `MaterialAndProgressTests` — règle fichier/lien, rejet extension/taille, permission de téléchargement |
| F6 Devoirs | `AssignmentAndGradeTests` — création, validation de la date limite, suppression |
| F7 Annonces | `AnnouncementTests` — publication et restriction de rôle |
| F8 Étudiants et progression | `CourseTests`, `MaterialAndProgressTests` — liste des étudiants et transitions de progression |
| F9 Catalogue/recherche | `CourseTests` — catalogue publié uniquement, recherche |
| F10 Inscription/désinscription | `CourseTests` — inscription en double, refus cours fermé/brouillon |
| F11 Terminaison des supports | `MaterialAndProgressTests` — progression 0→50→100→50 |
| F12 Soumission/re-soumission | `AssignmentAndGradeTests` — fichier obligatoire, pas de doublon, indicateur de retard, refus non inscrit |
| F13 Notation | `AssignmentAndGradeTests` — bornes, propriétaire uniquement, commentaires, verrouillage |
| F14 Visibilité notes/progression | `AssignmentAndGradeTests`, `MaterialAndProgressTests` — vue étudiant et notifications |
| F15 Notifications | `AnnouncementTests`, `AssignmentAndGradeTests` — inscrits uniquement, notification de note, marquage comme lu |
| F16 Tableaux de bord | `RoleAccessTests` — rendu des tableaux de bord par rôle |

# Notes pour la soutenance orale

- **Pourquoi Django + SQLite ?** Authentification, ORM, CSRF et migrations intégrés ; une seule dépendance ; intégrité relationnelle ; portable. En production, on remplacerait `DATABASES` par PostgreSQL.
- **Comment les rôles sont-ils appliqués ?** `role_required` plus `owned_course` / `accessible_course` au niveau de l'objet ; les gabarits ne font que masquer les contrôles. Les tests prouvent les `403`.
- **Pourquoi ne peut-on pas s'inscrire comme enseignant ?** Le formulaire public ne lit jamais `role` ; `RegisterForm.save()` force `STUDENT` ; un test le vérifie.
- **Comment les téléversements sont-ils sécurisés ?** Liste blanche d'extensions, limite de 10 Mo, noms UUID aléatoires, fichiers hors des URL publiques, `FileResponse` contrôlé.
- **Comment la progression est-elle calculée ?** `Course.progress_for` : supports terminés plus devoirs soumis, divisés par le total, arrondi.
- **Pourquoi signaler le retard au lieu de bloquer ?** Choix pédagogique : l'enseignant décide de la pénalité ; la plateforme enregistre le fait.
- **Pourquoi des contraintes d'unicité ?** Intégrité au niveau de la base, même en cas de bug applicatif : pas de double inscription, soumission ou terminaison.
- **Qu'est-ce qui n'est pas implémenté ?** Chat/forum, quiz, e-mail, réinitialisation de mot de passe, analyse antivirus, durcissement production. La section 14 liste les prochaines étapes : PostgreSQL, notifications e-mail, accessibilité et tests navigateur, analyse de contenu, puis quiz/forum/API.

```{=latex}
\clearpage
```

# Diagrammes UML de conception

## Diagramme des cas d'utilisation

![Vue des cas d'utilisation : acteurs et objectifs.](docs/figures/use-case.png){width=100%}

Le diagramme présente les quatre acteurs et leurs principaux objectifs. Les objectifs de l'étudiant couvrent le cycle d'apprentissage ; ceux de l'enseignant couvrent la diffusion du cours et la notation ; l'administrateur supervise les comptes et les cours. Tous les rôles authentifiés reçoivent également des notifications pour les événements du cours (F15, section 8.3). Les spécifications détaillées des cas d'utilisation se trouvent dans `docs/02-design.md`.

```{=latex}
\clearpage
```

## Diagramme de classes

![Diagramme de classes du domaine (attributs et méthodes clés).](docs/figures/class.png){width=100%}

Le diagramme de classes reflète les modèles Django, y compris les multiplicités et les relations de propriété. La section 7.1 liste les colonnes et contraintes correspondantes.

```{=latex}
\clearpage
```

## Diagramme d'activité

![Processus de soumission et de notation avec points de décision.](docs/figures/activity.png){width=50%}

Le diagramme d'activité développe le diagramme de séquence avec les branches de validation : fichier absent ou invalide, soumission en retard et note hors bornes. Chaque chemin d'échec ramène l'utilisateur au formulaire avec un message explicatif.

```{=latex}
\clearpage
```

## Diagramme entité-association

![Diagramme entité-association relationnel.](docs/figures/erd.png){width=90%}

L'ERD montre les neuf tables et leurs cardinalités. Les clés étrangères mettent en œuvre les relations listées à la section 7.2 ; les contraintes d'unicité mettent en œuvre les règles d'intégrité de la section 7.3.

# Couverture du sujet du TP

Le tableau met en correspondance les six objectifs du sujet du TP avec les artefacts livrés.

| # | Objectif du sujet | Où il est traité |
|:--|:---------------------|:----------------------------------------|
| 1 | Analyser les besoins fonctionnels et non fonctionnels | Sections 2, 4 et 5 ; `docs/01-requirements.md` |
| 2 | Identifier les acteurs et les cas d'utilisation | Section 3 ; annexe D.1 ; spécifications dans `docs/02-design.md` |
| 3 | Élaborer les diagrammes UML nécessaires | Annexes D.1 à D.4 (cas d'utilisation, classes, activité, ERD) ; diagramme de séquence section 8.1 |
| 4 | Concevoir un modèle relationnel de données | Section 7 (entités, relations, intégrité) ; schéma dans `docs/02-design.md` |
| 5 | Développer une application web adaptée aux rôles | Sections 6, 9, 10 et 11 ; code source dans le dépôt |
| 6 | Tester et valider les fonctionnalités | Section 12 ; 54 tests automatisés ; `docs/03-test-report.md` |
