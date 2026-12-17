# app/pages/etudiant/dossiers.py  (Membre 3)
# Mes dossiers : candidatures, historique, pièces PDF, mobilité, profil (RG5, RG10, RG13, RG18, RG19).
import html
import uuid
from datetime import date, datetime

import streamlit as st

from db import fetch_all, fetch_one, execute_query
from telechargements import DOSSIER_UPLOADS, chemin_physique, preparer_telechargement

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
ID_ETU = user["id_utilisateur"]

# ================================================================ NOMS DE COLONNES LUS DANS LA BASE
# Le Blueprint ne donne pas tous les noms de colonnes : on les découvre avec SHOW COLUMNS
# (clés primaires, colonnes de dates et de statut, colonne « auteur » de MODIFIE).
@st.cache_data(ttl=300, show_spinner=False)
def colonnes(table):
    out = []
    for r in fetch_all(f"SHOW COLUMNS FROM {table}", ()) or []:
        if isinstance(r, dict):
            out.append((r.get("Field"), str(r.get("Type", "")).lower(), r.get("Key", "")))
        else:
            out.append((r[0], str(r[1]).lower(), r[3] if len(r) > 3 else ""))
    return out


def cle_primaire(table, defaut):
    pk = [c[0] for c in colonnes(table) if c[2] == "PRI"]
    return pk[0] if len(pk) == 1 else (defaut if defaut in [c[0] for c in colonnes(table)] else (pk[0] if pk else defaut))


def cols_dates(table, connus=()):
    trouvees = [c[0] for c in colonnes(table) if any(t in c[1] for t in ("date", "time"))]
    return tuple(list(connus) + [c for c in trouvees if c not in connus])


PK_DOCUMENT = cle_primaire("DOCUMENT", "id_document")
HISTO_ID = cle_primaire("HISTORIQUE_STATUT", "id_historique")
_noms_h = [c[0] for c in colonnes("HISTORIQUE_STATUT")]
COLS_STATUT_HISTO = tuple(sorted([n for n in _noms_h if "statut" in n.lower()],
                                 key=lambda n: (0 if "nouv" in n.lower() else 1))) or ("nouveau_statut",)
COLS_DATE_HISTO = cols_dates("HISTORIQUE_STATUT", ("date_changement", "date_modification"))
COLS_DATE_CAND = cols_dates("CANDIDATURE", ("date_candidature", "date_depot"))
COLS_DATE_DOC = cols_dates("DOCUMENT", ("date_depot", "date_ajout"))
COLS_DATE_DECISION = cols_dates("DECISION", ("date_decision",))
# MODIFIE : colonne qui pointe vers l'historique et colonne qui pointe vers l'auteur (responsable/utilisateur)
_noms_m = [c[0] for c in colonnes("MODIFIE")]
MOD_HISTO = HISTO_ID if HISTO_ID in _noms_m else next((n for n in _noms_m if "histor" in n.lower()), None)
MOD_AUTEUR = next((n for n in _noms_m if n != MOD_HISTO and n.lower().startswith("id_")), None)
# Types de pièces : liste non close dans le plan, à valider en équipe (clé = valeur stockée en base).
TYPES_PIECE = {"CV": "CV", "LETTRE": "Lettre de motivation", "RELEVE": "Relevé de notes"}

DOSSIER_PDF = DOSSIER_UPLOADS                       # secure_uploads/ ou UPLOAD_DIR (Docker), comme les téléchargements
TAILLE_MAX = 10 * 1024 * 1024

STATUT_CANDIDATURE = {"EN_ATTENTE": ("En attente", "neutre"), "EN_COURS": ("En cours d'examen", "info"),
                      "ACCEPTEE": ("Acceptée", "succes"), "REFUSEE": ("Refusée", "alerte")}
STATUT_PIECE = {"EN_ATTENTE": ("En attente", "neutre"), "VALIDE": ("Validée", "succes"),
                "REFUSE": ("Refusée", "alerte"), "REMPLACE": ("Remplacée", "fermee")}
