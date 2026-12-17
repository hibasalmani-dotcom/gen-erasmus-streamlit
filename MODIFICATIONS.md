# Modifications pour atteindre le blueprint (version finale de référence)

Aucune table, aucun déclencheur, aucune procédure n'a été modifié. Les changements portent sur
l'interface, comme le dit le blueprint : « refonte graphique et ergonomique seulement ».

| Fichier | Membre | Changement |
|---|---|---|
| `app/app.py` | M2 | CSS commun (charte saphir), logo et illustration SVG, page de connexion en 2 panneaux, barre latérale (carte utilisateur, rattachement, déconnexion), icônes Material, relecture de l'affectation du responsable à chaque exécution |
| `app/pages/etudiant/offres.py` | M3 | **Nouveau** : catalogue (4 indicateurs, filtres Pays/Domaine, cartes de destination avec drapeau, jauge de places), fenêtre de confirmation avec contrôles RG1/RG14, INSERT de la candidature |
| `app/pages/etudiant/dossiers.py` | M3 | **Nouveau** : 4 onglets (candidatures + historique, pièces PDF + remplacement via `sp_remplacer_document`, mobilité en étapes, profil) |
| `app/pages/admin/dashboard.py` | M5 | **Nouveau** : 4 `st.metric`, suivi des offres (`ProgressColumn`), 2 graphiques |
| `app/pages/admin/etablissements.py` | M5 | **Nouveau** : onglets Établissements (liste, ajout) et Offres (liste, publier, modifier) |
| `app/pages/admin/utilisateurs.py` | M5 | **Nouveau** : onglets Comptes (activer/désactiver), Créer un compte (bcrypt), Affectations |
| `app/pages/responsable/*.py` | M4 | Logique **inchangée**. En-tête de la charte, titres de section, statuts en français, nom de l'étudiant au lieu de son identifiant |
| `requirements.txt` | M1 | `streamlit>=1.68,<2` |
| `docker-compose.yml` | M1 | 3 variables `STREAMLIT_THEME_*` (point « à trancher » du blueprint) |

## Ce qui reste à faire ou à vérifier

- **Rendu visuel non vérifié dans un navigateur** (pas de navigateur dans mon environnement). Le code des pages
  a été exécuté, mais pas le rendu des CSS : à regarder sur `localhost:8501` et à ajuster si besoin.
- Le CSS est reconstruit à partir du PDF (le fichier texte annoncé n'était pas joint) : de petits écarts sont possibles.
- Le logo et l'illustration SVG sont des versions simples faites ici (le blueprint ne donne que `...`) : à remplacer.
- Pages du Membre 4 : seul l'habillage est repris. Les onglets « À planifier / Suivi des mobilités », la chronologie,
  les étapes et la fenêtre de contrôle du blueprint ne sont pas encore faits.
- ~~Les PDF de démonstration cités par `02_donnees_et_tests.sql` n'existent pas dans `secure_uploads/`~~ :
  **corrigé** (voir « Mise à jour : téléchargements » en fin de fichier).
- `db.py` n'a pas de transaction multi-requêtes : créer un établissement ou un compte se fait en 2 INSERT.
  Les champs sont contrôlés avant ; en cas d'échec du 2e INSERT, le compte est désactivé (suppression interdite, RG17).
- La vue réelle expose `capacite_totale` (le blueprint écrit `places`) : le code suit la vue du dépôt.

## Mise à jour : page de connexion alignée sur la maquette (blueprint p. 26-27)

- Logo : icône de globe, « Erasmus » en bleu clair (version claire et version saphir).
- Illustration : carte d'Europe en points, villes partenaires reliées à Kénitra (dessin approché, à remplacer par le SVG d'origine).
- Textes : paragraphe sous l'accroche, texte d'introduction du formulaire, exemple prenom.nom@gen-erasmus.ma, note vers le README.
- Les autres pages ne sont pas encore comparées une à une avec le blueprint.

## Mise à jour : téléchargements (décembre 2026)

Objectif : rendre réellement fonctionnels tous les boutons de téléchargement existants, sans toucher au design,
à la navigation, à la base de données ni aux fonctionnalités qui marchaient déjà. Aucun bouton n'a été ajouté.

### Inventaire des boutons de téléchargement (toutes les pages, tous les profils)

