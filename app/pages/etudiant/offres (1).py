# app/pages/etudiant/offres.py  (Membre 3)
# Catalogue des offres + candidature (RG1, RG10, RG14, RG17, RG18). Style : CSS commun de app/app.py.
import base64
import html
from datetime import date, datetime

import streamlit as st

from db import fetch_all, execute_query

e = html.escape

# CSS commun du Blueprint (partie 4.7), repris tel quel. Normalement injecté par app/app.py (Membre 2) ;
# injecté ici aussi pour que la page soit habillée même si app.py ne le fait pas. Double injection sans effet.
CSS_COMMUN = r"""
/* ============================================================================ GEN Erasmus : CSS commun (version finale de référence) Injecté une seule fois par app/app.py (Membre 2), avant pg.run(). Classes préfixées ge-, variables préfixées --ge-. ============================================================================ */
@import url("https://fonts.googleapis.com/css2?family=Sora:wght@500;600;700&family=Instrument+Sans:wght@400;500;600;700&display=swap"); :root { /* Marque */
--ge-saphir: #011245; /* barre latérale, connexion, titres */
--ge-saphir-2: #0B2263; /* surfaces posées sur le saphir */
--ge-saphir-3: #22397E; /* filets sur le saphir */
--ge-royal: #254BCF; /* boutons et actions principales */
--ge-royal-fonce: #1C3BA8; /* survol */
--ge-pastel: #E8EEFF; /* accents, éléments sélectionnés */
--ge-blanc: #FFFFFF; /* cartes et formulaires */
--ge-fond: #F5F7FC; /* arrière-plan général */
/* Texte et filets */
--ge-texte: #011245; --ge-texte-2: #4A5368; /* gris ardoise : textes secondaires */
--ge-texte-3: #6B7389; /* mentions, aides */
--ge-filet: #E3E8F3; --ge-filet-fort: #CDD5E6; --ge-surface: #F7F9FE; /* en-têtes de tableau, zones calmes */
/* Statuts uniquement */
--ge-vert: #127A55; --ge-vert-pale: #E3F4EC; --ge-rouge: #B42318; --ge-rouge-pale: #FDECEC; --ge-ambre: #93580A; --ge-ambre-pale: #FFF3DC; --ge-gris: #4A5368; --ge-gris-pale: #EEF1F7; /* Typographie */
--ge-titre: "Sora", "Segoe UI", system-ui, sans-serif; --ge-corps: "Instrument Sans", "Segoe UI", system-ui, sans-serif; /* Formes (grille de 4 px) */
--ge-r-s: 8px; --ge-r: 12px; --ge-r-l: 16px; --ge-r-xl: 20px; --ge-ombre: 0 1px 2px rgba(1, 18, 69, .04), 0 4px 14px rgba(1, 18, 69, .05); --ge-ombre-forte: 0 2px 4px rgba(1, 18, 69, .05), 0 12px 32px rgba(1, 18, 69, .10); }
/* ---------- 1. Fondations ---------------------------------------------------- */
.stApp { background: var(--ge-fond); color: var(--ge-texte); font-family: var(--ge-corps); }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stDecoration"] { display: none; }
[data-testid="stMainBlockContainer"] { max-width: 1240px; padding: 2.2rem 2.4rem 4rem; }
.stApp h1, .stApp h2, .stApp h3 { font-family: var(--ge-titre); color: var(--ge-texte); letter-spacing: -.015em; }
.stApp p, .stApp li, .stApp label { font-family: var(--ge-corps); }
[data-testid="stWidgetLabel"] p { font-weight: 600; font-size: .84rem; color: var(--ge-texte-2); }
/* Champs */
[data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="select"] > div { border-radius: 10px !important; background: var(--ge-blanc); border-color: var(--ge-filet-fort) !important; }
[data-baseweb="input"]:focus-within, [data-baseweb="textarea"]:focus-within, [data-baseweb="select"] > div:focus-within { border-color: var(--ge-royal) !important; box-shadow: 0 0 0 3px rgba(37, 75, 207, .15); }
/* Boutons : hauteur 40 px, rayon 10 px */
[data-testid^="stBaseButton"] { min-height: 40px; border-radius: 10px; font-family: var(--ge-corps); font-weight: 600; font-size: .92rem; }
[data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"] { background: var(--ge-royal); border: 1px solid var(--ge-royal); color: #FFFFFF; box-shadow: 0 1px 2px rgba(28, 59, 168, .3); }
[data-testid="stBaseButton-primary"]:hover, [data-testid="stBaseButton-primaryFormSubmit"]:hover { background: var(--ge-royal-fonce); border-color: var(--ge-royal-fonce); color: #FFFFFF; }
[data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-secondaryFormSubmit"] { background: var(--ge-blanc); border: 1px solid var(--ge-filet-fort); color: var(--ge-saphir); }
[data-testid="stBaseButton-secondary"]:hover, [data-testid="stBaseButton-secondaryFormSubmit"]:hover { border-color: var(--ge-royal); color: var(--ge-royal); background: var(--ge-pastel); }
[data-testid^="stBaseButton"]:disabled { background: var(--ge-gris-pale); border-color: var(--ge-filet); color: var(--ge-texte-3); box-shadow: none; }
[data-testid^="stBaseButton"]:focus-visible { outline: 2px solid var(--ge-royal); outline-offset: 2px; }
/* Onglets : soulignement royal */
[data-testid="stTabs"] [role="tablist"] { gap: 4px; border-bottom: 1px solid var(--ge-filet); }
[data-testid="stTabs"] [role="tab"] { padding: 10px 16px; font-weight: 600; color: var(--ge-texte-2); }
[data-testid="stTabs"] [role="tab"] p { font-size: .93rem; font-weight: 600; }
[data-testid="stTabs"] [role="tab"][aria-selected="true"] { color: var(--ge-royal); }
[data-testid="stTabs"] [data-baseweb="tab-highlight"] { background: var(--ge-royal); height: 3px; border-radius: 3px; }
[data-testid="stTabs"] [data-baseweb="tab-border"] { display: none; }
/* Messages : vert, rouge, ambre pour les statuts ; pastel pour l'information */
[data-testid="stAlertContainer"] { border-radius: var(--ge-r); border: 1px solid transparent; padding: 14px 16px; }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) { background: var(--ge-vert-pale); border-color: rgba(18, 122, 85, .25); color: #0D5C40; }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) { background: var(--ge-rouge-pale); border-color: rgba(180, 35, 24, .25); color: #8E1C13; }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) { background: var(--ge-ambre-pale); border-color: rgba(147, 88, 10, .3); color: #774706; }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) { background: var(--ge-pastel); border-color: rgba(37, 75, 207, .2); color: #1C3BA8; }
/* Fenêtre de confirmation (st.dialog) */
div[role="dialog"] { border-radius: var(--ge-r-xl) !important; box-shadow: var(--ge-ombre-forte) !important; }
div[role="dialog"] h2 { font-family: var(--ge-titre); font-weight: 600; font-size: 1.3rem; }
/* Indicateurs st.metric en cartes */
[data-testid="stMetric"] { background: var(--ge-blanc); border: 1px solid var(--ge-filet); border-radius: var(--ge-r-l); padding: 18px 20px; box-shadow: var(--ge-ombre); border-top: 3px solid var(--ge-royal); }
[data-testid="stMetricLabel"] p { font-weight: 600; font-size: .86rem; color: var(--ge-texte-2); }
[data-testid="stMetricValue"] { font-family: var(--ge-titre); font-weight: 600; font-size: 2rem; color: var(--ge-saphir); }
[data-testid="stMetricDelta"] { font-size: .8rem; color: var(--ge-texte-3); background: none; padding: 0; }
[data-testid="stMetricLabel"] [data-testid="stIconMaterial"] { color: var(--ge-royal); }
/* Tableaux natifs et graphiques posés dans un cadre blanc */
[data-testid="stDataFrame"] { border: 1px solid var(--ge-filet); border-radius: var(--ge-r); overflow: hidden; background: var(--ge-blanc); }
/* ---------- 2. Barre latérale -------------------------------------------------- */
[data-testid="stSidebar"] { background: var(--ge-saphir); border-right: none; }
[data-testid="stSidebar"] p { font-family: var(--ge-corps); }
[data-testid="stSidebarHeader"] { padding: 22px 20px 12px 22px; }
[data-testid="stSidebarNav"] { padding: 6px 12px 0; }
[data-testid="stSidebarNavLink"] { border-radius: 10px; padding: 10px 12px; margin: 3px 0; }
[data-testid="stSidebarNavLink"] p { color: #C3CDEB !important; font-weight: 500; font-size: .93rem; }
[data-testid="stSidebarNavLink"] [data-testid="stIconMaterial"] { color: #8EA2DA !important; }
[data-testid="stSidebarNavLink"]:hover { background: rgba(255, 255, 255, .07); }
[data-testid="stSidebarNavLink"][aria-current="page"] { background: var(--ge-pastel); }
[data-testid="stSidebarNavLink"][aria-current="page"] p { color: var(--ge-saphir) !important; font-weight: 600; }
[data-testid="stSidebarNavLink"][aria-current="page"] [data-testid="stIconMaterial"] { color: var(--ge-royal) !important; }
[data-testid="stSidebarUserContent"] { padding: 8px 18px 24px; }
[data-testid="stSidebarUserContent"] [data-testid="stBaseButton-secondary"] { background: transparent; border: 1px solid var(--ge-saphir-3); color: #C3CDEB; min-height: 36px; font-weight: 500; }
[data-testid="stSidebarUserContent"] [data-testid="stBaseButton-secondary"]:hover { background: rgba(255, 255, 255, .07); color: #FFFFFF; }
.ge-profil { display: flex; gap: 12px; align-items: center; padding: 14px; margin: 18px 0 10px; border-radius: var(--ge-r-l); background: var(--ge-saphir-2); border: 1px solid var(--ge-saphir-3); }
.ge-profil__nom { color: #FFFFFF; font-weight: 600; font-size: .93rem; line-height: 1.25; }
.ge-profil__email { color: #93A3CF; font-size: .76rem; margin-top: 2px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.ge-profil__ratt { margin: 10px 2px 12px; font-size: .78rem; color: #93A3CF; }
.ge-profil__ratt b { display: block; color: #E8EEFF; font-size: .86rem; font-weight: 600; margin-top: 2px; }
/* ---------- 3. Composants HTML ----------------------------------------------- */
.ge-icone { font-family: "Material Symbols Rounded"; font-weight: normal; font-style: normal; font-size: 20px; line-height: 1; display: inline-block; white-space: nowrap; -webkit-font-feature-settings: "liga"; font-feature-settings: "liga"; font-variation-settings: "FILL" 0, "wght" 450, "GRAD" 0, "opsz" 24; vertical-align: middle; }
/* En-tête de page */
.ge-entete { display: flex; align-items: flex-end; justify-content: space-between; gap: 24px; flex-wrap: wrap; margin: 0 0 24px; }
.ge-entete__titre { font-family: var(--ge-titre); font-weight: 600; font-size: 1.95rem; line-height: 1.12; letter-spacing: -.025em; color: var(--ge-saphir); margin: 0; }
.ge-entete__chapeau { font-size: 1rem; line-height: 1.55; color: var(--ge-texte-2); margin: 8px 0 0; max-width: 66ch; }
.ge-entete__contexte { display: inline-flex; align-items: center; gap: 8px; padding: 8px 14px; border-radius: 999px; background: var(--ge-pastel); color: var(--ge-saphir); font-size: .86rem; font-weight: 600; }
.ge-entete__contexte .ge-icone { color: var(--ge-royal); font-size: 18px; }
/* Titre de section */
.ge-section { display: flex; align-items: center; gap: 12px; margin: 4px 0 14px; }
.ge-section .ge-icone { width: 34px; height: 34px; border-radius: 10px; display: grid; place-items: center; background: var(--ge-pastel); color: var(--ge-royal); font-size: 19px; }
.ge-section__titre { font-family: var(--ge-titre); font-weight: 600; font-size: 1.06rem; color: var(--ge-saphir); margin: 0; }
.ge-section__sous-titre { font-size: .84rem; color: var(--ge-texte-3); margin: 2px 0 0; }
/* Cartes : st.container(key="ge_carte_...") ou "ge_panneau_..." */
[class*="st-key-ge_carte"], [class*="st-key-ge_panneau"] { background: var(--ge-blanc); border: 1px solid var(--ge-filet); border-radius: var(--ge-r-l); padding: 20px 22px; box-shadow: var(--ge-ombre); }
[class*="st-key-ge_panneau"] { padding: 14px 18px 6px; }
[class*="st-key-ge_carte_alerte"] { border-color: #F1D7A6; box-shadow: inset 4px 0 0 #D99A2B, var(--ge-ombre); }
/* Indicateurs HTML (même dessin que st.metric) */
.ge-stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin: 0 0 24px; }
.ge-stat { background: var(--ge-blanc); border: 1px solid var(--ge-filet); border-radius: var(--ge-r-l); padding: 16px 18px; box-shadow: var(--ge-ombre); }
.ge-stat__haut { display: flex; align-items: center; gap: 10px; }
.ge-stat__tuile { width: 36px; height: 36px; border-radius: 10px; display: grid; place-items: center; background: var(--ge-pastel); color: var(--ge-royal); flex: none; }
.ge-stat__libelle { font-size: .86rem; font-weight: 600; color: var(--ge-texte-2); }
.ge-stat__valeur { font-family: var(--ge-titre); font-weight: 600; font-size: 1.9rem; line-height: 1; color: var(--ge-saphir); margin-top: 14px; }
.ge-stat__valeur small { font-size: .95rem; font-weight: 500; color: var(--ge-texte-3); margin-left: 3px; }
.ge-stat__detail { font-size: .8rem; color: var(--ge-texte-3); margin-top: 7px; }
.ge-stat .ge-jauge { margin-top: 12px; }
.ge-ton-saphir .ge-stat__tuile { background: var(--ge-saphir); color: #FFFFFF; }
.ge-ton-vert .ge-stat__tuile { background: var(--ge-vert-pale); color: var(--ge-vert); }
.ge-ton-ambre .ge-stat__tuile { background: var(--ge-ambre-pale); color: var(--ge-ambre); }
.ge-ton-rouge .ge-stat__tuile { background: var(--ge-rouge-pale); color: var(--ge-rouge); }
/* Jauge */
.ge-jauge { height: 6px; border-radius: 6px; background: #E6EBF7; overflow: hidden; }
.ge-jauge > span { display: block; height: 100%; border-radius: 6px; background: var(--ge-royal); }
.ge-jauge--plein > span { background: var(--ge-rouge); }
/* Badges de statut */
.ge-badge { display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 999px; font-size: .76rem; font-weight: 600; line-height: 1.25; white-space: nowrap; }
.ge-badge .ge-icone { font-size: 15px; }
.ge-badge__point { width: 6px; height: 6px; border-radius: 50%; background: currentColor; }
.ge-badge--neutre { background: var(--ge-gris-pale); color: var(--ge-gris); }
.ge-badge--info { background: var(--ge-pastel); color: var(--ge-royal-fonce); }
.ge-badge--succes, .ge-badge--ouverte { background: var(--ge-vert-pale); color: var(--ge-vert); }
.ge-badge--alerte, .ge-badge--complete { background: var(--ge-rouge-pale); color: var(--ge-rouge); }
.ge-badge--attention, .ge-badge--bientot { background: var(--ge-ambre-pale); color: var(--ge-ambre); }
.ge-badge--fermee { background: var(--ge-gris-pale); color: var(--ge-texte-3); }
.ge-badge--candidat { background: var(--ge-saphir); color: #FFFFFF; }
.ge-badge--origine { background: var(--ge-pastel); color: var(--ge-royal-fonce); }
.ge-badge--partenaire { background: #FFFFFF; color: var(--ge-saphir); box-shadow: inset 0 0 0 1px var(--ge-filet-fort); }
.ge-badge--sombre { background: rgba(232, 238, 255, .14); color: #E8EEFF; }
/* Tableaux HTML */
.ge-table-cadre { background: var(--ge-blanc); border: 1px solid var(--ge-filet); border-radius: var(--ge-r-l); overflow-x: auto; box-shadow: var(--ge-ombre); }
.ge-table { width: 100%; border-collapse: collapse; font-size: .9rem; }
.ge-table thead th { text-align: left; padding: 12px 16px; background: var(--ge-surface); color: var(--ge-texte-2); font-size: .8rem; font-weight: 600; border-bottom: 1px solid var(--ge-filet); white-space: nowrap; }
.ge-table tbody td { padding: 13px 16px; border-bottom: 1px solid #EEF1F8; vertical-align: middle; }
.ge-table tbody tr:last-child td { border-bottom: none; }
.ge-table tbody tr:hover td { background: #FAFBFF; }
.ge-cellule__principal { font-weight: 600; color: var(--ge-saphir); }
.ge-cellule__secondaire { font-size: .8rem; color: var(--ge-texte-3); margin-top: 2px; }
.ge-cellule__vide { color: var(--ge-texte-3); }
.ge-table-pied { font-size: .8rem; color: var(--ge-texte-3); margin: 10px 2px 0; }
.ge-table td .ge-avatar { margin-right: 10px; float: left; }
/* Avatar */
.ge-avatar { width: 38px; height: 38px; border-radius: 50%; display: grid; place-items: center; flex: none; background: var(--ge-royal); color: #FFFFFF; font-family: var(--ge-titre); font-weight: 600; font-size: .85rem; }
/* États vides et notes */
.ge-vide { display: flex; gap: 16px; align-items: flex-start; padding: 22px 24px; border-radius: var(--ge-r-l); border: 1.5px dashed var(--ge-filet-fort); background: var(--ge-blanc); }
.ge-vide .ge-icone { font-size: 28px; color: var(--ge-royal); }
.ge-vide strong { display: block; font-family: var(--ge-titre); font-weight: 600; color: var(--ge-saphir); margin-bottom: 4px; }
.ge-vide span { color: var(--ge-texte-2); font-size: .92rem; }
.ge-note { display: flex; gap: 8px; align-items: flex-start; font-size: .84rem; line-height: 1.5; color: var(--ge-texte-2); margin: 6px 0; }
.ge-note .ge-icone { font-size: 17px; color: var(--ge-royal); margin-top: 1px; }
/* Paires libellé-valeur */
.ge-resume { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px 20px; }
.ge-resume div span { display: block; font-size: .78rem; color: var(--ge-texte-3); }
.ge-resume div b { display: block; font-weight: 600; color: var(--ge-saphir); margin-top: 2px; font-size: .92rem; }
/* Contrôles affichés avant une action */
.ge-controle { display: flex; gap: 10px; align-items: flex-start; font-size: .88rem; padding: 6px 0; color: var(--ge-texte); }
.ge-controle .ge-icone { font-size: 19px; }
.ge-controle--ok .ge-icone { color: var(--ge-vert); }
.ge-controle--ko { color: #8E1C13; }
.ge-controle--ko .ge-icone { color: var(--ge-rouge); }
/* Chronologie verticale (historique d'un dossier) */
.ge-chrono { margin: 6px 0 0 6px; }
.ge-chrono__pas { position: relative; padding: 0 0 22px 30px; border-left: 2px solid var(--ge-filet); }
.ge-chrono__pas:last-child { border-left-color: transparent; padding-bottom: 0; }
.ge-chrono__pas::before { content: ""; position: absolute; left: -9px; top: 0; width: 16px; height: 16px; border-radius: 50%; background: var(--ge-blanc); border: 2px solid var(--ge-filet-fort); }
.ge-chrono__pas--fait { border-left-color: var(--ge-royal); }
.ge-chrono__pas--fait::before { background: var(--ge-royal); border-color: var(--ge-royal); }
.ge-chrono__pas--actuel::before { border-color: var(--ge-royal); box-shadow: 0 0 0 4px var(--ge-pastel); }
.ge-chrono__titre { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; font-weight: 600; color: var(--ge-saphir); }
.ge-chrono__detail { font-size: .84rem; color: var(--ge-texte-2); margin-top: 3px; }
/* Étapes horizontales (traitement, mobilité) */
.ge-etapes { display: flex; align-items: flex-start; margin: 8px 0 4px; }
.ge-etapes__pas { display: flex; flex-direction: column; align-items: center; gap: 6px; min-width: 104px; text-align: center; }
.ge-etapes__rond { width: 32px; height: 32px; border-radius: 50%; display: grid; place-items: center; background: var(--ge-blanc); border: 2px solid var(--ge-filet-fort); color: var(--ge-texte-3); }
.ge-etapes__rond .ge-icone { font-size: 18px; }
.ge-etapes__pas--fait .ge-etapes__rond { background: var(--ge-royal); border-color: var(--ge-royal); color: #FFFFFF; }
.ge-etapes__pas--actuel .ge-etapes__rond { border-color: var(--ge-royal); color: var(--ge-royal); box-shadow: 0 0 0 4px var(--ge-pastel); }
.ge-etapes__nom { font-size: .82rem; font-weight: 600; color: var(--ge-saphir); }
.ge-etapes__date { font-size: .75rem; color: var(--ge-texte-3); }
.ge-etapes__trait { flex: 1; height: 2px; background: var(--ge-filet); margin-top: 16px; min-width: 24px; }
.ge-etapes__trait--fait { background: var(--ge-royal); }
/* Pièce PDF */
.ge-fichier { display: flex; align-items: center; gap: 12px; }
.ge-fichier__tuile { width: 38px; height: 44px; border-radius: 8px; background: var(--ge-pastel); color: var(--ge-royal); display: grid; place-items: center; flex: none; font-size: .62rem; font-weight: 700; letter-spacing: .04em; }
.ge-fichier__nom { font-weight: 600; color: var(--ge-saphir); }
.ge-fichier__meta { font-size: .78rem; color: var(--ge-texte-3); margin-top: 2px; }
/* Carte de destination (catalogue étudiant) */
[class*="st-key-ge_dest"] { background: var(--ge-blanc); border: 1px solid var(--ge-filet); border-radius: var(--ge-r-xl); box-shadow: var(--ge-ombre); padding: 0 0 18px; overflow: hidden; gap: 14px; }
[class*="st-key-ge_dest"] [data-testid="stElementContainer"]:has(button) { padding: 0 20px; }
.ge-dest__haut { display: flex; align-items: center; gap: 14px; padding: 18px 20px; background: var(--ge-pastel); }
.ge-drapeau { width: 42px; height: 28px; border-radius: 5px; box-shadow: 0 0 0 1px rgba(1, 18, 69, .12); flex: none; object-fit: cover; }
.ge-dest__ville { font-family: var(--ge-titre); font-weight: 600; font-size: 1.45rem; line-height: 1.05; color: var(--ge-saphir); }
.ge-dest__pays { font-size: .84rem; font-weight: 600; color: var(--ge-texte-2); margin-top: 3px; }
.ge-dest__etat { margin-left: auto; }
.ge-dest__corps { padding: 0 20px; }
.ge-dest__etab { display: flex; align-items: center; gap: 6px; font-size: .86rem; color: var(--ge-texte-2); }
.ge-dest__etab .ge-icone { font-size: 17px; color: var(--ge-royal); }
.ge-dest__titre { font-family: var(--ge-titre); font-weight: 600; font-size: 1.04rem; line-height: 1.35; color: var(--ge-saphir); margin: 10px 0 6px; }
.ge-dest__desc { font-size: .88rem; line-height: 1.55; color: var(--ge-texte-2); margin: 0 0 14px; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.ge-dest__infos { display: grid; grid-template-columns: 1.25fr 1fr 1fr; gap: 12px; padding: 12px 14px; border-radius: var(--ge-r); background: var(--ge-surface); border: 1px solid #EDF1FA; }
.ge-dest__infos span { display: block; font-size: .74rem; color: var(--ge-texte-3); }
.ge-dest__infos b { display: block; font-size: .86rem; font-weight: 600; color: var(--ge-saphir); margin-top: 2px; }
.ge-dest__infos small { display: block; font-size: .74rem; color: var(--ge-texte-3); margin-top: 1px; }
.ge-dest__infos small.ge-urgent { color: var(--ge-ambre); font-weight: 600; }
.ge-dest__infos .ge-jauge { margin-top: 6px; }
/* Partenaires et responsables (affectations) */
.ge-partenaire__haut { display: flex; align-items: center; gap: 12px; }
.ge-partenaire__nom { font-family: var(--ge-titre); font-weight: 600; font-size: 1rem; line-height: 1.3; color: var(--ge-saphir); }
.ge-partenaire__lieu { font-size: .82rem; color: var(--ge-texte-3); margin-top: 2px; }
.ge-responsable { display: flex; align-items: center; gap: 12px; padding: 12px; margin: 12px 0 2px; border-radius: var(--ge-r); background: var(--ge-surface); border: 1px solid #EDF1FA; font-size: .86rem; }
.ge-responsable b { color: var(--ge-saphir); }
.ge-responsable div div { font-size: .78rem; color: var(--ge-texte-3); }
/* ---------- 4. Connexion ---------------------------------------------------- */
.ge-connexion-visuel { display: flex; flex-direction: column; justify-content: space-between; gap: 18px; min-height: calc(100vh - 3.2rem); padding: 32px 40px 30px; border-radius: var(--ge-r-xl); background: var(--ge-saphir); color: #FFFFFF; overflow: hidden; }
.ge-connexion-visuel__carte { display: flex; justify-content: center; align-items: center; flex: 1; min-height: 0; }
.ge-connexion-visuel__carte img { width: 100%; max-width: 430px; max-height: 50vh; object-fit: contain; }
.ge-connexion-visuel__accroche { font-family: var(--ge-titre); font-weight: 600; font-size: 1.5rem; line-height: 1.28; letter-spacing: -.02em; margin: 0; max-width: 24ch; }
.ge-connexion-visuel__texte { color: #A9B7E0; font-size: .95rem; line-height: 1.55; margin: 10px 0 0; max-width: 46ch; }
.ge-connexion-formulaire { padding: 9vh 8% 0; }
.ge-connexion-formulaire__titre { font-family: var(--ge-titre); font-weight: 600; font-size: 2rem; letter-spacing: -.025em; color: var(--ge-saphir); margin: 28px 0 8px; }
.ge-connexion-formulaire__texte { color: var(--ge-texte-2); font-size: .98rem; line-height: 1.55; margin: 0 0 24px; }
[class*="st-key-ge_connexion"] [data-testid="stForm"] { background: var(--ge-blanc); border: 1px solid var(--ge-filet); border-radius: var(--ge-r-l); padding: 24px 24px 20px; box-shadow: var(--ge-ombre-forte); }
/* ---------- 5. Accessibilité ------------------------------------------------- */
@media (prefers-reduced-motion: reduce) { * { transition: none !important; animation: none !important; } }
@media (max-width: 900px) { .ge-connexion-visuel { min-height: auto; }
.ge-connexion-visuel__carte { display: none; }
.ge-dest__infos { grid-template-columns: 1fr 1fr; } }
"""
st.html("<style>" + CSS_COMMUN + "</style>")