STATUT_MOBILITE = {"PLANIFIEE": ("Planifiée", "info"), "EN_COURS": ("En cours", "attention"),
                   "TERMINEE": ("Terminée", "succes"), "ANNULEE": ("Annulée", "fermee")}
MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]


# ---------------------------------------------------------------- fonctions d'affichage (Blueprint 4.9)
def icone(nom):
    return f'<span class="ge-icone">{nom}</span>'


def entete(titre, chapeau, contexte=None, nom_icone="location_on"):
    ctx = f'<div class="ge-entete__contexte">{icone(nom_icone)}{e(contexte)}</div>' if contexte else ""
    st.html(f'<header class="ge-entete"><div><h1 class="ge-entete__titre">{e(titre)}</h1>'
            f'<p class="ge-entete__chapeau">{e(chapeau)}</p></div>{ctx}</header>')


def section(titre, sous_titre="", nom_icone="description"):
    st.html(f'<div class="ge-section">{icone(nom_icone)}<div><h3 class="ge-section__titre">{e(titre)}</h3>'
            f'<p class="ge-section__sous-titre">{e(sous_titre)}</p></div></div>')


def badge(texte, ton="neutre"):
    return f'<span class="ge-badge ge-badge--{ton}"><span class="ge-badge__point"></span>{e(texte)}</span>'


def note(texte, nom_icone="info"):
    st.html(f'<div class="ge-note">{icone(nom_icone)}<span>{e(texte)}</span></div>')


def vide(titre, texte):
    st.html(f'<div class="ge-vide">{icone("inbox")}<div><strong>{e(titre)}</strong><span>{e(texte)}</span></div></div>')


# ---------------------------------------------------------------- utilitaires
def pick(row, noms, defaut=None):
    for n in noms:
        if row and row.get(n) is not None:
            return row[n]
    return defaut


def en_date(v):
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    try:
        return datetime.strptime(str(v)[:10], "%Y-%m-%d").date()
    except Exception:
        return None


def fmt(v):
    d = en_date(v)
    return f"{d.day} {MOIS[d.month - 1]} {d.year}" if d else "—"


def tuple_statut(table, code):
    return table.get(code, (str(code), "neutre"))


# ---------------------------------------------------------------- données
def charger_candidatures():
    return fetch_all(
        "SELECT c.*, o.titre, o.date_debut, o.date_fin, o.id_etablissement_accueil, "
        "       et.nom_etablissement, et.ville, et.pays "
        "FROM CANDIDATURE c "
        "JOIN OFFRE_MOBILITE o ON o.id_offre = c.id_offre "
        "JOIN ETABLISSEMENT et ON et.id_etablissement = o.id_etablissement_accueil "
        "WHERE c.id_etudiant = %s ORDER BY c.id_candidature DESC", (ID_ETU,)) or []


def charger_documents(id_cand):
    # le dossier doit appartenir à l'étudiant connecté (jointure sur CANDIDATURE)
    return fetch_all(
        f"SELECT d.* FROM DOCUMENT d JOIN CANDIDATURE c ON c.id_candidature = d.id_candidature "
        f"WHERE d.id_candidature = %s AND c.id_etudiant = %s ORDER BY d.{PK_DOCUMENT}", (id_cand, ID_ETU)) or []


cands = charger_candidatures()
par_id = {c["id_candidature"]: c for c in cands}
docs = {c["id_candidature"]: charger_documents(c["id_candidature"]) for c in cands}
decisions = {c["id_candidature"]: fetch_one("SELECT * FROM DECISION WHERE id_candidature = %s",
                                            (c["id_candidature"],)) for c in cands}


def libelle(i):
    c = par_id[i]
    return f"{c['titre']} · {c['ville']}, {c['pays']}"