| Page / profil | Bouton | Document | État avant | État après |
|---|---|---|---|---|
| Candidatures / Responsable | « PDF » sur chaque pièce | Pièce justificative (`DOCUMENT.chemin`) | « Document indisponible » pour les 5 pièces de démonstration : fichiers absents | Fonctionnel : PDF servi, droits vérifiés en base |
| Tableau de bord / Admin | « Download as CSV » (barre d'outils native du tableau « Suivi des offres ») | Export CSV de `v_statistiques_offres` | Inaccessible : barre d'outils rognée par le CSS commun (`overflow: hidden`) | Fonctionnel (CSV UTF-8 avec BOM, accents corrects dans Excel) |
| Tableau de bord / Admin | « Download as PNG » sur les 2 graphiques | Image du graphique | Fonctionnel | Inchangé, vérifié |

Les pages Étudiant (Offres, Mes dossiers) et les autres pages Admin et Responsable ne comportent aucun bouton de téléchargement.

### Fichiers modifiés ou ajoutés

| Fichier | Changement |
|---|---|
| `app/telechargements.py` | **Nouveau** module technique partagé : emplacement du stockage (`UPLOAD_DIR` ou `secure_uploads/`, créé au besoin), traduction sûre des chemins de la base (refus des chemins absolus et des `../`), droits relus en base à chaque téléchargement, contrôle de la signature `%PDF-`, nom de fichier lisible, régénération des pièces de démonstration |
| `app/pages/responsable/candidatures.py` | Le bouton « PDF » (même libellé, icône, largeur et clé) passe par `preparer_telechargement` ; le bloc de lecture inline est retiré |
| `app/pages/etudiant/dossiers.py` | 2 lignes : le dépôt écrit dans le même dossier que celui lu au téléchargement (`DOSSIER_UPLOADS`), la suppression d'un fichier orphelin utilise `chemin_physique`. Comportement inchangé |
| `app/app.py` | 1 règle CSS ajoutée (`[data-testid="stDataFrame"] { position: static; }`) : la barre d'outils du tableau n'est plus rognée. Rendu au repos identique au pixel près |
| `secure_uploads/cand1_sara_cv.pdf`, `cand1_sara_lm.pdf`, `cand2_youssef_cv.pdf`, `cand2_youssef_lm.pdf`, `cand3_aya_releve.pdf` | **Nouveaux** : les 5 pièces citées par `02_donnees_et_tests.sql` |
| `requirements.txt` | `reportlab>=4.0,<5` (génération des PDF ; roue pur Python) |
| `Dockerfile` | `ENV UPLOAD_DIR`, `COPY app ./app` : l'image démarre aussi sans le montage `./app` |
| `.dockerignore` | **Nouveau** : ni `.env`, ni pièces d'étudiants dans le contexte de construction |
| `.gitignore` | Exceptions pour les 5 pièces de démonstration (les dépôts réels restent exclus) |

Aucune table, aucun déclencheur, aucune procédure, aucune donnée n'a été modifié.

### Règles appliquées

- **Droits** (relus en base à chaque téléchargement, compte actif exigé) : un étudiant n'accède qu'aux pièces de
  ses propres candidatures ; un responsable qu'aux pièces des offres du partenaire qui lui est affecté (RG11) ;
  l'administrateur à aucune pièce (RG18). Un compte désactivé en cours de session perd l'accès.
- **Pièces de démonstration** : elles ne contiennent que des données déjà présentes dans la base (nom, e-mail,
  établissement, filière, offre, dates). Chacune porte la mention « Pièce de démonstration, sans valeur officielle »,
  sans cachet ni signature. Aucune note, expérience ni lettre n'est inventée. Si l'une d'elles manque
  (volume vidé, conteneur sans montage), elle est régénérée depuis la base au premier téléchargement.
- **Pièces des étudiants** : jamais fabriquées. Un fichier absent ou non PDF affiche « Document indisponible ».
- **Nom du fichier téléchargé** : `GEN-Erasmus_dossier-2_CV_Youssef-Alami_piece-3.pdf` au lieu d'un identifiant UUID.

### Mise en service

Une nouvelle dépendance (`reportlab`) impose de reconstruire l'image une fois : `docker compose up --build -d`.
La base existante est conservée : inutile de lancer `docker compose down -v`.

### Tests réalisés

Sur MySQL 8.0.46 chargé avec les deux scripts de `database/`, Streamlit 1.68, dans Chrome piloté par Playwright :

- **Module** (50 vérifications) : chemins malveillants refusés, matrice des droits pour les 8 comptes de démonstration,
  compte désactivé, pièce de démonstration supprimée ou corrompue (régénérée), pièce d'étudiant absente ou non PDF (refusée).
- **De bout en bout** (24 vérifications, clics réels) : téléchargement des 5 pièces de démonstration (PDF valides,
  bon étudiant, bonne offre), prise en charge puis téléchargement, dépôt d'un PDF par une étudiante puis téléchargement
  par le responsable (octets identiques), remplacement d'une pièce refusée (ancienne et nouvelle version téléchargeables),
  responsable non affecté sans accès, CSV de l'admin (boîte « Enregistrer sous » de Chrome et téléchargement classique),
  2 PNG des graphiques, recherche et plein écran du tableau toujours fonctionnels.
- Suite rejouée sous **Python 3.11** (version de l'image) avec `UPLOAD_DIR` et un dossier de dépôts vide (cas d'un
  conteneur sans volume) : 24/24.
- **Non-régression visuelle** : les 24 pages et onglets des deux versions ont été capturés et comparés au pixel près.
  Les pages sont identiques, sauf « Document indisponible » remplacé par le bouton « PDF » existant.

**Non testé** : la construction et le lancement réels avec `docker compose` (les images Docker Hub n'étaient pas
téléchargeables depuis l'environnement de test ; `docker compose config` est valide) ; Firefox et Safari
(le chemin de téléchargement qu'ils utilisent a été simulé dans Chrome).

### Observations hors périmètre (non modifiées)

- Les pages Admin utilisent des classes `ge-entete_titre`, `ge-section_titre`… (un seul `_`) alors que le CSS commun
  définit `ge-entete__titre` (deux `_`) : leurs en-têtes ne reçoivent pas le style de la charte.
- L'espace étudiant affiche ses pièces sans bouton pour les retélécharger : c'est un ajout d'interface possible.
