# GEN Erasmus — Gestion des mobilités internationales étudiantes

**ENSA Kénitra — Module Bases de données — Année universitaire 2026–2027**  
**Groupe G1 — Équipe 1**

> **Prototype académique — ne constitue pas une plateforme officielle Erasmus.** Ce projet est réalisé dans un cadre pédagogique pour mettre en pratique la conception, l'implémentation et la sécurisation d'une base de données MySQL.

---

## 1\. Présentation du projet

**GEN Erasmus** est un prototype de gestion des mobilités internationales étudiantes. Il permet de consulter des offres de mobilité, de déposer des candidatures et des pièces justificatives, de suivre leur traitement par les responsables de partenaires, puis de gérer les mobilités acceptées.

### Architecture 3 couches

| Couche | Technologie | Rôle |
| :---- | :---- | :---- |
| **Interface** | Streamlit (Python 3.11) | Pages web par rôle : étudiant, responsable, administrateur |
| **Logique applicative** | Python — `app/db.py` et `app/pages/` | Authentification, validation des saisies, appels SQL paramétrés, appels des procédures |
| **Données** | MySQL 8.0 | 14 tables, spécialisations `(t,e)`, 24 déclencheurs couvrant RG1 à RG19, 3 procédures transactionnelles atomiques avec verrouillage `FOR UPDATE`, vue `v_statistiques_offres` |

Le schéma implémente notamment :

- les profils exclusifs (`UTILISATEUR` → `ETUDIANT`, `RESPONSABLE`, `ADMINISTRATEUR`) ;  
- les établissements exclusifs (`ETABLISSEMENT` → `ETABLISSEMENT_ORIGINE` ou `ETABLISSEMENT_PARTENAIRE`) ;  
- le cycle de vie des candidatures et des documents ;  
- les décisions finales immuables et les mobilités ;  
- l'historisation des changements de statut.

---

## 2\. Prérequis

- **Docker Desktop** installé, avec le moteur **Linux/WSL2** actif.  
- **Git** installé.  
- Facultatif : **MySQL Workbench** pour inspecter la base.

Vérification rapide :

```sh
docker --version
docker compose version
git --version
```

---

## 3\. Installation et lancement rapide (3 commandes)

### Commande 1 — Cloner le dépôt

```sh
git clone <URL_DU_DEPOT>
cd gen-erasmus-streamlit
```

### Commande 2 — Configuration optionnelle de `.env`

Le fichier `docker-compose.yml` contient déjà des valeurs par défaut fonctionnelles pour le développement local. Cette étape est donc **facultative**.

Pour surcharger les valeurs, créer un fichier `.env` à partir du modèle :

```sh
cp .env.example .env        # Linux / macOS / Git Bash
# ou sous PowerShell :
# Copy-Item .env.example .env
```

Variables reconnues :

```dotenv
MYSQL_ROOT_PASSWORD=root_erasmus_2026
DB_NAME=gen_erasmus
DB_USER=erasmus_user
DB_PASSWORD=erasmus_pass_2026
```

&nbsp;

### Commande 3 — Démarrer la stack complète

```sh
docker compose up --build -d
```

Cette commande construit l'image Python, démarre MySQL 8.0, initialise la base avec les scripts de `database/`, puis lance Streamlit après le contrôle de santé du serveur MySQL.