# ---------------------------------------------------------------- stockage PDF sécurisé (RG5, RG19)
def enregistrer_pdf(fichier, id_cand):
    contenu = fichier.getvalue()
    if not contenu.startswith(b"%PDF-"):
        return False, "Seuls les fichiers PDF sont acceptés."
    if len(contenu) > TAILLE_MAX:
        return False, "Fichier trop volumineux (10 Mo maximum)."
    dossier = DOSSIER_PDF / f"cand_{id_cand}"
    dossier.mkdir(parents=True, exist_ok=True)
    nom = f"{uuid.uuid4()}.pdf"                     # jamais le nom fourni par l'étudiant
    (dossier / nom).write_bytes(contenu)
    return True, f"secure_uploads/cand_{id_cand}/{nom}"


def supprimer_fichier(chemin):
    try:
        cible = chemin_physique(chemin)
        if cible is not None:
            cible.unlink(missing_ok=True)
    except OSError:
        pass


def deposer(id_cand, type_doc, fichier):
    ok, chemin = enregistrer_pdf(fichier, id_cand)
    if not ok:
        return False, chemin
    ok, res = execute_query(
        "INSERT INTO DOCUMENT (id_candidature, type_document, chemin) VALUES (%s, %s, %s)",
        (id_cand, type_doc, chemin))
    if not ok:
        supprimer_fichier(chemin)
        return False, res
    return True, chemin


def remplacer(id_cand, ancien, fichier):
    """Deux écritures : la nouvelle pièce d'abord, puis l'ancienne passe à REMPLACE."""
    ok, res = deposer(id_cand, ancien["type_document"], fichier)
    if not ok:
        return False, res
    ok, res2 = execute_query(
        f"UPDATE DOCUMENT SET statut_verification = 'REMPLACE' WHERE {PK_DOCUMENT} = %s", (ancien[PK_DOCUMENT],))
    if not ok:
        return False, res2
    return True, res


# ---------------------------------------------------------------- page
entete("Mes dossiers", "Suivez vos candidatures, gérez vos pièces PDF et consultez votre mobilité.",
       contexte="Espace étudiant", nom_icone="folder_open")

if "flash_dossiers" in st.session_state:
    st.success(st.session_state.pop("flash_dossiers"), icon=":material/check_circle:")

t_cand, t_pieces, t_mob, t_profil = st.tabs(
    [":material/description: Mes candidatures", ":material/attach_file: Pièces justificatives",
     ":material/flight: Ma mobilité", ":material/person: Mon profil"])

