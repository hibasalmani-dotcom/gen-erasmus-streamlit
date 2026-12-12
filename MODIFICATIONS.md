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
- Les PDF de démonstration cités par `02_donnees_et_tests.sql` n'existent pas dans `secure_uploads/` :
  le responsable voit « Document indisponible » pour ces pièces (les PDF déposés par l'étudiant fonctionnent).
- `db.py` n'a pas de transaction multi-requêtes : créer un établissement ou un compte se fait en 2 INSERT.
  Les champs sont contrôlés avant ; en cas d'échec du 2e INSERT, le compte est désactivé (suppression interdite, RG17).
- La vue réelle expose `capacite_totale` (le blueprint écrit `places`) : le code suit la vue du dépôt.

## Mise à jour : page de connexion alignée sur la maquette (blueprint p. 26-27)

- Logo : icône de globe, « Erasmus » en bleu clair (version claire et version saphir).
- Illustration : carte d'Europe en points, villes partenaires reliées à Kénitra (dessin approché, à remplacer par le SVG d'origine).
- Textes : paragraphe sous l'accroche, texte d'introduction du formulaire, exemple prenom.nom@gen-erasmus.ma, note vers le README.
- Les autres pages ne sont pas encore comparées une à une avec le blueprint.