# ---------------------------------------------------------------- garde de rôle (RG18)
user = st.session_state.get("user")
if not user or user.get("role") != "ETUDIANT":
    st.error("Accès réservé aux étudiants.")
    st.stop()

# ---------------------------------------------------------------- fonctions d'affichage (Blueprint 4.9)
def icone(nom):
    return f'<span class="ge-icone">{nom}</span>'


def entete(titre, chapeau, contexte=None, nom_icone="location_on"):
    ctx = (f'<div class="ge-entete__contexte">{icone(nom_icone)}{e(contexte)}</div>' if contexte else "")
    st.html(f'<header class="ge-entete"><div><h1 class="ge-entete__titre">{e(titre)}</h1>'
            f'<p class="ge-entete__chapeau">{e(chapeau)}</p></div>{ctx}</header>')


def badge(texte, ton="neutre"):
    return (f'<span class="ge-badge ge-badge--{ton}"><span class="ge-badge__point"></span>{e(texte)}</span>')


def stats(cartes):  # [(libellé, valeur, icône, détail, ton)]
    st.html('<div class="ge-stats">' + "".join(
        f'<div class="ge-stat ge-ton-{t}"><div class="ge-stat__haut"><div class="ge-stat__tuile">'
        f'{icone(i)}</div><div class="ge-stat__libelle">{e(l)}</div></div><div class="ge-stat__valeur">'
        f'{e(str(v))}</div><div class="ge-stat__detail">{e(d)}</div></div>'
        for l, v, i, d, t in cartes) + "</div>")