# ================================================================ 1. Mes candidatures
with t_cand:
    if not cands:
        vide("Aucune candidature", "Candidatez à une offre depuis la page Offres pour ouvrir votre premier dossier.")
    else:
        lignes = ""
        for c in cands:
            txt, ton = tuple_statut(STATUT_CANDIDATURE, c["statut_candidature"])
            d = docs[c["id_candidature"]]
            actives = [x for x in d if x["statut_verification"] != "REMPLACE"]
            valides = sum(1 for x in actives if x["statut_verification"] == "VALIDE")
            dec = decisions[c["id_candidature"]]
            com = (dec or {}).get("commentaire")
            lignes += (
                f'<tr><td><div class="ge-cellule__principal">{e(c["titre"])}</div>'
                f'<div class="ge-cellule__secondaire">{e(c["nom_etablissement"])} · {e(c["ville"])}, {e(c["pays"])}</div></td>'
                f'<td>{fmt(pick(c, COLS_DATE_CAND))}</td><td>{badge(txt, ton)}</td>'
                f'<td>{valides} / {len(actives)} validée(s)</td>'
                f'<td>{e(com) if com else "<span class=ge-cellule__vide>—</span>"}</td></tr>')
        st.html('<div class="ge-table-cadre"><table class="ge-table"><thead><tr><th>Offre</th><th>Déposée le</th>'
                '<th>Statut</th><th>Pièces</th><th>Décision</th></tr></thead><tbody>' + lignes + '</tbody></table></div>'
                f'<p class="ge-table-pied">{len(cands)} candidature(s), vos dossiers uniquement.</p>')

        st.write("")
        choix = st.selectbox("Dossier à consulter", list(par_id), format_func=libelle, key="sel_hist")
        c = par_id[choix]
        section("Chronologie du dossier", "Du plus ancien au plus récent (historique des statuts).", "timeline")
        try:
            if MOD_HISTO and MOD_AUTEUR:
                histo = fetch_all(
                    f"SELECT h.*, u.prenom AS auteur_prenom, u.nom AS auteur_nom "
                    f"FROM HISTORIQUE_STATUT h "
                    f"LEFT JOIN MODIFIE m ON m.{MOD_HISTO} = h.{HISTO_ID} "
                    f"LEFT JOIN UTILISATEUR u ON u.id_utilisateur = m.{MOD_AUTEUR} "
                    f"WHERE h.id_candidature = %s ORDER BY h.{HISTO_ID}", (choix,)) or []
            else:
                histo = fetch_all(f"SELECT h.* FROM HISTORIQUE_STATUT h WHERE h.id_candidature = %s "
                                  f"ORDER BY h.{HISTO_ID}", (choix,)) or []
        except Exception as err:
            histo = []
            st.warning(f"Historique indisponible : {err}")
        final = c["statut_candidature"] in ("ACCEPTEE", "REFUSEE")
        pas = ""
        for i, h in enumerate(histo):
            txt, ton = tuple_statut(STATUT_CANDIDATURE, pick(h, COLS_STATUT_HISTO, "EN_ATTENTE"))
            auteur = (f'par {e(h["auteur_prenom"])} {e(h["auteur_nom"])}' if h.get("auteur_nom")
                      else "ligne initiale sans auteur (RG10)")
            actuel = (i == len(histo) - 1 and not final)
            pas += (f'<div class="ge-chrono__pas ge-chrono__pas--{"actuel" if actuel else "fait"}">'
                    f'<div class="ge-chrono__titre">{badge(txt, ton)}</div>'
                    f'<div class="ge-chrono__detail">{fmt(pick(h, COLS_DATE_HISTO))}, {auteur}</div></div>')
        if not final:
            pas += ('<div class="ge-chrono__pas"><div class="ge-chrono__titre">Décision</div>'
                    '<div class="ge-chrono__detail">acceptation ou refus, unique et définitive (RG6)</div></div>')
        st.html(f'<div class="ge-chrono">{pas}</div>')

        dec = decisions[choix]
        if dec and dec.get("commentaire"):
            note("Commentaire du responsable : " + str(dec["commentaire"]), "chat")
        st.html(f'<div class="ge-resume"><div><span>Établissement</span><b>{e(c["nom_etablissement"])}</b></div>'
                f'<div><span>Période</span><b>{fmt(c["date_debut"])} – {fmt(c["date_fin"])}</b></div>'
                f'<div><span>Destination</span><b>{e(c["ville"])}, {e(c["pays"])}</b></div></div>')
        note("RG13 : les pièces ne peuvent plus être modifiées une fois la décision finale rendue.", "gavel")

