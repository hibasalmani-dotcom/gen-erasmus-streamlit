"""Point d'entrée : charte visuelle, connexion, session et menu selon le profil (Membre 2).

Ce fichier est exécuté avant chaque page (st.navigation) : le CSS commun y est donc
injecté une seule fois et toutes les pages en héritent sans rien importer.
"""
import base64
import html

import streamlit as st

from auth import authenticate
from db import fetch_one

st.set_page_config(
    page_title="GEN Erasmus",
    page_icon=":material/travel_explore:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================================
# 1. CHARTE : CSS COMMUN, LOGOS, ILLUSTRATION (blueprint, parties 4.1 à 4.7)
# ============================================================================
CSS_COMMUN = r"""
@import url("https://fonts.googleapis.com/css2?family=Sora:wght@500;600;700&family=Instrument+Sans:wght@400;500;600;700&display=swap");
@import url("https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@24,450,0,0&display=swap");

:root {
  --ge-saphir: #011245;  --ge-saphir-2: #0B2263;  --ge-saphir-3: #22397E;
  --ge-royal: #254BCF;   --ge-royal-fonce: #1C3BA8;
  --ge-pastel: #E8EEFF;  --ge-blanc: #FFFFFF;     --ge-fond: #F5F7FC;
  --ge-texte: #011245;   --ge-texte-2: #4A5368;   --ge-texte-3: #6B7389;
  --ge-filet: #E3E8F3;   --ge-filet-fort: #CDD5E6; --ge-surface: #F7F9FE;
  --ge-vert: #127A55;  --ge-vert-pale: #E3F4EC;
  --ge-rouge: #B42318; --ge-rouge-pale: #FDECEC;
  --ge-ambre: #93580A; --ge-ambre-pale: #FFF3DC;
  --ge-gris: #4A5368;  --ge-gris-pale: #EEF1F7;
  --ge-titre: "Sora", "Segoe UI", system-ui, sans-serif;
  --ge-corps: "Instrument Sans", "Segoe UI", system-ui, sans-serif;
  --ge-r-s: 8px; --ge-r: 12px; --ge-r-l: 16px; --ge-r-xl: 20px;
  --ge-ombre: 0 1px 2px rgba(1,18,69,.04), 0 4px 14px rgba(1,18,69,.05);
  --ge-ombre-forte: 0 2px 4px rgba(1,18,69,.05), 0 12px 32px rgba(1,18,69,.10);
}

/* ---------- 1. Fondations ---------- */
.stApp { background: var(--ge-fond); color: var(--ge-texte); font-family: var(--ge-corps); }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stDecoration"] { display: none; }
[data-testid="stMainBlockContainer"] { max-width: 1240px; padding: 2.2rem 2.4rem 4rem; }
.stApp h1, .stApp h2, .stApp h3 { font-family: var(--ge-titre); color: var(--ge-texte); letter-spacing: -.015em; }
.stApp p, .stApp li, .stApp label { font-family: var(--ge-corps); }
[data-testid="stWidgetLabel"] p { font-weight: 600; font-size: .84rem; color: var(--ge-texte-2); }

/* Champs */
[data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="select"] > div {
  border-radius: 10px !important; background: var(--ge-blanc); border-color: var(--ge-filet-fort) !important; }
[data-baseweb="input"]:focus-within, [data-baseweb="textarea"]:focus-within, [data-baseweb="select"] > div:focus-within {
  border-color: var(--ge-royal) !important; box-shadow: 0 0 0 3px rgba(37,75,207,.15); }

/* Boutons : 40 px, rayon 10 px */
[data-testid^="stBaseButton"] { min-height: 40px; border-radius: 10px; font-family: var(--ge-corps); font-weight: 600; font-size: .92rem; }
[data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"] {
  background: var(--ge-royal); border: 1px solid var(--ge-royal); color: #FFFFFF; box-shadow: 0 1px 2px rgba(28,59,168,.3); }
[data-testid="stBaseButton-primary"]:hover, [data-testid="stBaseButton-primaryFormSubmit"]:hover {
  background: var(--ge-royal-fonce); border-color: var(--ge-royal-fonce); color: #FFFFFF; }
[data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-secondaryFormSubmit"] {
  background: var(--ge-blanc); border: 1px solid var(--ge-filet-fort); color: var(--ge-saphir); }
[data-testid="stBaseButton-secondary"]:hover, [data-testid="stBaseButton-secondaryFormSubmit"]:hover {
  border-color: var(--ge-royal); color: var(--ge-royal); background: var(--ge-pastel); }
[data-testid^="stBaseButton"]:disabled { background: var(--ge-gris-pale); border-color: var(--ge-filet); color: var(--ge-texte-3); box-shadow: none; }
[data-testid^="stBaseButton"]:focus-visible { outline: 2px solid var(--ge-royal); outline-offset: 2px; }

/* Onglets : soulignement royal */
[data-testid="stTabs"] [role="tablist"] { gap: 4px; border-bottom: 1px solid var(--ge-filet); }
[data-testid="stTabs"] [role="tab"] { padding: 10px 16px; font-weight: 600; color: var(--ge-texte-2); }
[data-testid="stTabs"] [role="tab"] p { font-size: .93rem; font-weight: 600; }
[data-testid="stTabs"] [role="tab"][aria-selected="true"] { color: var(--ge-royal); }
[data-testid="stTabs"] [data-baseweb="tab-highlight"] { background: var(--ge-royal); height: 3px; border-radius: 3px; }
[data-testid="stTabs"] [data-baseweb="tab-border"] { display: none; }

/* Messages */
[data-testid="stAlertContainer"] { border-radius: var(--ge-r); border: 1px solid transparent; padding: 14px 16px; }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) { background: var(--ge-vert-pale); border-color: rgba(18,122,85,.25); color: #0D5C40; }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) { background: var(--ge-rouge-pale); border-color: rgba(180,35,24,.25); color: #8E1C13; }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) { background: var(--ge-ambre-pale); border-color: rgba(147,88,10,.3); color: #774706; }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) { background: var(--ge-pastel); border-color: rgba(37,75,207,.2); color: #1C3BA8; }

/* Fenêtre de confirmation */
div[role="dialog"] { border-radius: var(--ge-r-xl) !important; box-shadow: var(--ge-ombre-forte) !important; }
div[role="dialog"] h2 { font-family: var(--ge-titre); font-weight: 600; font-size: 1.3rem; }

/* Indicateurs natifs */
[data-testid="stMetric"] { background: var(--ge-blanc); border: 1px solid var(--ge-filet); border-radius: var(--ge-r-l);
  padding: 18px 20px; box-shadow: var(--ge-ombre); border-top: 3px solid var(--ge-royal); }
[data-testid="stMetricLabel"] p { font-weight: 600; font-size: .86rem; color: var(--ge-texte-2); }
[data-testid="stMetricValue"] { font-family: var(--ge-titre); font-weight: 600; font-size: 2rem; color: var(--ge-saphir); }
[data-testid="stMetricDelta"] { font-size: .8rem; color: var(--ge-texte-3); background: none; padding: 0; }
[data-testid="stMetricLabel"] [data-testid="stIconMaterial"] { color: var(--ge-royal); }
[data-testid="stDataFrame"] { border: 1px solid var(--ge-filet); border-radius: var(--ge-r); overflow: hidden; background: var(--ge-blanc); }
/* La barre d'outils native du tableau (bouton « Download as CSV ») est placée au-dessus de la grille :
   sans cette règle, le overflow: hidden ci-dessus la rognait et le téléchargement était inaccessible.
   position: static la rattache au conteneur parent ; rendu au repos identique au pixel près. */
[data-testid="stDataFrame"] { position: static; }

/* ---------- 2. Barre latérale ---------- */
[data-testid="stSidebar"] { background: var(--ge-saphir); border-right: none; }
[data-testid="stSidebar"] p { font-family: var(--ge-corps); }
[data-testid="stSidebarHeader"] { padding: 22px 20px 12px 22px; }
[data-testid="stSidebarNav"] { padding: 6px 12px 0; }
[data-testid="stSidebarNavLink"] { border-radius: 10px; padding: 10px 12px; margin: 3px 0; }
[data-testid="stSidebarNavLink"] p { color: #C3CDEB !important; font-weight: 500; font-size: .93rem; }
[data-testid="stSidebarNavLink"] [data-testid="stIconMaterial"] { color: #8EA2DA !important; }
[data-testid="stSidebarNavLink"]:hover { background: rgba(255,255,255,.07); }
[data-testid="stSidebarNavLink"][aria-current="page"] { background: var(--ge-pastel); }
[data-testid="stSidebarNavLink"][aria-current="page"] p { color: var(--ge-saphir) !important; font-weight: 600; }
[data-testid="stSidebarNavLink"][aria-current="page"] [data-testid="stIconMaterial"] { color: var(--ge-royal) !important; }
[data-testid="stSidebarUserContent"] { padding: 8px 18px 24px; }
[data-testid="stSidebarUserContent"] [data-testid="stBaseButton-secondary"] {
  background: transparent; border: 1px solid var(--ge-saphir-3); color: #C3CDEB; min-height: 36px; font-weight: 500; }
[data-testid="stSidebarUserContent"] [data-testid="stBaseButton-secondary"]:hover { background: rgba(255,255,255,.07); color: #FFFFFF; }
.ge-profil { display: flex; gap: 12px; align-items: center; padding: 14px; margin: 18px 0 10px; border-radius: var(--ge-r-l);
  background: var(--ge-saphir-2); border: 1px solid var(--ge-saphir-3); }
.ge-profil__nom { color: #FFFFFF; font-weight: 600; font-size: .93rem; line-height: 1.25; }
.ge-profil__email { color: #93A3CF; font-size: .76rem; margin: 2px 0 6px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.ge-profil__ratt { margin: 10px 2px 12px; font-size: .78rem; color: #93A3CF; }
.ge-profil__ratt b { display: block; color: #E8EEFF; font-size: .86rem; font-weight: 600; margin-top: 2px; }

/* ---------- 3. Composants HTML ---------- */
.ge-icone { font-family: "Material Symbols Rounded"; font-weight: normal; font-style: normal; font-size: 20px; line-height: 1;
  display: inline-block; white-space: nowrap; font-feature-settings: "liga";
  font-variation-settings: "FILL" 0, "wght" 450, "GRAD" 0, "opsz" 24; vertical-align: middle; }

.ge-entete { display: flex; align-items: flex-end; justify-content: space-between; gap: 24px; flex-wrap: wrap; margin: 0 0 24px; }
.ge-entete__titre { font-family: var(--ge-titre); font-weight: 600; font-size: 1.95rem; line-height: 1.12; letter-spacing: -.025em; color: var(--ge-saphir); margin: 0; }
.ge-entete__chapeau { font-size: 1rem; line-height: 1.55; color: var(--ge-texte-2); margin: 8px 0 0; max-width: 66ch; }
.ge-entete__contexte { display: inline-flex; align-items: center; gap: 8px; padding: 8px 14px; border-radius: 999px;
  background: var(--ge-pastel); color: var(--ge-saphir); font-size: .86rem; font-weight: 600; }
.ge-entete__contexte .ge-icone { color: var(--ge-royal); font-size: 18px; }

.ge-section { display: flex; align-items: center; gap: 12px; margin: 4px 0 14px; }
.ge-section .ge-icone { width: 34px; height: 34px; border-radius: 10px; display: grid; place-items: center;
  background: var(--ge-pastel); color: var(--ge-royal); font-size: 19px; }
.ge-section__titre { font-family: var(--ge-titre); font-weight: 600; font-size: 1.06rem; color: var(--ge-saphir); margin: 0; }
.ge-section__sous-titre { font-size: .84rem; color: var(--ge-texte-3); margin: 2px 0 0; }

[class*="st-key-ge_carte"], [class*="st-key-ge_panneau"] { background: var(--ge-blanc); border: 1px solid var(--ge-filet);
  border-radius: var(--ge-r-l); padding: 20px 22px; box-shadow: var(--ge-ombre); }
[class*="st-key-ge_panneau"] { padding: 14px 18px 6px; }
[class*="st-key-ge_carte_alerte"] { border-color: #F1D7A6; box-shadow: inset 4px 0 0 #D99A2B, var(--ge-ombre); }

.ge-stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin: 0 0 24px; }
.ge-stat { background: var(--ge-blanc); border: 1px solid var(--ge-filet); border-radius: var(--ge-r-l); padding: 16px 18px; box-shadow: var(--ge-ombre); }
.ge-stat__haut { display: flex; align-items: center; gap: 10px; }
.ge-stat__tuile { width: 36px; height: 36px; border-radius: 10px; display: grid; place-items: center; background: var(--ge-pastel); color: var(--ge-royal); flex: none; }
.ge-stat__libelle { font-size: .86rem; font-weight: 600; color: var(--ge-texte-2); }
.ge-stat__valeur { font-family: var(--ge-titre); font-weight: 600; font-size: 1.9rem; line-height: 1; color: var(--ge-saphir); margin-top: 14px; }
.ge-stat__detail { font-size: .8rem; color: var(--ge-texte-3); margin-top: 7px; }
.ge-ton-saphir .ge-stat__tuile { background: var(--ge-saphir); color: #FFFFFF; }
.ge-ton-vert .ge-stat__tuile { background: var(--ge-vert-pale); color: var(--ge-vert); }
.ge-ton-ambre .ge-stat__tuile { background: var(--ge-ambre-pale); color: var(--ge-ambre); }
.ge-ton-rouge .ge-stat__tuile { background: var(--ge-rouge-pale); color: var(--ge-rouge); }

.ge-jauge { height: 6px; border-radius: 6px; background: #E6EBF7; overflow: hidden; }
.ge-jauge > span { display: block; height: 100%; border-radius: 6px; background: var(--ge-royal); }
.ge-jauge--plein > span { background: var(--ge-rouge); }

.ge-badge { display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 999px; font-size: .76rem;
  font-weight: 600; line-height: 1.25; white-space: nowrap; }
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
.ge-badge--sombre { background: rgba(232,238,255,.14); color: #E8EEFF; }

.ge-table-cadre { background: var(--ge-blanc); border: 1px solid var(--ge-filet); border-radius: var(--ge-r-l); overflow-x: auto; box-shadow: var(--ge-ombre); }
.ge-table { width: 100%; border-collapse: collapse; font-size: .9rem; }
.ge-table thead th { text-align: left; padding: 12px 16px; background: var(--ge-surface); color: var(--ge-texte-2); font-size: .8rem;
  font-weight: 600; border-bottom: 1px solid var(--ge-filet); white-space: nowrap; }
.ge-table tbody td { padding: 13px 16px; border-bottom: 1px solid #EEF1F8; vertical-align: middle; }
.ge-table tbody tr:last-child td { border-bottom: none; }
.ge-table tbody tr:hover td { background: #FAFBFF; }
.ge-cellule__principal { font-weight: 600; color: var(--ge-saphir); }
.ge-cellule__secondaire { font-size: .8rem; color: var(--ge-texte-3); margin-top: 2px; }
.ge-cellule__vide { color: var(--ge-texte-3); }
.ge-table-pied { font-size: .8rem; color: var(--ge-texte-3); margin: 10px 2px 0; }
.ge-table td .ge-avatar { margin-right: 10px; float: left; }

.ge-avatar { width: 38px; height: 38px; border-radius: 50%; display: grid; place-items: center; flex: none; background: var(--ge-royal);
  color: #FFFFFF; font-family: var(--ge-titre); font-weight: 600; font-size: .85rem; }

.ge-vide { display: flex; gap: 16px; align-items: flex-start; padding: 22px 24px; border-radius: var(--ge-r-l);
  border: 1.5px dashed var(--ge-filet-fort); background: var(--ge-blanc); }
.ge-vide .ge-icone { font-size: 28px; color: var(--ge-royal); }
.ge-vide strong { display: block; font-family: var(--ge-titre); font-weight: 600; color: var(--ge-saphir); margin-bottom: 4px; }
.ge-vide span { color: var(--ge-texte-2); font-size: .92rem; }
.ge-note { display: flex; gap: 8px; align-items: flex-start; font-size: .84rem; line-height: 1.5; color: var(--ge-texte-2); margin: 6px 0; }
.ge-note .ge-icone { font-size: 17px; color: var(--ge-royal); margin-top: 1px; }

.ge-resume { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px 20px; }
.ge-resume div span { display: block; font-size: .78rem; color: var(--ge-texte-3); }
.ge-resume div b { display: block; font-weight: 600; color: var(--ge-saphir); margin-top: 2px; font-size: .92rem; }

.ge-controle { display: flex; gap: 10px; align-items: flex-start; font-size: .88rem; padding: 6px 0; color: var(--ge-texte); }
.ge-controle .ge-icone { font-size: 19px; }
.ge-controle--ok .ge-icone { color: var(--ge-vert); }
.ge-controle--ko { color: #8E1C13; } .ge-controle--ko .ge-icone { color: var(--ge-rouge); }

.ge-chrono { margin: 6px 0 0 6px; }
.ge-chrono__pas { position: relative; padding: 0 0 22px 30px; border-left: 2px solid var(--ge-filet); }
.ge-chrono__pas:last-child { border-left-color: transparent; padding-bottom: 0; }
.ge-chrono__pas::before { content: ""; position: absolute; left: -9px; top: 0; width: 16px; height: 16px; border-radius: 50%;
  background: var(--ge-blanc); border: 2px solid var(--ge-filet-fort); }
.ge-chrono__pas--fait { border-left-color: var(--ge-royal); }
.ge-chrono__pas--fait::before { background: var(--ge-royal); border-color: var(--ge-royal); }
.ge-chrono__pas--actuel::before { border-color: var(--ge-royal); box-shadow: 0 0 0 4px var(--ge-pastel); }
.ge-chrono__titre { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; font-weight: 600; color: var(--ge-saphir); }
.ge-chrono__detail { font-size: .84rem; color: var(--ge-texte-2); margin-top: 3px; }

.ge-etapes { display: flex; align-items: flex-start; margin: 8px 0 4px; }
.ge-etapes__pas { display: flex; flex-direction: column; align-items: center; gap: 6px; min-width: 104px; text-align: center; }
.ge-etapes__rond { width: 32px; height: 32px; border-radius: 50%; display: grid; place-items: center; background: var(--ge-blanc);
  border: 2px solid var(--ge-filet-fort); color: var(--ge-texte-3); }
.ge-etapes__rond .ge-icone { font-size: 18px; }
.ge-etapes__pas--fait .ge-etapes__rond { background: var(--ge-royal); border-color: var(--ge-royal); color: #FFFFFF; }
.ge-etapes__pas--actuel .ge-etapes__rond { border-color: var(--ge-royal); color: var(--ge-royal); box-shadow: 0 0 0 4px var(--ge-pastel); }
.ge-etapes__nom { font-size: .82rem; font-weight: 600; color: var(--ge-saphir); }
.ge-etapes__date { font-size: .75rem; color: var(--ge-texte-3); }
.ge-etapes__trait { flex: 1; height: 2px; background: var(--ge-filet); margin-top: 16px; min-width: 24px; }
.ge-etapes__trait--fait { background: var(--ge-royal); }

.ge-fichier { display: flex; align-items: center; gap: 12px; }
.ge-fichier__tuile { width: 38px; height: 44px; border-radius: 8px; background: var(--ge-pastel); color: var(--ge-royal);
  display: grid; place-items: center; flex: none; font-size: .62rem; font-weight: 700; letter-spacing: .04em; }
.ge-fichier__nom { font-weight: 600; color: var(--ge-saphir); }
.ge-fichier__meta { font-size: .78rem; color: var(--ge-texte-3); margin-top: 2px; }

[class*="st-key-ge_dest"] { background: var(--ge-blanc); border: 1px solid var(--ge-filet); border-radius: var(--ge-r-xl);
  box-shadow: var(--ge-ombre); padding: 0 0 18px; overflow: hidden; gap: 14px; }
[class*="st-key-ge_dest"] [data-testid="stElementContainer"]:has(button) { padding: 0 20px; }
.ge-dest__haut { display: flex; align-items: center; gap: 14px; padding: 18px 20px; background: var(--ge-pastel); }
.ge-drapeau { width: 42px; height: 28px; border-radius: 5px; box-shadow: 0 0 0 1px rgba(1,18,69,.12); flex: none; object-fit: cover; }
.ge-dest__ville { font-family: var(--ge-titre); font-weight: 600; font-size: 1.45rem; line-height: 1.05; color: var(--ge-saphir); }
.ge-dest__pays { font-size: .84rem; font-weight: 600; color: var(--ge-texte-2); margin-top: 3px; }
.ge-dest__etat { margin-left: auto; }
.ge-dest__corps { padding: 0 20px; }
.ge-dest__etab { display: flex; align-items: center; gap: 6px; font-size: .86rem; color: var(--ge-texte-2); }
.ge-dest__etab .ge-icone { font-size: 17px; color: var(--ge-royal); }
.ge-dest__titre { font-family: var(--ge-titre); font-weight: 600; font-size: 1.04rem; line-height: 1.35; color: var(--ge-saphir); margin: 10px 0 6px; }
.ge-dest__desc { font-size: .88rem; line-height: 1.55; color: var(--ge-texte-2); margin: 0 0 14px;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.ge-dest__infos { display: grid; grid-template-columns: 1.25fr 1fr 1fr; gap: 12px; padding: 12px 14px; border-radius: var(--ge-r);
  background: var(--ge-surface); border: 1px solid #EDF1FA; }
.ge-dest__infos span { display: block; font-size: .74rem; color: var(--ge-texte-3); }
.ge-dest__infos b { display: block; font-size: .86rem; font-weight: 600; color: var(--ge-saphir); margin-top: 2px; }
.ge-dest__infos small { display: block; font-size: .74rem; color: var(--ge-texte-3); margin-top: 1px; }
.ge-dest__infos small.ge-urgent { color: var(--ge-ambre); font-weight: 600; }
.ge-dest__infos .ge-jauge { margin-top: 6px; }

.ge-partenaire__haut { display: flex; align-items: center; gap: 12px; }
.ge-partenaire__nom { font-family: var(--ge-titre); font-weight: 600; font-size: 1rem; line-height: 1.3; color: var(--ge-saphir); }
.ge-partenaire__lieu { font-size: .82rem; color: var(--ge-texte-3); margin-top: 2px; }
.ge-responsable { display: flex; align-items: center; gap: 12px; padding: 12px; margin: 12px 0 2px; border-radius: var(--ge-r);
  background: var(--ge-surface); border: 1px solid #EDF1FA; font-size: .86rem; }
.ge-responsable b { color: var(--ge-saphir); }
.ge-responsable div div { font-size: .78rem; color: var(--ge-texte-3); }

/* ---------- 4. Connexion ---------- */
.ge-connexion-visuel { display: flex; flex-direction: column; justify-content: space-between; gap: 18px; min-height: calc(100vh - 3.2rem);
  padding: 32px 40px 30px; border-radius: var(--ge-r-xl); background: var(--ge-saphir); color: #FFFFFF; overflow: hidden; }
.ge-connexion-visuel__carte { display: flex; justify-content: center; align-items: center; flex: 1; min-height: 0; }
.ge-connexion-visuel__carte img { width: 100%; max-width: 430px; max-height: 50vh; object-fit: contain; }
.ge-connexion-visuel__accroche { font-family: var(--ge-titre); font-weight: 600; font-size: 1.5rem; line-height: 1.28; letter-spacing: -.02em; margin: 0; max-width: 24ch; }
.ge-connexion-visuel__texte { color: #A9B7E0; font-size: .95rem; line-height: 1.55; margin: 10px 0 0; max-width: 42ch; }
.ge-connexion-aide { display: flex; gap: 8px; align-items: center; font-size: .84rem; color: var(--ge-texte-2); margin: 14px 4px 0; }
.ge-connexion-aide .ge-icone { font-size: 17px; color: var(--ge-royal); }
.ge-connexion-formulaire { padding: 9vh 8% 0; }
.ge-connexion-formulaire__titre { font-family: var(--ge-titre); font-weight: 600; font-size: 2rem; letter-spacing: -.025em; color: var(--ge-saphir); margin: 28px 0 8px; }
.ge-connexion-formulaire__texte { color: var(--ge-texte-2); font-size: .98rem; line-height: 1.55; margin: 0 0 24px; }
[class*="st-key-ge_connexion"] [data-testid="stForm"] { background: var(--ge-blanc); border: 1px solid var(--ge-filet);
  border-radius: var(--ge-r-l); padding: 24px 24px 20px; box-shadow: var(--ge-ombre-forte); }

/* ---------- 5. Accessibilité ---------- */
@media (prefers-reduced-motion: reduce) { * { transition: none !important; animation: none !important; } }
@media (max-width: 900px) { .ge-connexion-visuel { min-height: auto; } .ge-connexion-visuel__carte { display: none; }
  .ge-dest__infos { grid-template-columns: 1fr 1fr; } }
"""

LOGO_CLAIR = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 40" width="200" height="40">
<g fill="none" stroke="#E8EEFF" stroke-width="2.2" stroke-linecap="round"><circle cx="19" cy="20" r="13"/><ellipse cx="19" cy="20" rx="5.5" ry="13"/><path d="M6 20h26M8 13h22M8 27h22"/></g>
<text x="44" y="27" font-family="Sora, Segoe UI, Arial, sans-serif" font-size="19" font-weight="700" fill="#FFFFFF">GEN <tspan font-weight="500" fill="#8EA2DA">Erasmus</tspan></text></svg>"""

LOGO_SAPHIR = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 40" width="200" height="40">
<g fill="none" stroke="#254BCF" stroke-width="2.2" stroke-linecap="round"><circle cx="19" cy="20" r="13"/><ellipse cx="19" cy="20" rx="5.5" ry="13"/><path d="M6 20h26M8 13h22M8 27h22"/></g>
<text x="44" y="27" font-family="Sora, Segoe UI, Arial, sans-serif" font-size="19" font-weight="700" fill="#011245">GEN <tspan font-weight="500" fill="#254BCF">Erasmus</tspan></text></svg>"""

ILLUSTRATION = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 430 310"><g fill="#22397E" opacity=".75"><circle cx="42" cy="208" r="1.7"/><circle cx="53" cy="175" r="1.7"/><circle cx="53" cy="186" r="1.7"/><circle cx="53" cy="197" r="1.7"/><circle cx="53" cy="208" r="1.7"/><circle cx="53" cy="219" r="1.7"/><circle cx="64" cy="164" r="1.7"/><circle cx="64" cy="175" r="1.7"/><circle cx="64" cy="186" r="1.7"/><circle cx="64" cy="197" r="1.7"/><circle cx="64" cy="208" r="1.7"/><circle cx="64" cy="219" r="1.7"/><circle cx="64" cy="230" r="1.7"/><circle cx="64" cy="241" r="1.7"/><circle cx="75" cy="164" r="1.7"/><circle cx="75" cy="175" r="1.7"/><circle cx="75" cy="186" r="1.7"/><circle cx="75" cy="197" r="1.7"/><circle cx="75" cy="208" r="1.7"/><circle cx="75" cy="219" r="1.7"/><circle cx="75" cy="230" r="1.7"/><circle cx="75" cy="241" r="1.7"/><circle cx="86" cy="164" r="1.7"/><circle cx="86" cy="175" r="1.7"/><circle cx="86" cy="186" r="1.7"/><circle cx="86" cy="197" r="1.7"/><circle cx="86" cy="208" r="1.7"/><circle cx="86" cy="219" r="1.7"/><circle cx="86" cy="230" r="1.7"/><circle cx="86" cy="241" r="1.7"/><circle cx="97" cy="164" r="1.7"/><circle cx="97" cy="175" r="1.7"/><circle cx="97" cy="186" r="1.7"/><circle cx="97" cy="197" r="1.7"/><circle cx="97" cy="208" r="1.7"/><circle cx="97" cy="219" r="1.7"/><circle cx="97" cy="230" r="1.7"/><circle cx="97" cy="241" r="1.7"/><circle cx="108" cy="153" r="1.7"/><circle cx="108" cy="164" r="1.7"/><circle cx="108" cy="175" r="1.7"/><circle cx="108" cy="186" r="1.7"/><circle cx="108" cy="197" r="1.7"/><circle cx="108" cy="208" r="1.7"/><circle cx="108" cy="219" r="1.7"/><circle cx="108" cy="230" r="1.7"/><circle cx="108" cy="241" r="1.7"/><circle cx="119" cy="131" r="1.7"/><circle cx="119" cy="142" r="1.7"/><circle cx="119" cy="153" r="1.7"/><circle cx="119" cy="164" r="1.7"/><circle cx="119" cy="175" r="1.7"/><circle cx="119" cy="186" r="1.7"/><circle cx="119" cy="197" r="1.7"/><circle cx="119" cy="208" r="1.7"/><circle cx="119" cy="219" r="1.7"/><circle cx="119" cy="230" r="1.7"/><circle cx="119" cy="241" r="1.7"/><circle cx="130" cy="109" r="1.7"/><circle cx="130" cy="120" r="1.7"/><circle cx="130" cy="131" r="1.7"/><circle cx="130" cy="142" r="1.7"/><circle cx="130" cy="153" r="1.7"/><circle cx="130" cy="164" r="1.7"/><circle cx="130" cy="175" r="1.7"/><circle cx="130" cy="186" r="1.7"/><circle cx="130" cy="197" r="1.7"/><circle cx="130" cy="208" r="1.7"/><circle cx="130" cy="219" r="1.7"/><circle cx="130" cy="230" r="1.7"/><circle cx="130" cy="241" r="1.7"/><circle cx="141" cy="87" r="1.7"/><circle cx="141" cy="98" r="1.7"/><circle cx="141" cy="109" r="1.7"/><circle cx="141" cy="120" r="1.7"/><circle cx="141" cy="131" r="1.7"/><circle cx="141" cy="142" r="1.7"/><circle cx="141" cy="153" r="1.7"/><circle cx="141" cy="164" r="1.7"/><circle cx="141" cy="175" r="1.7"/><circle cx="141" cy="186" r="1.7"/><circle cx="141" cy="197" r="1.7"/><circle cx="141" cy="208" r="1.7"/><circle cx="141" cy="219" r="1.7"/><circle cx="141" cy="230" r="1.7"/><circle cx="141" cy="241" r="1.7"/><circle cx="152" cy="54" r="1.7"/><circle cx="152" cy="65" r="1.7"/><circle cx="152" cy="76" r="1.7"/><circle cx="152" cy="87" r="1.7"/><circle cx="152" cy="98" r="1.7"/><circle cx="152" cy="109" r="1.7"/><circle cx="152" cy="120" r="1.7"/><circle cx="152" cy="131" r="1.7"/><circle cx="152" cy="142" r="1.7"/><circle cx="152" cy="153" r="1.7"/><circle cx="152" cy="164" r="1.7"/><circle cx="152" cy="175" r="1.7"/><circle cx="152" cy="186" r="1.7"/><circle cx="152" cy="197" r="1.7"/><circle cx="152" cy="208" r="1.7"/><circle cx="152" cy="219" r="1.7"/><circle cx="152" cy="230" r="1.7"/><circle cx="152" cy="241" r="1.7"/><circle cx="163" cy="54" r="1.7"/><circle cx="163" cy="65" r="1.7"/><circle cx="163" cy="76" r="1.7"/><circle cx="163" cy="87" r="1.7"/><circle cx="163" cy="98" r="1.7"/><circle cx="163" cy="109" r="1.7"/><circle cx="163" cy="120" r="1.7"/><circle cx="163" cy="131" r="1.7"/><circle cx="163" cy="142" r="1.7"/><circle cx="163" cy="153" r="1.7"/><circle cx="163" cy="164" r="1.7"/><circle cx="163" cy="175" r="1.7"/><circle cx="163" cy="186" r="1.7"/><circle cx="163" cy="197" r="1.7"/><circle cx="163" cy="208" r="1.7"/><circle cx="163" cy="219" r="1.7"/><circle cx="163" cy="230" r="1.7"/><circle cx="163" cy="241" r="1.7"/><circle cx="174" cy="43" r="1.7"/><circle cx="174" cy="54" r="1.7"/><circle cx="174" cy="65" r="1.7"/><circle cx="174" cy="76" r="1.7"/><circle cx="174" cy="87" r="1.7"/><circle cx="174" cy="98" r="1.7"/><circle cx="174" cy="109" r="1.7"/><circle cx="174" cy="120" r="1.7"/><circle cx="174" cy="131" r="1.7"/><circle cx="174" cy="142" r="1.7"/><circle cx="174" cy="153" r="1.7"/><circle cx="174" cy="164" r="1.7"/><circle cx="174" cy="175" r="1.7"/><circle cx="174" cy="186" r="1.7"/><circle cx="174" cy="197" r="1.7"/><circle cx="174" cy="208" r="1.7"/><circle cx="174" cy="219" r="1.7"/><circle cx="174" cy="230" r="1.7"/><circle cx="174" cy="241" r="1.7"/><circle cx="185" cy="43" r="1.7"/><circle cx="185" cy="54" r="1.7"/><circle cx="185" cy="65" r="1.7"/><circle cx="185" cy="76" r="1.7"/><circle cx="185" cy="87" r="1.7"/><circle cx="185" cy="98" r="1.7"/><circle cx="185" cy="109" r="1.7"/><circle cx="185" cy="120" r="1.7"/><circle cx="185" cy="131" r="1.7"/><circle cx="185" cy="142" r="1.7"/><circle cx="185" cy="153" r="1.7"/><circle cx="185" cy="164" r="1.7"/><circle cx="185" cy="175" r="1.7"/><circle cx="185" cy="186" r="1.7"/><circle cx="185" cy="197" r="1.7"/><circle cx="185" cy="208" r="1.7"/><circle cx="185" cy="219" r="1.7"/><circle cx="185" cy="230" r="1.7"/><circle cx="185" cy="241" r="1.7"/><circle cx="196" cy="32" r="1.7"/><circle cx="196" cy="43" r="1.7"/><circle cx="196" cy="54" r="1.7"/><circle cx="196" cy="65" r="1.7"/><circle cx="196" cy="76" r="1.7"/><circle cx="196" cy="87" r="1.7"/><circle cx="196" cy="98" r="1.7"/><circle cx="196" cy="109" r="1.7"/><circle cx="196" cy="120" r="1.7"/><circle cx="196" cy="131" r="1.7"/><circle cx="196" cy="142" r="1.7"/><circle cx="196" cy="153" r="1.7"/><circle cx="196" cy="164" r="1.7"/><circle cx="196" cy="175" r="1.7"/><circle cx="196" cy="186" r="1.7"/><circle cx="196" cy="197" r="1.7"/><circle cx="196" cy="208" r="1.7"/><circle cx="196" cy="219" r="1.7"/><circle cx="196" cy="230" r="1.7"/><circle cx="196" cy="241" r="1.7"/><circle cx="207" cy="32" r="1.7"/><circle cx="207" cy="43" r="1.7"/><circle cx="207" cy="54" r="1.7"/><circle cx="207" cy="65" r="1.7"/><circle cx="207" cy="76" r="1.7"/><circle cx="207" cy="87" r="1.7"/><circle cx="207" cy="98" r="1.7"/><circle cx="207" cy="109" r="1.7"/><circle cx="207" cy="120" r="1.7"/><circle cx="207" cy="131" r="1.7"/><circle cx="207" cy="142" r="1.7"/><circle cx="207" cy="153" r="1.7"/><circle cx="207" cy="164" r="1.7"/><circle cx="207" cy="175" r="1.7"/><circle cx="207" cy="186" r="1.7"/><circle cx="207" cy="197" r="1.7"/><circle cx="207" cy="208" r="1.7"/><circle cx="207" cy="219" r="1.7"/><circle cx="207" cy="230" r="1.7"/><circle cx="207" cy="241" r="1.7"/><circle cx="218" cy="21" r="1.7"/><circle cx="218" cy="32" r="1.7"/><circle cx="218" cy="43" r="1.7"/><circle cx="218" cy="54" r="1.7"/><circle cx="218" cy="65" r="1.7"/><circle cx="218" cy="76" r="1.7"/><circle cx="218" cy="87" r="1.7"/><circle cx="218" cy="98" r="1.7"/><circle cx="218" cy="109" r="1.7"/><circle cx="218" cy="120" r="1.7"/><circle cx="218" cy="131" r="1.7"/><circle cx="218" cy="142" r="1.7"/><circle cx="218" cy="153" r="1.7"/><circle cx="218" cy="164" r="1.7"/><circle cx="218" cy="175" r="1.7"/><circle cx="218" cy="186" r="1.7"/><circle cx="218" cy="197" r="1.7"/><circle cx="218" cy="208" r="1.7"/><circle cx="218" cy="219" r="1.7"/><circle cx="218" cy="230" r="1.7"/><circle cx="229" cy="21" r="1.7"/><circle cx="229" cy="32" r="1.7"/><circle cx="229" cy="43" r="1.7"/><circle cx="229" cy="54" r="1.7"/><circle cx="229" cy="65" r="1.7"/><circle cx="229" cy="76" r="1.7"/><circle cx="229" cy="87" r="1.7"/><circle cx="229" cy="98" r="1.7"/><circle cx="229" cy="109" r="1.7"/><circle cx="229" cy="120" r="1.7"/><circle cx="229" cy="131" r="1.7"/><circle cx="229" cy="142" r="1.7"/><circle cx="229" cy="153" r="1.7"/><circle cx="229" cy="164" r="1.7"/><circle cx="229" cy="175" r="1.7"/><circle cx="229" cy="186" r="1.7"/><circle cx="229" cy="197" r="1.7"/><circle cx="229" cy="208" r="1.7"/><circle cx="229" cy="219" r="1.7"/><circle cx="240" cy="21" r="1.7"/><circle cx="240" cy="32" r="1.7"/><circle cx="240" cy="43" r="1.7"/><circle cx="240" cy="54" r="1.7"/><circle cx="240" cy="65" r="1.7"/><circle cx="240" cy="76" r="1.7"/><circle cx="240" cy="87" r="1.7"/><circle cx="240" cy="98" r="1.7"/><circle cx="240" cy="109" r="1.7"/><circle cx="240" cy="120" r="1.7"/><circle cx="240" cy="131" r="1.7"/><circle cx="240" cy="142" r="1.7"/><circle cx="240" cy="153" r="1.7"/><circle cx="240" cy="164" r="1.7"/><circle cx="240" cy="175" r="1.7"/><circle cx="240" cy="186" r="1.7"/><circle cx="240" cy="197" r="1.7"/><circle cx="240" cy="208" r="1.7"/><circle cx="240" cy="219" r="1.7"/><circle cx="251" cy="21" r="1.7"/><circle cx="251" cy="32" r="1.7"/><circle cx="251" cy="43" r="1.7"/><circle cx="251" cy="54" r="1.7"/><circle cx="251" cy="65" r="1.7"/><circle cx="251" cy="76" r="1.7"/><circle cx="251" cy="87" r="1.7"/><circle cx="251" cy="98" r="1.7"/><circle cx="251" cy="109" r="1.7"/><circle cx="251" cy="120" r="1.7"/><circle cx="251" cy="131" r="1.7"/><circle cx="251" cy="142" r="1.7"/><circle cx="251" cy="153" r="1.7"/><circle cx="251" cy="164" r="1.7"/><circle cx="251" cy="175" r="1.7"/><circle cx="251" cy="186" r="1.7"/><circle cx="251" cy="197" r="1.7"/><circle cx="262" cy="21" r="1.7"/><circle cx="262" cy="32" r="1.7"/><circle cx="262" cy="43" r="1.7"/><circle cx="262" cy="54" r="1.7"/><circle cx="262" cy="65" r="1.7"/><circle cx="262" cy="76" r="1.7"/><circle cx="262" cy="87" r="1.7"/><circle cx="262" cy="98" r="1.7"/><circle cx="262" cy="109" r="1.7"/><circle cx="262" cy="120" r="1.7"/><circle cx="262" cy="131" r="1.7"/><circle cx="262" cy="142" r="1.7"/><circle cx="262" cy="153" r="1.7"/><circle cx="262" cy="164" r="1.7"/><circle cx="262" cy="175" r="1.7"/><circle cx="273" cy="21" r="1.7"/><circle cx="273" cy="32" r="1.7"/><circle cx="273" cy="43" r="1.7"/><circle cx="273" cy="54" r="1.7"/><circle cx="273" cy="65" r="1.7"/><circle cx="273" cy="76" r="1.7"/><circle cx="273" cy="87" r="1.7"/><circle cx="273" cy="98" r="1.7"/><circle cx="273" cy="109" r="1.7"/><circle cx="273" cy="120" r="1.7"/><circle cx="273" cy="131" r="1.7"/><circle cx="273" cy="142" r="1.7"/><circle cx="273" cy="153" r="1.7"/><circle cx="273" cy="164" r="1.7"/><circle cx="273" cy="175" r="1.7"/><circle cx="273" cy="186" r="1.7"/><circle cx="284" cy="21" r="1.7"/><circle cx="284" cy="32" r="1.7"/><circle cx="284" cy="43" r="1.7"/><circle cx="284" cy="54" r="1.7"/><circle cx="284" cy="65" r="1.7"/><circle cx="284" cy="76" r="1.7"/><circle cx="284" cy="87" r="1.7"/><circle cx="284" cy="98" r="1.7"/><circle cx="284" cy="109" r="1.7"/><circle cx="284" cy="120" r="1.7"/><circle cx="284" cy="131" r="1.7"/><circle cx="284" cy="142" r="1.7"/><circle cx="284" cy="153" r="1.7"/><circle cx="284" cy="164" r="1.7"/><circle cx="284" cy="175" r="1.7"/><circle cx="284" cy="186" r="1.7"/><circle cx="295" cy="21" r="1.7"/><circle cx="295" cy="32" r="1.7"/><circle cx="295" cy="43" r="1.7"/><circle cx="295" cy="54" r="1.7"/><circle cx="295" cy="65" r="1.7"/><circle cx="295" cy="76" r="1.7"/><circle cx="295" cy="87" r="1.7"/><circle cx="295" cy="98" r="1.7"/><circle cx="295" cy="109" r="1.7"/><circle cx="295" cy="120" r="1.7"/><circle cx="295" cy="131" r="1.7"/><circle cx="295" cy="142" r="1.7"/><circle cx="295" cy="153" r="1.7"/><circle cx="295" cy="164" r="1.7"/><circle cx="295" cy="175" r="1.7"/><circle cx="295" cy="186" r="1.7"/><circle cx="295" cy="197" r="1.7"/><circle cx="306" cy="21" r="1.7"/><circle cx="306" cy="32" r="1.7"/><circle cx="306" cy="43" r="1.7"/><circle cx="306" cy="54" r="1.7"/><circle cx="306" cy="65" r="1.7"/><circle cx="306" cy="76" r="1.7"/><circle cx="306" cy="87" r="1.7"/><circle cx="306" cy="98" r="1.7"/><circle cx="306" cy="109" r="1.7"/><circle cx="306" cy="120" r="1.7"/><circle cx="306" cy="131" r="1.7"/><circle cx="306" cy="142" r="1.7"/><circle cx="306" cy="153" r="1.7"/><circle cx="306" cy="164" r="1.7"/><circle cx="306" cy="175" r="1.7"/><circle cx="306" cy="186" r="1.7"/><circle cx="306" cy="197" r="1.7"/><circle cx="306" cy="208" r="1.7"/><circle cx="317" cy="21" r="1.7"/><circle cx="317" cy="32" r="1.7"/><circle cx="317" cy="43" r="1.7"/><circle cx="317" cy="54" r="1.7"/><circle cx="317" cy="65" r="1.7"/><circle cx="317" cy="76" r="1.7"/><circle cx="317" cy="87" r="1.7"/><circle cx="317" cy="98" r="1.7"/><circle cx="317" cy="109" r="1.7"/><circle cx="317" cy="120" r="1.7"/><circle cx="317" cy="131" r="1.7"/><circle cx="317" cy="142" r="1.7"/><circle cx="317" cy="153" r="1.7"/><circle cx="317" cy="164" r="1.7"/><circle cx="317" cy="175" r="1.7"/><circle cx="317" cy="186" r="1.7"/><circle cx="317" cy="197" r="1.7"/><circle cx="317" cy="208" r="1.7"/><circle cx="317" cy="219" r="1.7"/><circle cx="317" cy="230" r="1.7"/><circle cx="317" cy="241" r="1.7"/><circle cx="328" cy="21" r="1.7"/><circle cx="328" cy="32" r="1.7"/><circle cx="328" cy="43" r="1.7"/><circle cx="328" cy="54" r="1.7"/><circle cx="328" cy="65" r="1.7"/><circle cx="328" cy="76" r="1.7"/><circle cx="328" cy="87" r="1.7"/><circle cx="328" cy="98" r="1.7"/><circle cx="328" cy="109" r="1.7"/><circle cx="328" cy="120" r="1.7"/><circle cx="328" cy="131" r="1.7"/><circle cx="328" cy="142" r="1.7"/><circle cx="328" cy="153" r="1.7"/><circle cx="328" cy="164" r="1.7"/><circle cx="328" cy="175" r="1.7"/><circle cx="328" cy="186" r="1.7"/><circle cx="328" cy="197" r="1.7"/><circle cx="328" cy="208" r="1.7"/><circle cx="328" cy="219" r="1.7"/><circle cx="328" cy="230" r="1.7"/><circle cx="328" cy="241" r="1.7"/><circle cx="328" cy="252" r="1.7"/><circle cx="339" cy="32" r="1.7"/><circle cx="339" cy="43" r="1.7"/><circle cx="339" cy="54" r="1.7"/><circle cx="339" cy="65" r="1.7"/><circle cx="339" cy="76" r="1.7"/><circle cx="339" cy="87" r="1.7"/><circle cx="339" cy="98" r="1.7"/><circle cx="339" cy="109" r="1.7"/><circle cx="339" cy="120" r="1.7"/><circle cx="339" cy="131" r="1.7"/><circle cx="339" cy="142" r="1.7"/><circle cx="339" cy="153" r="1.7"/><circle cx="339" cy="164" r="1.7"/><circle cx="339" cy="175" r="1.7"/><circle cx="339" cy="186" r="1.7"/><circle cx="339" cy="197" r="1.7"/><circle cx="339" cy="208" r="1.7"/><circle cx="339" cy="219" r="1.7"/><circle cx="350" cy="32" r="1.7"/><circle cx="350" cy="43" r="1.7"/><circle cx="350" cy="54" r="1.7"/><circle cx="350" cy="65" r="1.7"/><circle cx="350" cy="76" r="1.7"/><circle cx="350" cy="87" r="1.7"/><circle cx="350" cy="98" r="1.7"/><circle cx="350" cy="109" r="1.7"/><circle cx="350" cy="120" r="1.7"/><circle cx="350" cy="131" r="1.7"/><circle cx="350" cy="142" r="1.7"/><circle cx="350" cy="153" r="1.7"/><circle cx="350" cy="164" r="1.7"/><circle cx="350" cy="175" r="1.7"/><circle cx="350" cy="186" r="1.7"/><circle cx="350" cy="197" r="1.7"/><circle cx="361" cy="43" r="1.7"/><circle cx="361" cy="54" r="1.7"/><circle cx="361" cy="65" r="1.7"/><circle cx="361" cy="76" r="1.7"/><circle cx="361" cy="87" r="1.7"/><circle cx="361" cy="98" r="1.7"/><circle cx="361" cy="109" r="1.7"/><circle cx="361" cy="120" r="1.7"/><circle cx="361" cy="131" r="1.7"/><circle cx="361" cy="142" r="1.7"/><circle cx="361" cy="153" r="1.7"/><circle cx="361" cy="164" r="1.7"/><circle cx="361" cy="175" r="1.7"/><circle cx="372" cy="43" r="1.7"/><circle cx="372" cy="54" r="1.7"/><circle cx="372" cy="65" r="1.7"/><circle cx="372" cy="76" r="1.7"/><circle cx="372" cy="87" r="1.7"/><circle cx="372" cy="98" r="1.7"/><circle cx="372" cy="109" r="1.7"/><circle cx="372" cy="120" r="1.7"/><circle cx="372" cy="131" r="1.7"/><circle cx="372" cy="142" r="1.7"/><circle cx="372" cy="153" r="1.7"/><circle cx="372" cy="164" r="1.7"/><circle cx="383" cy="54" r="1.7"/><circle cx="383" cy="65" r="1.7"/><circle cx="383" cy="76" r="1.7"/><circle cx="383" cy="87" r="1.7"/><circle cx="383" cy="98" r="1.7"/><circle cx="383" cy="109" r="1.7"/><circle cx="383" cy="120" r="1.7"/><circle cx="383" cy="131" r="1.7"/><circle cx="383" cy="142" r="1.7"/><circle cx="383" cy="153" r="1.7"/><circle cx="394" cy="65" r="1.7"/><circle cx="394" cy="76" r="1.7"/><circle cx="394" cy="87" r="1.7"/><circle cx="394" cy="98" r="1.7"/><circle cx="394" cy="109" r="1.7"/><circle cx="394" cy="120" r="1.7"/><circle cx="394" cy="131" r="1.7"/><circle cx="394" cy="142" r="1.7"/><circle cx="405" cy="65" r="1.7"/><circle cx="405" cy="76" r="1.7"/><circle cx="405" cy="87" r="1.7"/><circle cx="405" cy="98" r="1.7"/><circle cx="405" cy="109" r="1.7"/><circle cx="405" cy="120" r="1.7"/><circle cx="405" cy="131" r="1.7"/></g><path d="M98 288 Q81 178 64 218" fill="none" stroke="#8EA2DA" stroke-width="1.4" stroke-dasharray="2 4" stroke-linecap="round"/><path d="M98 288 Q143 162 188 205" fill="none" stroke="#8EA2DA" stroke-width="1.4" stroke-dasharray="2 4" stroke-linecap="round"/><path d="M98 288 Q154 100 210 145" fill="none" stroke="#8EA2DA" stroke-width="1.4" stroke-dasharray="2 4" stroke-linecap="round"/><path d="M98 288 Q196 74 294 124" fill="none" stroke="#8EA2DA" stroke-width="1.4" stroke-dasharray="2 4" stroke-linecap="round"/><path d="M98 288 Q221 25 344 78" fill="none" stroke="#8EA2DA" stroke-width="1.4" stroke-dasharray="2 4" stroke-linecap="round"/><path d="M98 288 Q174 -26 249 21" fill="none" stroke="#8EA2DA" stroke-width="1.4" stroke-dasharray="2 4" stroke-linecap="round"/><path d="M98 288 Q174 -7 249 40" fill="none" stroke="#8EA2DA" stroke-width="1.4" stroke-dasharray="2 4" stroke-linecap="round"/><circle cx="64" cy="218" r="5" fill="#E8EEFF"/><circle cx="64" cy="218" r="2" fill="#254BCF"/><text x="55" y="221" text-anchor="end" font-family="Instrument Sans, Segoe UI, Arial, sans-serif" font-size="9.5" fill="#C3CDEB">Lisbonne</text><circle cx="188" cy="205" r="5" fill="#E8EEFF"/><circle cx="188" cy="205" r="2" fill="#254BCF"/><text x="197" y="208" text-anchor="start" font-family="Instrument Sans, Segoe UI, Arial, sans-serif" font-size="9.5" fill="#C3CDEB">Valence</text><circle cx="210" cy="145" r="5" fill="#E8EEFF"/><circle cx="210" cy="145" r="2" fill="#254BCF"/><text x="219" y="148" text-anchor="start" font-family="Instrument Sans, Segoe UI, Arial, sans-serif" font-size="9.5" fill="#C3CDEB">Toulouse</text><circle cx="294" cy="124" r="5" fill="#E8EEFF"/><circle cx="294" cy="124" r="2" fill="#254BCF"/><text x="303" y="127" text-anchor="start" font-family="Instrument Sans, Segoe UI, Arial, sans-serif" font-size="9.5" fill="#C3CDEB">Turin</text><circle cx="344" cy="78" r="5" fill="#E8EEFF"/><circle cx="344" cy="78" r="2" fill="#254BCF"/><text x="353" y="81" text-anchor="start" font-family="Instrument Sans, Segoe UI, Arial, sans-serif" font-size="9.5" fill="#C3CDEB">Munich</text><circle cx="249" cy="21" r="5" fill="#E8EEFF"/><circle cx="249" cy="21" r="2" fill="#254BCF"/><text x="258" y="24" text-anchor="start" font-family="Instrument Sans, Segoe UI, Arial, sans-serif" font-size="9.5" fill="#C3CDEB">Delft</text><circle cx="249" cy="40" r="5" fill="#E8EEFF"/><circle cx="249" cy="40" r="2" fill="#254BCF"/><text x="258" y="43" text-anchor="start" font-family="Instrument Sans, Segoe UI, Arial, sans-serif" font-size="9.5" fill="#C3CDEB">Gand</text><circle cx="98" cy="288" r="13" fill="#254BCF" stroke="#E8EEFF" stroke-width="2.5"/><circle cx="98" cy="288" r="4" fill="#FFFFFF"/><text x="118" y="292" font-family="Instrument Sans, Segoe UI, Arial, sans-serif" font-size="11" font-weight="700" fill="#FFFFFF">Kénitra</text></svg>"""


def data_uri(svg: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


# Une seule fois par exécution, avant st.navigation et pg.run()
st.html("<style>" + CSS_COMMUN + "</style>")

# ============================================================================
# 2. MENUS PAR PROFIL (RG18 : seules les pages du profil sont enregistrées)
# ============================================================================
LIBELLES = {
    "ETUDIANT": "Étudiant",
    "RESPONSABLE": "Responsable de mobilité",
    "ADMINISTRATEUR": "Administrateur",
}


def pages_du_profil(role: str):
    if role == "ETUDIANT":
        return [
            st.Page("pages/etudiant/offres.py", title="Offres et candidature",
                    icon=":material/flight_takeoff:", url_path="offres", default=True),
            st.Page("pages/etudiant/dossiers.py", title="Mes dossiers",
                    icon=":material/folder_open:", url_path="dossiers"),
        ]
    if role == "RESPONSABLE":
        return [
            st.Page("pages/responsable/candidatures.py", title="Candidatures",
                    icon=":material/fact_check:", url_path="candidatures", default=True),
            st.Page("pages/responsable/mobilites.py", title="Mobilités",
                    icon=":material/flight:", url_path="mobilites"),
        ]
    return [
        st.Page("pages/admin/dashboard.py", title="Tableau de bord",
                icon=":material/insights:", url_path="tableau-de-bord", default=True),
        st.Page("pages/admin/etablissements.py", title="Établissements et offres",
                icon=":material/account_balance:", url_path="etablissements"),
        st.Page("pages/admin/utilisateurs.py", title="Utilisateurs et affectations",
                icon=":material/manage_accounts:", url_path="utilisateurs"),
    ]


# ============================================================================
# 3. CONNEXION
# ============================================================================
def page_connexion():
    gauche, droite = st.columns([1.1, 1], gap="large")
    with gauche:
        st.html(
            '<section class="ge-connexion-visuel">'
            f'<div><img src="{data_uri(LOGO_CLAIR)}" alt="GEN Erasmus" height="40"></div>'
            f'<div class="ge-connexion-visuel__carte"><img src="{data_uri(ILLUSTRATION)}" alt=""></div>'
            '<div><p class="ge-connexion-visuel__accroche">De Kénitra aux universités '
            'partenaires, chaque mobilité suivie pas à pas.</p>'
            '<p class="ge-connexion-visuel__texte">Offres, candidatures, pièces justificatives, décisions et séjours '
            'réunis sur une seule plateforme pour les étudiants, les responsables et l\'administration.</p></div></section>'
        )
    with droite, st.container(key="ge_connexion"):
        st.html(
            f'<div class="ge-connexion-formulaire"><img src="{data_uri(LOGO_SAPHIR)}" height="38">'
            '<h1 class="ge-connexion-formulaire__titre">Connexion</h1>'
            '<p class="ge-connexion-formulaire__texte">Entrez l\'adresse e-mail et le mot de passe de votre compte. '
            'Le menu s\'adapte ensuite à votre profil : étudiant, responsable ou administrateur.</p></div>'
        )
        with st.form("connexion", border=False):
            email = st.text_input("Email", icon=":material/mail:", placeholder="prenom.nom@gen-erasmus.ma")
            mdp = st.text_input("Mot de passe", type="password", icon=":material/lock:")
            envoye = st.form_submit_button("Se connecter", type="primary",
                                           icon=":material/login:", width="stretch")
        st.html('<div class="ge-connexion-aide"><span class="ge-icone">key</span>'
                'Comptes de démonstration et mot de passe commun : voir README.md.</div>')
        if envoye:
            try:
                user, erreur = authenticate(email, mdp)
            except Exception as exc:  # base injoignable, etc.
                st.error(f"Connexion à la base impossible : {exc}")
                return
            if erreur:
                st.error(erreur)
            else:
                st.session_state["user"] = user
                st.rerun()


# ============================================================================
# 4. BARRE LATÉRALE COMMUNE
# ============================================================================
def barre_laterale(user):
    e = html.escape
    init = (user["prenom"][:1] + user["nom"][:1]).upper()
    if user["role"] == "ETUDIANT":
        libelle, ratt = "Établissement d'origine", user.get("etablissement_nom") or "Non renseigné"
    elif user["role"] == "RESPONSABLE":
        libelle, ratt = "Partenaire géré", user.get("etablissement_nom") or "Aucun partenaire affecté"
    else:
        libelle, ratt = "Périmètre", "Programme GEN Erasmus"

    st.logo(LOGO_CLAIR, size="large")
    with st.sidebar:
        st.html(
            f'<div class="ge-profil"><span class="ge-avatar">{e(init)}</span>'
            f'<div style="min-width:0"><div class="ge-profil__nom">{e(user["prenom"])} {e(user["nom"])}</div>'
            f'<div class="ge-profil__email">{e(user["email"])}</div>'
            f'<span class="ge-badge ge-badge--sombre">{LIBELLES[user["role"]]}</span></div></div>'
            f'<div class="ge-profil__ratt">{e(libelle)}<b>{e(ratt)}</b></div>'
        )
        if st.button("Se déconnecter", icon=":material/logout:", width="stretch"):
            st.session_state.clear()
            st.rerun()


def relire_affectation(user):
    """Un responsable réaffecté pendant sa session doit voir son nouveau partenaire (RG11)."""
    if user["role"] != "RESPONSABLE":
        return
    p = fetch_one(
        "SELECT p.id_etablissement, et.nom_etablissement "
        "FROM ETABLISSEMENT_PARTENAIRE p JOIN ETABLISSEMENT et ON et.id_etablissement = p.id_etablissement "
        "WHERE p.id_responsable = %s",
        (user["id_utilisateur"],),
    )
    user["id_etablissement"] = p["id_etablissement"] if p else None
    user["etablissement_nom"] = p["nom_etablissement"] if p else None


# ============================================================================
# 5. POINT D'ENTRÉE
# ============================================================================
user = st.session_state.get("user")

if user is None:
    st.navigation([st.Page(page_connexion, title="Connexion", icon=":material/login:")],
                  position="hidden").run()
else:
    try:
        relire_affectation(user)
    except Exception as exc:
        st.error(f"Lecture de l'affectation impossible : {exc}")
    barre_laterale(user)
    st.navigation(pages_du_profil(user["role"])).run()