# ---------------------------------------------------------------- drapeaux en data URI (aucun fichier image)
def _bandes(*couleurs, vertical=False):
    n = len(couleurs)
    out = ""
    for i, c in enumerate(couleurs):
        if vertical:
            out += f'<rect x="{30 * i / n}" width="{30 / n + .1}" height="20" fill="{c}"/>'
        else:
            out += f'<rect y="{20 * i / n}" width="30" height="{20 / n + .1}" fill="{c}"/>'
    return out


DRAPEAUX = {
    "Espagne": '<rect width="30" height="20" fill="#AA151B"/><rect y="5" width="30" height="10" fill="#F1BF00"/>',
    "Portugal": '<rect width="30" height="20" fill="#FF0000"/><rect width="12" height="20" fill="#006600"/>'
                '<circle cx="12" cy="10" r="3.2" fill="#FFE000"/>',
    "France": _bandes("#0055A4", "#FFFFFF", "#EF4135", vertical=True),
    "Italie": _bandes("#009246", "#FFFFFF", "#CE2B37", vertical=True),
    "Allemagne": _bandes("#000000", "#DD0000", "#FFCE00"),
    "Pays-Bas": _bandes("#AE1C28", "#FFFFFF", "#21468B"),
    "Belgique": _bandes("#000000", "#FDDA24", "#EF3340", vertical=True),
    "Pologne": _bandes("#FFFFFF", "#DC143C"),
    "Irlande": _bandes("#169B62", "#FFFFFF", "#FF883E", vertical=True),
    "Roumanie": _bandes("#002B7F", "#FCD116", "#CE1126", vertical=True),
    "Grèce": _bandes("#0D5EAF", "#FFFFFF", "#0D5EAF", "#FFFFFF", "#0D5EAF"),
}