# ================================================================ 2. Pièces justificatives
with t_pieces:
    modifiables = [c for c in cands if c["statut_candidature"] in ("EN_ATTENTE", "EN_COURS")]
    if not cands:
        vide("Aucun dossier", "Déposez d'abord une candidature pour pouvoir joindre des pièces.")
    else:
        choix = st.selectbox("Dossier", list(par_id), format_func=libelle, key="sel_pieces")
        c = par_id[choix]
        decide = c["statut_candidature"] in ("ACCEPTEE", "REFUSEE")
        section("Pièces du dossier", "Format PDF uniquement, vérifiées par le responsable (RG13).", "attach_file")

        if not docs[choix]:
            vide("Aucune pièce déposée", "Ajoutez votre CV, lettre de motivation et relevé de notes.")
        for d in docs[choix]:
            txt, ton = tuple_statut(STATUT_PIECE, d["statut_verification"])
            st.html(f'<div class="ge-fichier"><div class="ge-fichier__tuile">PDF</div><div>'
                    f'<div class="ge-fichier__nom">{e(TYPES_PIECE.get(d["type_document"], d["type_document"]))}</div>'
                    f'<div class="ge-fichier__meta">déposée le {fmt(pick(d, COLS_DATE_DOC))} · '
                    f'secure_uploads/cand_{choix}/</div></div>'
                    f'<div style="margin-left:auto">{badge(txt, ton)}</div></div>')
            fichier = preparer_telechargement(user, d[PK_DOCUMENT])
            if fichier:
                contenu_pdf, nom_pdf = fichier
                st.download_button("Télécharger", data=contenu_pdf, file_name=nom_pdf,
                                   mime="application/pdf", icon=":material/download:",
                                   key=f"dl_etu_{d[PK_DOCUMENT]}")
                     

        if decide:
            note("RG13 : Ajout de document impossible après décision finale.", "lock")
        else:
            refusees = [d for d in docs[choix] if d["statut_verification"] == "REFUSE"]
            for d in refusees:
                with st.container(key=f"ge_carte_alerte_remplacer_{d[PK_DOCUMENT]}"):
                    section("Remplacer une pièce refusée",
                            f"Nouvelle version : {TYPES_PIECE.get(d['type_document'], d['type_document'])}",
                            "published_with_changes")
                    with st.form(f"form_remp_{d[PK_DOCUMENT]}", border=False):
                        f = st.file_uploader("Nouveau fichier PDF", type=["pdf"], key=f"up_remp_{d[PK_DOCUMENT]}")
                        if st.form_submit_button("Déposer la nouvelle version", type="primary",
                                                 icon=":material/upload:", width="stretch"):
                            if f is None:
                                st.error("Sélectionnez un fichier PDF.")
                            else:
                                ok, res = remplacer(choix, d, f)
                                if ok:
                                    st.session_state["flash_dossiers"] = \
                                        "Nouvelle version déposée ; l'ancienne est marquée « Remplacée »."
                                    st.rerun()
                                else:
                                    st.error(res)

            section("Déposer une pièce", "Type de pièce et fichier PDF.", "upload_file")
            with st.form("form_depot", border=False, clear_on_submit=True):
                type_doc = st.selectbox("Type de pièce", list(TYPES_PIECE), format_func=TYPES_PIECE.get)
                f = st.file_uploader("Fichier PDF", type=["pdf"], key="up_new")
                if st.form_submit_button("Déposer la pièce", type="primary", icon=":material/upload:",
                                         width="stretch"):
                    if f is None:
                        st.error("Sélectionnez un fichier PDF.")
                    else:
                        ok, res = deposer(choix, type_doc, f)
                        if ok:
                            st.session_state["flash_dossiers"] = "Pièce déposée : en attente de vérification."
                            st.rerun()
                        else:
                            st.error(res)