| Service | Conteneur | Accès |
| :---- | :---- | :---- |
| Interface Streamlit | `gen_erasmus_app` | [http\://localhost:8501](http://localhost:8501) |
| MySQL 8.0 | `gen_erasmus_db` | `127.0.0.1:3307` |

### Réinitialisation complète de la base

Les scripts SQL ne s'exécutent qu'au **premier démarrage**, lorsque le volume `mysql_data` est vide. Pour repartir de zéro :

```sh
docker compose down -v && docker compose up --build -d
```

> ⚠️ `docker compose down -v` supprime le volume `mysql_data` et donc toutes les données présentes dans la base.

### Suivre le démarrage

```sh
docker compose logs -f db
docker compose logs -f app
```

### Connexion optionnelle avec MySQL Workbench

| Paramètre | Valeur |
| :---- | :---- |
| Hostname | `127.0.0.1` |
| Port | `3307` (port hôte mappé vers le `3306` interne) |
| Database | `gen_erasmus` |
| Utilisateur applicatif | `erasmus_user` |
| Mot de passe applicatif | `erasmus_pass_2026` |
| Utilisateur administrateur | `root` |
| Mot de passe administrateur | `root_erasmus_2026` |

---

## 4\. Comptes de démonstration

Les comptes ci-dessous sont créés par `database/02_donnees_et_tests.sql`. Tous partagent le même mot de passe : **`Passer123!`** (hash bcrypt vérifié).

| Profil | Email | Établissement associé | État | Mot de passe |
| :---- | :---- | :---- | :---- | :---- |
| Administrateur | `admin@erasmus.ma` | Administration centrale (non rattaché à un établissement) | Actif | `Passer123!` |
| Responsable | `resp.lyon@erasmus.eu` | INSA Lyon (France) — affecté | Actif | `Passer123!` |
| Responsable | `resp.barcelone@erasmus.eu` | UPC Barcelone (Espagne) — affecté | Actif | `Passer123!` |
| Responsable | `resp.munich@erasmus.eu` | Aucun établissement affecté (test RG11 — rattaché à aucun partenaire) | Actif | `Passer123!` |
| Étudiant | `sara.benali@uit.ac.ma` | ENSA Kénitra (Maroc) | Actif | `Passer123!` |
| Étudiant | `youssef.alami@uit.ac.ma` | ENSA Kénitra (Maroc) | Actif | `Passer123!` |
| Étudiant | `aya.mansouri@uit.ac.ma` | ENSA Tanger (Maroc) | Actif | `Passer123!` |
| Étudiant | `omar.tazi@uit.ac.ma` | ENSA Tanger (Maroc) | **Désactivé** (`actif = FALSE`) | `Passer123!` |

Le compte désactivé permet de tester RG17 : un étudiant inactif ne peut pas candidater.

---

## 5\. Arborescence du projet et répartition des 5 membres

### Arborescence commentée

```
gen-erasmus-streamlit/
├── .env.example                 # Modèle de variables d'environnement (optionnel)
├── .gitignore                   # Fichiers exclus du dépôt Git
├── Dockerfile                   # Image Python 3.11 + Streamlit
├── docker-compose.yml           # Services app + db, réseau erasmus_net
├── requirements.txt             # Dépendances Python
├── README.md                    # Documentation du projet
├── database/
│   ├── 01_init_gen_erasmus.sql  # Schéma : 14 tables, 24 triggers, 3 procédures, vue
│   └── 02_donnees_et_tests.sql  # Jeu de données de démonstration et contrôles
├── secure_uploads/              # Stockage local des pièces justificatives
│   └── .gitkeep
└── app/
    ├── db.py                    # Passerelle Python ↔ MySQL (requêtes paramétrées)
    ├── app.py                   # Point d'entrée Streamlit, authentification, routage
    └── pages/
        ├── etudiant/            # Espace étudiant : offres et dossiers
        ├── responsable/         # Espace responsable : candidatures et mobilités
        └── admin/               # Espace admin : dashboard, établissements, utilisateurs
```

### Répartition des rôles

| Membre | Périmètre | Fichiers / espaces principaux |
| :---- | :---- | :---- |
| **Membre 1** | Infrastructure, base de données, passerelle SQL, documentation | `database/`, `app/db.py`, `docker-compose.yml`, `Dockerfile`, `requirements.txt`, `README.md` |
| **Membre 2** | Authentification, sécurité, point d'entrée | `app/app.py`, gestion des sessions et des rôles |
| **Membre 3** | Espace Étudiant | `app/pages/etudiant/offres.py`, `app/pages/etudiant/dossiers.py` |
| **Membre 4** | Espace Responsable | `app/pages/responsable/candidatures.py`, `app/pages/responsable/mobilites.py` |
| **Membre 5** | Espace Admin et statistiques | `app/pages/admin/dashboard.py`, `etablissements.py`, `utilisateurs.py` |

### Workflow Git de l'équipe

Règle : **une branche par rôle**, synchronisation régulière depuis `main`, objectif **zéro conflit**.

```sh
# Se placer à jour sur main
git checkout main
git pull origin main

# Créer sa branche de rôle (exemple Membre 3)
git checkout -b feature/membre-3-etudiant

# Travailler, puis publier
git add .
git commit -m "feat(etudiant): ajout de la liste des offres"
git push -u origin feature/membre-3-etudiant
```

Bonnes pratiques :

- ne jamais pousser directement sur `main` ;  
- faire un `git pull --rebase origin main` avant de demander une revue ;  
- ne pas modifier les fichiers d'un autre membre sans coordination ;  
- ne jamais committer de secrets (`.env`, mots de passe réels, fichiers uploadés).

---

## 6\. Guide rapide de `app/db.py` pour l'équipe

Toutes les requêtes utilisent des paramètres `%s` : **aucune concaténation de valeurs dans le SQL**. Les fonctions publiques ferment automatiquement le curseur et la connexion.

### `fetch_all` — plusieurs lignes

```py
from db import fetch_all
offres = fetch_all("SELECT * FROM OFFRE_MOBILITE WHERE places >= %s", (2,))
# -> list[dict], vide si aucun résultat
```

### `fetch_one` — une seule ligne

```py
from db import fetch_one
utilisateur = fetch_one("SELECT * FROM UTILISATEUR WHERE email = %s", (email,))
# -> dict ou None
```

### `execute_query` — INSERT / UPDATE simple

```py
from db import execute_query
ok, resultat = execute_query("UPDATE UTILISATEUR SET prenom = %s WHERE id_utilisateur = %s", (prenom, id_utilisateur))
# -> (True, lastrowid ou message) / (False, message RG...)
```

### `call_procedure` — procédure transactionnelle

```py
from db import call_procedure
ok, resultat = call_procedure("sp_prendre_en_charge_candidature", (id_candidature, id_responsable))
# -> (True, "Procédure exécutée avec succès.") / (False, message RG...)
```

> `get_connection()` est une fonction **interne** à `app/db.py`. Les pages Streamlit doivent utiliser uniquement `fetch_all`, `fetch_one`, `execute_query` et `call_procedure`.

En cas d'erreur métier levée par un trigger (`RG1`, `RG11`, `RG13`, `RG14`, `RG15`, `RG16`, `RG17`, etc.), `execute_query` et `call_procedure` retournent `(False, message)` : le message peut être affiché directement avec `st.error(...)`.