def drapeau(pays):
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 20">'
           + DRAPEAUX.get(pays, '<rect width="30" height="20" fill="#C3CDEB"/>') + "</svg>")
    uri = base64.b64encode(svg.encode()).decode()
    return f'<img class="ge-drapeau" src="data:image/svg+xml;base64,{uri}" alt="">'


# ---------------------------------------------------------------- utilitaires
def en_date(v):
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    try:
        return datetime.strptime(str(v)[:10], "%Y-%m-%d").date()
    except Exception:
        return None


MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]


def fmt(v):
    d = en_date(v)
    return f"{d.day} {MOIS[d.month - 1]} {d.year}" if d else "—"


def erreur_lisible(msg):
    """Traduit les refus MySQL en messages RGn."""
    m = str(msg)
    if "1062" in m or "Duplicate" in m or "uq_cand_etudiant_offre" in m:
        return "RG1 : vous avez déjà candidaté à cette offre (contrainte uq_cand_etudiant_offre)."
    return m


# ---------------------------------------------------------------- données
aujourdhui = date.today()

# Offres et établissement d'accueil : OFFRE_MOBILITE JOIN ETABLISSEMENT (Blueprint, fiche Membre 3).
offres = fetch_all(
    "SELECT o.*, et.nom_etablissement, et.ville, et.pays "
    "FROM OFFRE_MOBILITE o JOIN ETABLISSEMENT et ON et.id_etablissement = o.id_etablissement_accueil "
    "ORDER BY o.date_limite", ()) or []