# ================================================================ 3. Ma mobilité
with t_mob:
    acceptees = [c for c in cands if c["statut_candidature"] == "ACCEPTEE"]
    if not acceptees:
        vide("Pas encore de mobilité", "Votre mobilité apparaît ici dès qu'une candidature est acceptée.")
    for c in acceptees:
        mob = fetch_one("SELECT * FROM MOBILITE WHERE id_candidature = %s", (c["id_candidature"],))
        resp = fetch_one(
            "SELECT u.prenom, u.nom, u.email FROM ETABLISSEMENT_PARTENAIRE ep "
            "JOIN UTILISATEUR u ON u.id_utilisateur = ep.id_responsable WHERE ep.id_etablissement = %s",
            (c["id_etablissement_accueil"],))
        statut = (mob or {}).get("statut_mobilite")
        txt, ton = tuple_statut(STATUT_MOBILITE, statut) if statut else ("À planifier", "neutre")
        with st.container(key=f"ge_dest_mob_{c['id_candidature']}"):
            st.html(f'<div class="ge-dest__haut"><div><div class="ge-dest__ville">{e(c["ville"])}</div>'
                    f'<div class="ge-dest__pays">{e(c["pays"])}</div></div>'
                    f'<div class="ge-dest__etat">{badge(txt, ton)}</div></div>'
                    f'<div class="ge-dest__corps"><div class="ge-dest__etab">{icone("account_balance")}'
                    f'{e(c["nom_etablissement"])}</div><div class="ge-dest__titre">{e(c["titre"])}</div>'
                    f'<div class="ge-dest__infos">'
                    f'<div><span>Départ</span><b>{fmt((mob or {}).get("date_depart"))}</b></div>'
                    f'<div><span>Retour</span><b>{fmt((mob or {}).get("date_retour"))}</b></div>'
                    f'<div><span>Décision</span><b>{fmt(pick(decisions[c["id_candidature"]], COLS_DATE_DECISION))}</b></div>'
                    f'</div>'
                    + (f'<div class="ge-responsable"><div><b>{e(resp["prenom"])} {e(resp["nom"])}</b>'
                       f'<div>{e(resp["email"])}</div></div></div>' if resp else "")
                    + '</div>')
        if not mob:
            note("Le responsable du partenaire n'a pas encore planifié votre séjour.", "hourglass_empty")
        elif statut == "ANNULEE":
            note("Cette mobilité a été annulée ; la place a été libérée sur l'offre.", "cancel")
        else:
            niveau = {"PLANIFIEE": 1, "EN_COURS": 2, "TERMINEE": 4}[statut]
            etapes = [("Acceptée", fmt(pick(decisions[c["id_candidature"]], COLS_DATE_DECISION))),
                      ("Planifiée", ""), ("En cours", f"depuis le {fmt(mob.get('date_depart'))}"),
                      ("Terminée", fmt(mob.get("date_retour")))]
            html_etapes = ""
            for i, (nom, dt) in enumerate(etapes):
                etat = "fait" if i < niveau else ("actuel" if i == niveau else "")
                ic = "check" if etat == "fait" else ("radio_button_checked" if etat == "actuel" else "radio_button_unchecked")
                if i:
                    html_etapes += f'<div class="ge-etapes__trait{" ge-etapes__trait--fait" if i <= niveau else ""}"></div>'
                html_etapes += (f'<div class="ge-etapes__pas{" ge-etapes__pas--" + etat if etat else ""}">'
                                f'<div class="ge-etapes__rond">{icone(ic)}</div>'
                                f'<div class="ge-etapes__nom">{nom}</div><div class="ge-etapes__date">{e(dt)}</div></div>')
            st.html(f'<div class="ge-etapes">{html_etapes}</div>')

# ================================================================ 4. Mon profil
with t_profil:
    origine = fetch_one("SELECT nom_etablissement FROM ETABLISSEMENT WHERE id_etablissement = %s",
                        (user.get("id_etablissement_origine"),)) or {}
    section("Identité", "Ces informations sont en lecture seule.", "badge")
    st.html(f'<div class="ge-resume"><div><span>Nom</span><b>{e(user["prenom"])} {e(user["nom"])}</b></div>'
            f'<div><span>Email</span><b>{e(user["email"])}</b></div>'
            f'<div><span>Établissement d\'origine</span><b>{e(origine.get("nom_etablissement", "—"))}</b></div></div>')
    section("Parcours", "Filière et niveau modifiables.", "school")
    with st.form("form_profil", border=False):
        filiere = st.text_input("Filière", value=user.get("filiere") or "")
        niveau = st.text_input("Niveau", value=user.get("niveau") or "")
        if st.form_submit_button("Enregistrer mon profil", type="primary", icon=":material/save:", width="stretch"):
            if not filiere.strip() or not niveau.strip():
                st.error("Renseignez la filière et le niveau.")
            else:
                ok, res = execute_query("UPDATE ETUDIANT SET filiere = %s, niveau = %s WHERE id_utilisateur = %s",
                                        (filiere.strip(), niveau.strip(), ID_ETU))
                if ok:
                    st.session_state["user"]["filiere"] = filiere.strip()   # rafraîchit la session
                    st.session_state["user"]["niveau"] = niveau.strip()
                    st.session_state["flash_dossiers"] = "Profil enregistré."
                    st.rerun()
                else:
                    st.error(res)
