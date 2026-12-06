# PFEL — Plateforme d'apprentissage en ligne (Django)

Projet universitaire du **Master 2 IAA (2026)**, module **PFEL**, réalisé sous la responsabilité de **Mme Bendella** par **Chekalil Aimene Charef Eddine** (Groupe 1) et **Ouadaha Mustapha** (Groupe 2).

La plateforme couvre les cours, les supports, les devoirs, les notes, les annonces et le suivi de progression, avec trois rôles : administrateur, enseignant et étudiant.

## Installation et lancement

```bash
python -m venv venv && source venv/bin/activate      # Windows : venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate                              # crée db.sqlite3
python manage.py seed_demo                            # comptes de démo ; mot de passe aléatoire affiché une fois
# ou choisissez-le : python manage.py seed_demo --password "YourDemoPassword1!"
python manage.py runserver
```

Ouvrir <http://127.0.0.1:8000/>. Comptes de démonstration : `admin`, `teacher1`, `teacher2`, `student1`…`student4` (mot de passe affiché par `seed_demo`).

Pour créer votre propre administrateur : `python manage.py createsuperuser` (le rôle administrateur est attribué automatiquement).

## Configuration

Fichier `.env` facultatif (voir `.env.example`) : `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`. Sans clé secrète, une clé aléatoire est générée au démarrage (développement uniquement). Aucun identifiant réel n'est stocké dans le code.

## Tests

```bash
python manage.py test        # 54 tests, environ 35 secondes
```

Dernière exécution vérifiée : **54 tests, 0 échec, 0 erreur** (Python 3.10.11, Django 5.2.20, SQLite).

## Déploiement sur Render (depuis GitHub)

Le dépôt contient un blueprint [`render.yaml`](render.yaml) : Render installe les dépendances, collecte les fichiers statiques, applique les migrations et crée les données de démonstration.

[![Déployer sur Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/aimenachraff-jpg/pfel)

1. Se connecter à [Render](https://dashboard.render.com) avec le compte GitHub.
2. **New → Blueprint**, choisir le dépôt `pfel`, puis **Apply**.
3. Renseigner `DEMO_PASSWORD` (le mot de passe des comptes de démonstration) et valider.
4. Attendre la fin du déploiement : l'URL `https://pfel-xxxx.onrender.com` apparaît dans le tableau de bord.

Chaque `git push` sur `main` redéploie automatiquement le service. Si `DEMO_PASSWORD` est laissé vide, un mot de passe aléatoire est généré et affiché dans les logs de déploiement.

**Limites du plan gratuit :** le service s'endort après 15 minutes sans trafic (réveil en une minute environ) et son disque est éphémère. La base SQLite, les fichiers téléversés et les comptes créés sont donc réinitialisés à chaque redéploiement, redémarrage ou mise en veille ; `start.sh` recrée la base et les données de démonstration à chaque réveil. Pour conserver les données, utiliser Render Postgres (gratuit pendant 30 jours) ou un hébergement avec disque persistant.

## Scénario de démonstration (5 min)

1. `teacher1` : tableau de bord → ouvrir *AI101* → ajouter un support → créer un devoir → publier une annonce.
2. `student4` : se connecter → catalogue → s'inscrire à AI101 → marquer un support terminé → soumettre le devoir (observer la barre de progression).
3. `teacher1` : devoir → soumissions → noter avec commentaires.
4. `student4` : *Mes notes* + cloche de notifications.
5. `admin` : utilisateurs → créer un enseignant, modifier un rôle.

## Documentation

- **Rapport de projet (français) :** [`RAPPORT-PROJET.md`](RAPPORT-PROJET.md) — périmètre, architecture, modèle de données, sécurité, tests et limites.
- **Rapport PDF :** [`Rapport-Projet-PFEL.pdf`](Rapport-Projet-PFEL.pdf) — version A4 prête à remettre, avec les diagrammes de cas d'utilisation, de classes, de séquence, d'activité et le diagramme entité-association.
- `docs/01-requirements.md`, `docs/02-design.md` (UML, ERD, schéma, architecture), `docs/03-test-report.md`, `docs/04-presentation-notes.md`.
- Sources et images des diagrammes : `docs/figures/`.

Reconstruire le PDF (nécessite Pandoc + XeLaTeX) :

```powershell
.\docs\build-report.ps1
```

## Limites

Pas de messagerie privée ni de forum, pas de quiz, pas de notifications e-mail ni de réinitialisation de mot de passe ; SQLite ; les fichiers téléversés sont contrôlés par extension et taille uniquement. Le rapport de tests (`docs/03-test-report.md`) précise ce qui a été testé et ce qui ne l'a pas été.