# La vue ne fournit que les compteurs de places : on ne copie que les colonnes absentes de l'offre.
_stats = {r["id_offre"]: r for r in (fetch_all("SELECT * FROM v_statistiques_offres", ()) or [])}
for o in offres:
    for k, v in _stats.get(o["id_offre"], {}).items():
        o.setdefault(k, v)
    if o.get("places_restantes") is None:
        o["places_restantes"] = int(o.get("places") or 0) - int(o.get("places_occupees") or 0)
descriptions = {o["id_offre"]: o.get("description", "") for o in offres}
deja = {r["id_offre"] for r in (fetch_all(
    "SELECT id_offre FROM CANDIDATURE WHERE id_etudiant = %s", (user["id_utilisateur"],)) or [])}


def est_close(o):
    d = en_date(o["date_limite"])
    return d is not None and aujourdhui > d


# ---------------------------------------------------------------- fenêtre de confirmation
@st.dialog("Confirmer votre candidature", width="large")
def confirmer(offre):
    close = est_close(offre)
    existe = offre["id_offre"] in deja
    st.html(
        f'<div class="ge-dest__haut">{drapeau(offre["pays"])}<div><div class="ge-dest__ville">{e(offre["ville"])}'
        f'</div><div class="ge-dest__pays">{e(offre["pays"])}</div></div></div>'
        f'<div class="ge-dest__corps"><div class="ge-dest__etab">{icone("account_balance")}'
        f'{e(offre["nom_etablissement"])}</div><div class="ge-dest__titre">{e(offre["titre"])}</div></div>')

    def controle(ok, texte):
        cls, ic = ("ok", "check_circle") if ok else ("ko", "cancel")
        return f'<div class="ge-controle ge-controle--{cls}">{icone(ic)}<span>{e(texte)}</span></div>'

    st.html(
        controle(not close, "RG14 : la date limite n'est pas dépassée (" + fmt(offre["date_limite"]) + ")")
        + controle(not existe, "RG1 : première candidature à cette offre")
        + controle(True, "RG17 : compte étudiant actif"))

    a, b = st.columns([1, 1.6])
    if a.button("Annuler", width="stretch"):
        st.rerun()
    if b.button("Confirmer ma candidature", type="primary", icon=":material/send:",
                width="stretch", disabled=close or existe):
        ok, res = execute_query(
            "INSERT INTO CANDIDATURE (id_etudiant, id_offre) VALUES (%s, %s)",
            (user["id_utilisateur"], offre["id_offre"]))
        if ok:
            st.session_state["flash_offres"] = (
                f"Candidature déposée pour « {offre['titre']} ». Statut : en attente de prise en charge.")
            st.rerun()
        else:
            st.error(erreur_lisible(res))


