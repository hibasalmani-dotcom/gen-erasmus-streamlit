"""Page 5 : Mobilités (Membre 4), alignée sur la maquette (blueprint p. 44-46).

Onglets : À planifier et Suivi des mobilités. Périmètre : id_etablissement_accueil = %s (RG11).
"""
import html

import streamlit as st

from auth import require_role
from db import fetch_all, fetch_one, execute_query

user = require_role("RESPONSABLE")  # RG18, en première ligne
e = html.escape

if user.get("id_etablissement") is None:
    st.error("Aucun établissement partenaire ne vous est attribué (RG11). Contactez l'administrateur.",
             icon=":material/block:")
    st.stop()

id_etablissement = user["id_etablissement"]


# ---------------------------------------------------------------- affichage (charte du blueprint)
def icone(nom):
    return f'<span class="ge-icone">{nom}</span>'


def entete(titre, chapeau, contexte=None):
    ctx = f'<div class="ge-entete__contexte">{icone("account_balance")}{e(contexte)}</div>' if contexte else ""
    st.html(f'<header class="ge-entete"><div><h1 class="ge-entete__titre">{e(titre)}'
            f'</h1><p class="ge-entete__chapeau">{e(chapeau)}</p></div>{ctx}</header>')


def section(titre, sous_titre="", nom_icone="description"):
    st.html(f'<div class="ge-section">{icone(nom_icone)}<div><h3 class="ge-section__titre">'
            f'{e(titre)}</h3><p class="ge-section__sous-titre">{e(sous_titre)}</p></div></div>')


def badge(texte, ton="neutre"):
    return f'<span class="ge-badge ge-badge--{ton}"><span class="ge-badge__point"></span>{e(texte)}</span>'


def tableau(colonnes, lignes, pied=""):
    tete = "".join(f"<th>{e(c)}</th>" for c in colonnes)
    corps = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in ligne) + "</tr>" for ligne in lignes)
    st.html(f'<div class="ge-table-cadre"><table class="ge-table"><thead><tr>{tete}</tr></thead>'
            f"<tbody>{corps}</tbody></table></div>" + (f'<div class="ge-table-pied">{e(pied)}</div>' if pied else ""))


def etudiant(nom, detail):
    ini = "".join(p[:1] for p in nom.split()[:2]).upper()
    return (f'<span class="ge-avatar">{e(ini)}</span><div class="ge-cellule__principal">{e(nom)}</div>'
            f'<div class="ge-cellule__secondaire">{e(detail)}</div>')


def vide(titre, texte, nom_icone="inbox"):
    st.html(f'<div class="ge-vide">{icone(nom_icone)}<div><strong>{e(titre)}</strong><span>{e(texte)}</span></div></div>')


def controle(ok, texte):
    return (f'<div class="ge-controle ge-controle--{"ok" if ok else "ko"}">'
            f'{icone("check_circle" if ok else "block")}<span>{e(texte)}</span></div>')


MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
ETAT = {"PLANIFIEE": ("Planifiée", "info"), "EN_COURS": ("En cours", "attention"),
        "TERMINEE": ("Terminée", "succes"), "ANNULEE": ("Annulée", "fermee")}


def fr(d):
    return f"{d.day} {MOIS[d.month - 1]} {d.year}" if d else "—"


def periode(d1, d2):
    return f"{fr(d1)} – {fr(d2)}"


def message_apres_rerun(onglet, type_msg, texte):
    st.session_state["msg_mob"] = (onglet, type_msg, texte)
    st.rerun()


def afficher_message(onglet):
    if st.session_state.get("msg_mob", (None,))[0] == onglet:
        _, type_msg, texte = st.session_state.pop("msg_mob")
        (st.success if type_msg == "succes" else st.warning)(texte, icon=":material/check_circle:")


def transition(id_mobilite, depuis, vers, texte_ok, type_msg):
    """UPDATE limité au partenaire ; les transitions interdites sont refusées par la base (RG12, RG15)."""
    ok, res = execute_query(
        """
        UPDATE MOBILITE SET statut_mobilite = %s
        WHERE id_mobilite = %s AND statut_mobilite = %s
          AND id_candidature IN (
              SELECT c.id_candidature FROM CANDIDATURE c
              JOIN OFFRE_MOBILITE o ON o.id_offre = c.id_offre
              WHERE o.id_etablissement_accueil = %s)
        """,
        (vers, id_mobilite, depuis, id_etablissement),
    )
    if ok:
        message_apres_rerun("suivi", type_msg, texte_ok)
    else:
        st.error(res)


# ---------------------------------------------------------------- données
part = fetch_one("SELECT nom_etablissement, ville FROM ETABLISSEMENT WHERE id_etablissement = %s", (id_etablissement,))
contexte = f'{part["nom_etablissement"]}, {part["ville"]}' if part else user.get("etablissement_nom")