# ---------------------------------------------------------------- page
entete("Offres de mobilité", "Comparez les destinations ouvertes et déposez une candidature par offre.",
       contexte=user.get("nom_etablissement_origine") or "Espace étudiant", nom_icone="school")

if "flash_offres" in st.session_state:
    st.success(st.session_state.pop("flash_offres"), icon=":material/check_circle:")

ouvertes = [o for o in offres if not est_close(o)]
prochaines = sorted(en_date(o["date_limite"]) for o in ouvertes if en_date(o["date_limite"]))
stats([
    ("Offres ouvertes", len(ouvertes), "travel_explore", f"sur {len(offres)} publiées", "royal"),
    ("Places restantes", sum(int(o.get("places_restantes") or 0) for o in ouvertes), "event_seat",
     "toutes offres ouvertes", "vert"),
    ("Mes candidatures", len(deja), "description", "dossiers déposés", "saphir"),
    ("Prochaine clôture", fmt(prochaines[0]) if prochaines else "—", "schedule",
     "première date limite à venir", "ambre"),
])

with st.container(key="ge_panneau_filtres"):
    c1, c2 = st.columns(2)
    pays_opts = ["Tous les pays"] + sorted({o["pays"] for o in offres})
    dom_opts = ["Tous les domaines"] + sorted({o["domaine"] for o in offres if o.get("domaine")})
    f_pays = c1.selectbox("Pays", pays_opts)
    f_dom = c2.selectbox("Domaine", dom_opts)

visibles = [o for o in offres
            if (f_pays == pays_opts[0] or o["pays"] == f_pays)
            and (f_dom == dom_opts[0] or o.get("domaine") == f_dom)]

if not visibles:
    st.html(f'<div class="ge-vide">{icone("inbox")}<div><strong>Aucune offre ne correspond</strong>'
            '<span>Modifiez les filtres Pays et Domaine pour élargir la recherche.</span></div></div>')

colonnes = st.columns(2, gap="large")
for i, o in enumerate(visibles):
    close = est_close(o)
    d_lim = en_date(o["date_limite"])
    jours = (d_lim - aujourdhui).days if d_lim else None
    libres, cap = int(o.get("places_restantes") or 0), int(o.get("places") or 0)
    if close:
        etat, ton = "Close", "fermee"
    elif jours is not None and jours <= 14:
        etat, ton = "Clôture proche", "bientot"
    else:
        etat, ton = "Ouverte", "ouverte"
    urgent = ('<small class="ge-urgent">' + (f"dans {jours} jours" if jours else "aujourd'hui") + "</small>"
              if (not close and jours is not None and jours <= 14) else "")
    plein = "ge-jauge--plein" if cap and libres <= 0 else ""
    remplissage = 0 if not cap else min(100, round(100 * (cap - libres) / cap))

    with colonnes[i % 2]:
        with st.container(key=f"ge_dest_{o['id_offre']}"):
            st.html(
                f'<div class="ge-dest__haut">{drapeau(o["pays"])}<div><div class="ge-dest__ville">{e(o["ville"])}'
                f'</div><div class="ge-dest__pays">{e(o["pays"])}</div></div>'
                f'<div class="ge-dest__etat">{badge(etat, ton)}</div></div>'
                f'<div class="ge-dest__corps"><div class="ge-dest__etab">{icone("account_balance")}'
                f'{e(o["nom_etablissement"])}</div>'
                f'<div class="ge-dest__titre">{e(o["titre"])}</div>'
                f'<p class="ge-dest__desc">{e(descriptions.get(o["id_offre"], "") or "")}</p>'
                f'<div class="ge-dest__infos">'
                f'<div><span>Période</span><b>{fmt(o["date_debut"])} – {fmt(o["date_fin"])}</b>'
                f'<small>{e(o.get("domaine") or "")}</small></div>'
                f'<div><span>Date limite</span><b>{fmt(o["date_limite"])}</b>{urgent}</div>'
                f'<div><span>Places libres</span><b>{libres} sur {cap}</b>'
                f'<div class="ge-jauge {plein}"><span style="width:{remplissage}%"></span></div></div>'
                f'</div></div>')
            if o["id_offre"] in deja:
                st.button("Candidature déposée", icon=":material/check:", key=f"cand_{o['id_offre']}",
                          disabled=True, width="stretch")
            elif close:
                st.button("Candidatures closes", icon=":material/lock:", key=f"cand_{o['id_offre']}",
                          disabled=True, width="stretch")
            elif st.button("Candidater", type="primary", icon=":material/send:",
                           key=f"cand_{o['id_offre']}", width="stretch"):
                confirmer(o)