a_planifier = fetch_all(
    """
    SELECT c.id_candidature, CONCAT(u.prenom, ' ', u.nom) AS nom_etudiant, et.filiere, o.titre,
           o.date_debut, o.date_fin, d.date_decision
    FROM CANDIDATURE c
    JOIN OFFRE_MOBILITE o ON o.id_offre = c.id_offre
    JOIN DECISION d ON d.id_candidature = c.id_candidature
    JOIN UTILISATEUR u ON u.id_utilisateur = c.id_etudiant
    JOIN ETUDIANT et ON et.id_utilisateur = c.id_etudiant
    LEFT JOIN MOBILITE m ON m.id_candidature = c.id_candidature
    WHERE c.statut_candidature = 'ACCEPTEE' AND o.id_etablissement_accueil = %s AND m.id_mobilite IS NULL
    ORDER BY d.date_decision DESC
    """,
    (id_etablissement,),
)
mobilites = fetch_all(
    """
    SELECT m.id_mobilite, m.date_depart, m.date_retour, m.statut_mobilite,
           CONCAT(u.prenom, ' ', u.nom) AS nom_etudiant, et.filiere, o.titre,
           ea.ville, ea.pays
    FROM MOBILITE m
    JOIN CANDIDATURE c ON c.id_candidature = m.id_candidature
    JOIN OFFRE_MOBILITE o ON o.id_offre = c.id_offre
    JOIN ETABLISSEMENT ea ON ea.id_etablissement = o.id_etablissement_accueil
    JOIN UTILISATEUR u ON u.id_utilisateur = c.id_etudiant
    JOIN ETUDIANT et ON et.id_utilisateur = c.id_etudiant
    WHERE o.id_etablissement_accueil = %s
    ORDER BY m.date_depart DESC, m.id_mobilite DESC
    """,
    (id_etablissement,),
)

# ---------------------------------------------------------------- page
entete("Mobilités", "Planifiez la mobilité de chaque candidature acceptée, puis faites-la avancer jusqu'au retour.",
       contexte=contexte)
onglet_plan, onglet_suivi = st.tabs(["À planifier", "Suivi des mobilités"])

# ======================================================== 1. À planifier
with onglet_plan:
    afficher_message("plan")
    if not a_planifier:
        vide("Aucun dossier à planifier", "Les candidatures acceptées apparaîtront ici.", "inbox")
    else:
        tableau(
            ["Étudiant", "Offre et période", "Décision du", "Candidature"],
            [[etudiant(x["nom_etudiant"], x["filiere"]),
              f'<div class="ge-cellule__principal">{e(x["titre"])}</div>'
              f'<div class="ge-cellule__secondaire">{e(periode(x["date_debut"], x["date_fin"]))}</div>',
              e(fr(x["date_decision"])), badge("Acceptée", "succes")] for x in a_planifier],
            pied="Candidatures ACCEPTEE sans ligne dans MOBILITE.",
        )
        st.space("medium")
        noms = {x["id_candidature"]: f'{x["nom_etudiant"]} : {x["titre"]}' for x in a_planifier}
        id_cand = st.selectbox("Dossier à planifier", list(noms), format_func=noms.get, key="dossier_a_planifier")
        x = next(v for v in a_planifier if v["id_candidature"] == id_cand)
        depart_min = max(x["date_decision"], x["date_debut"])
        gauche, droite = st.columns([1.15, 1], gap="large")
        with gauche, st.container(key="ge_carte_creer_mobilite"):
            section(f'Planifier la mobilité de {x["nom_etudiant"]}', x["titre"], "flight_takeoff")
            if depart_min >= x["date_fin"]:
                st.error("Impossible de créer une mobilité : les dates de l'offre ne sont pas compatibles.")
            else:
                with st.form(f"form_mobilite_{id_cand}", border=False):
                    c1, c2 = st.columns(2)
                    depart = c1.date_input("Date de départ", value=depart_min, min_value=depart_min,
                                           max_value=x["date_fin"], key=f"depart_{id_cand}")
                    retour = c2.date_input("Date de retour", value=x["date_fin"], min_value=depart_min,
                                           max_value=x["date_fin"], key=f"retour_{id_cand}")
                    envoye = st.form_submit_button("Créer la mobilité", type="primary", icon=":material/add:")
                if envoye:
                    if retour <= depart:
                        st.error("RG8 : la date de retour doit être postérieure à la date de départ.")
                    else:
                        ok, res = execute_query(
                            """
                            INSERT INTO MOBILITE (date_depart, date_retour, statut_mobilite, id_candidature)
                            SELECT %s, %s, 'PLANIFIEE', c.id_candidature
                            FROM CANDIDATURE c
                            JOIN OFFRE_MOBILITE o ON o.id_offre = c.id_offre
                            JOIN DECISION d ON d.id_candidature = c.id_candidature
                            LEFT JOIN MOBILITE m ON m.id_candidature = c.id_candidature
                            WHERE c.id_candidature = %s AND c.statut_candidature = 'ACCEPTEE'
                              AND o.id_etablissement_accueil = %s AND m.id_mobilite IS NULL
                            """,
                            (depart, retour, id_cand, id_etablissement),
                        )
                        if not ok:
                            st.error(res)  # RG7, RG14 : message de la base, tel quel
                        elif isinstance(res, int):  # identifiant généré : la ligne a bien été insérée
                            message_apres_rerun("suivi", "succes", f'Mobilité de {x["nom_etudiant"]} créée : état « planifiée ».')
                        else:
                            st.error("La mobilité n'a pas été créée : vérifiez que le dossier est encore à planifier.")
        with droite, st.container(key="ge_carte_controles_mobilite"):
            section("Contrôles de la base", "trg_mobilite_bi", "rule")
            st.html(
                controle(True, f"Départ au plus tôt le {fr(x['date_debut'])} (début de l'offre)")
                + controle(True, f"Départ après la décision du {fr(x['date_decision'])}")
                + controle(True, f"Retour au plus tard le {fr(x['date_fin'])} (fin de l'offre)")
                + controle(True, "Retour après le départ (RG8) ; une seule mobilité par candidature (RG7)")
            )

# ======================================================== 2. Suivi des mobilités
with onglet_suivi:
    afficher_message("suivi")
    if not mobilites:
        vide("Aucune mobilité", "Créez-en une depuis l'onglet À planifier.", "flight")
    else:
        tableau(
            ["Étudiant", "Offre", "Départ et retour", "État"],
            [[etudiant(m["nom_etudiant"], m["filiere"]),
              f'<div class="ge-cellule__principal">{e(m["titre"])}</div>'
              f'<div class="ge-cellule__secondaire">{e(m["ville"])}, {e(m["pays"])}</div>',
              e(periode(m["date_depart"], m["date_retour"])), badge(*ETAT[m["statut_mobilite"]])]
             for m in mobilites],
        )
        st.space("medium")
        noms = {m["id_mobilite"]: f'{m["nom_etudiant"]} ({ETAT[m["statut_mobilite"]][0]})' for m in mobilites}
        id_mob = st.selectbox("Mobilité à suivre", list(noms), format_func=noms.get, key="mobilite_choisie")
        m = next(v for v in mobilites if v["id_mobilite"] == id_mob)
        s = m["statut_mobilite"]
        gauche, droite = st.columns([1.15, 1], gap="large")
        with gauche, st.container(key="ge_carte_avancer_mobilite"):
            section(f'Mobilité de {m["nom_etudiant"]}', f'Départ le {fr(m["date_depart"])}', "sync_alt")
            rang = {"PLANIFIEE": 0, "EN_COURS": 1, "TERMINEE": 2}.get(s)
            if rang is None:  # ANNULEE : hors du cycle normal
                st.html(f'<div class="ge-note">{icone("block")}<span>Mobilité annulée : la place a été libérée.</span></div>')
            else:
                dates = ["aujourd'hui" if rang == 0 else "", fr(m["date_depart"]), fr(m["date_retour"])]
                pas = []
                for i, nom in enumerate(["Planifiée", "En cours", "Terminée"]):
                    etat = "fait" if (i < rang or rang == 2) else ("actuel" if i == rang else "a-venir")
                    ic = {"fait": "check", "actuel": "radio_button_checked"}.get(etat, "radio_button_unchecked")
                    pas.append(f'<div class="ge-etapes__pas ge-etapes__pas--{etat}"><div class="ge-etapes__rond">{icone(ic)}</div>'
                               f'<div class="ge-etapes__nom">{e(nom)}</div><div class="ge-etapes__date">{e(dates[i])}</div></div>')
                    if i < 2:
                        pas.append(f'<div class="ge-etapes__trait{" ge-etapes__trait--fait" if i < rang else ""}"></div>')
                st.html('<div class="ge-etapes">' + "".join(pas) + "</div>")
                b1, b2, b3 = st.columns(3)
                if b1.button("Démarrer", type="primary", icon=":material/flight_takeoff:", width="stretch",
                             disabled=s != "PLANIFIEE", key=f"demarrer_{id_mob}"):
                    transition(id_mob, "PLANIFIEE", "EN_COURS",
                               f'Mobilité de {m["nom_etudiant"]} démarrée : état « en cours ».', "succes")
                if b2.button("Terminer", icon=":material/flag:", width="stretch",
                             disabled=s != "EN_COURS", key=f"terminer_{id_mob}"):
                    transition(id_mob, "EN_COURS", "TERMINEE",
                               f'Mobilité de {m["nom_etudiant"]} terminée.', "succes")
                if b3.button("Annuler la mobilité", icon=":material/cancel:", width="stretch",
                             disabled=s != "PLANIFIEE", key=f"annuler_{id_mob}"):
                    transition(id_mob, "PLANIFIEE", "ANNULEE",
                               f'Mobilité de {m["nom_etudiant"]} annulée : une place est libérée.', "alerte")
        with droite, st.container(key="ge_carte_transitions_mobilite"):
            section("Transitions autorisées", "trg_mobilite_bu (RG12, RG15)", "swap_horiz")
            st.html(
                controle(True, "Planifiée vers En cours, puis En cours vers Terminée")
                + controle(True, "Planifiée vers Annulée : la place de l'offre est libérée")
                + controle(False, "En cours vers Annulée : refusé par la base (RG15)")
            )
