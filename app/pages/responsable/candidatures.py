"""Page 4 : Candidatures (Membre 4), alignée sur la maquette (blueprint p. 39-43).

Prendre en charge, vérifier les pièces PDF, rendre la décision finale.
Périmètre : OFFRE_MOBILITE.id_etablissement_accueil = user['id_etablissement'] (RG11).
"""
import html
from pathlib import Path

import streamlit as st

from auth import require_role
from db import fetch_all, fetch_one, execute_query, call_procedure

user = require_role("RESPONSABLE")  # RG18, en première ligne
e = html.escape

if user.get("id_etablissement") is None:
    st.error("Aucun établissement partenaire ne vous est attribué (RG11). Contactez l'administrateur.",
             icon=":material/block:")
    st.stop()

id_etablissement = user["id_etablissement"]
id_responsable = user["id_utilisateur"]

# dossier sécurisé des pièces (secure_uploads/ à la racine du projet)
racine_projet = Path(__file__).resolve().parents[3]
dossier_securise = (racine_projet / "secure_uploads").resolve()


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


def stats(cartes):  # [(libellé, valeur, icône, détail, ton)]
    st.html('<div class="ge-stats">' + "".join(
        f'<div class="ge-stat ge-ton-{t}"><div class="ge-stat__haut"><div class="ge-stat__tuile">'
        f'{icone(i)}</div><div class="ge-stat__libelle">{e(l)}</div></div>'
        f'<div class="ge-stat__valeur">{e(v)}</div><div class="ge-stat__detail">{e(d)}</div></div>'
        for l, v, i, d, t in cartes) + "</div>")


def tableau(colonnes, lignes):
    tete = "".join(f"<th>{e(c)}</th>" for c in colonnes)
    corps = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in ligne) + "</tr>" for ligne in lignes)
    st.html(f'<div class="ge-table-cadre"><table class="ge-table"><thead><tr>{tete}</tr></thead>'
            f"<tbody>{corps}</tbody></table></div>")


def etudiant(nom, detail):
    ini = "".join(p[:1] for p in nom.split()[:2]).upper()
    return (f'<span class="ge-avatar">{e(ini)}</span><div class="ge-cellule__principal">{e(nom)}</div>'
            f'<div class="ge-cellule__secondaire">{e(detail)}</div>')


def vide(titre, texte, nom_icone="inbox"):
    st.html(f'<div class="ge-vide">{icone(nom_icone)}<div><strong>{e(titre)}</strong><span>{e(texte)}</span></div></div>')


def controle(ok, texte):
    return (f'<div class="ge-controle ge-controle--{"ok" if ok else "ko"}">'
            f'{icone("check_circle" if ok else "block")}<span>{e(texte)}</span></div>')


def champ(libelle, valeur):
    return (f'<div><div class="ge-cellule__secondaire">{e(libelle)}</div>'
            f'<div class="ge-cellule__principal">{e(str(valeur))}</div></div>')


MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
STATUT = {"EN_ATTENTE": ("En attente", "neutre"), "EN_COURS": ("En cours d'examen", "info"),
          "ACCEPTEE": ("Acceptée", "succes"), "REFUSEE": ("Refusée", "alerte")}
STATUT_PIECE = {"VALIDE": ("Validée", "succes"), "EN_ATTENTE": ("En attente", "neutre"),
                "REFUSE": ("Refusée", "alerte"), "REMPLACE": ("Remplacée", "neutre")}


def fr(d):
    return f"{d.day} {MOIS[d.month - 1]} {d.year}" if d else "—"


def message_apres_rerun(type_msg, texte):
    st.session_state["msg_cand"] = (type_msg, texte)
    st.rerun()


def etapes(c):
    """Cinq étapes de traitement (blueprint p. 40-41)."""
    rang = {"EN_ATTENTE": 1, "EN_COURS": 2, "ACCEPTEE": 4, "REFUSEE": 4}[c["statut_candidature"]]
    decide = c["statut_candidature"] in ("ACCEPTEE", "REFUSEE")
    details = [fr(c["date_depot"]), fr(c["date_prise"]) if c["date_prise"] else "à faire", "RG13",
               fr(c["date_decision"]) if decide and c["date_decision"] else "RG6, RG9", "page Mobilités"]
    pas = []
    for i, nom in enumerate(["Dépôt", "Prise en charge", "Pièces vérifiées", "Décision", "Mobilité"]):
        etat = "fait" if i < rang else ("actuel" if i == rang else "a-venir")
        ic = {"fait": "check", "actuel": "radio_button_checked"}.get(etat, "radio_button_unchecked")
        pas.append(f'<div class="ge-etapes__pas ge-etapes__pas--{etat}"><div class="ge-etapes__rond">{icone(ic)}</div>'
                   f'<div class="ge-etapes__nom">{e(nom)}</div><div class="ge-etapes__date">{e(details[i])}</div></div>')
        if i < 4:
            pas.append(f'<div class="ge-etapes__trait{" ge-etapes__trait--fait" if i < rang else ""}"></div>')
    st.html('<div class="ge-etapes">' + "".join(pas) + "</div>")


# ---------------------------------------------------------------- données
part = fetch_one("SELECT nom_etablissement, ville FROM ETABLISSEMENT WHERE id_etablissement = %s", (id_etablissement,))
contexte = f'{part["nom_etablissement"]}, {part["ville"]}' if part else user.get("etablissement_nom")

candidatures = fetch_all(
    """
    SELECT c.id_candidature, c.date_depot, c.statut_candidature,
           CONCAT(u.prenom, ' ', u.nom) AS nom_etudiant, et.filiere, et.niveau,
           o.id_offre, o.titre, o.places,
           (SELECT COUNT(*) FROM CANDIDATURE c2
              LEFT JOIN MOBILITE m2 ON m2.id_candidature = c2.id_candidature
             WHERE c2.id_offre = o.id_offre AND c2.statut_candidature = 'ACCEPTEE'
               AND (m2.statut_mobilite IS NULL OR m2.statut_mobilite <> 'ANNULEE')) AS occupees,
           (SELECT COUNT(*) FROM DOCUMENT d WHERE d.id_candidature = c.id_candidature
               AND d.statut_verification <> 'REMPLACE') AS nb_pieces,
           (SELECT COUNT(*) FROM DOCUMENT d WHERE d.id_candidature = c.id_candidature
               AND d.statut_verification = 'VALIDE') AS nb_valides,
           (SELECT h.date_changement FROM HISTORIQUE_STATUT h WHERE h.id_candidature = c.id_candidature
               AND h.nouveau_statut = 'EN_COURS') AS date_prise,
           (SELECT dc.date_decision FROM DECISION dc WHERE dc.id_candidature = c.id_candidature) AS date_decision
    FROM CANDIDATURE c
    JOIN OFFRE_MOBILITE o ON o.id_offre = c.id_offre
    JOIN UTILISATEUR u ON u.id_utilisateur = c.id_etudiant
    JOIN ETUDIANT et ON et.id_utilisateur = c.id_etudiant
    WHERE o.id_etablissement_accueil = %s
    ORDER BY c.date_depot DESC, c.id_candidature DESC
    """,
    (id_etablissement,),
)

# ---------------------------------------------------------------- page
entete("Candidatures", "Prenez en charge les dossiers, vérifiez les pièces PDF et rendez la décision finale.",
       contexte=contexte)
if "msg_cand" in st.session_state:
    type_msg, texte = st.session_state.pop("msg_cand")
    (st.success if type_msg == "succes" else st.warning)(texte, icon=":material/check_circle:")

n = {s: sum(1 for c in candidatures if c["statut_candidature"] == s) for s in STATUT}
stats([
    ("En attente", str(n["EN_ATTENTE"]), "hourglass_empty", "à prendre en charge", "ambre"),
    ("En cours d'examen", str(n["EN_COURS"]), "fact_check", "pièces à vérifier, décision à rendre", "saphir"),
    ("Acceptées", str(n["ACCEPTEE"]), "check_circle", "places occupées sur vos offres", "vert"),
    ("Refusées", str(n["REFUSEE"]), "block", "décisions définitives (RG6)", "rouge"),
])

if not candidatures:
    vide("Aucune candidature", "Les dossiers déposés sur vos offres apparaîtront ici.", "inbox")
    st.stop()

# ---- filtres : Offre et Statut
with st.container(key="ge_panneau_filtres"):
    f1, f2 = st.columns([1, 1.6], gap="large", vertical_alignment="bottom")
    offres = {c["id_offre"]: c["titre"] for c in candidatures}
    choix_offre = f1.selectbox("Offre", ["Toutes les offres"] + list(offres.values()), key="filtre_offre_cand")
    choix_statut = f2.segmented_control("Statut", ["Tous", "En attente", "En cours", "Acceptées", "Refusées"],
                                        default="Tous", key="filtre_statut_cand") or "Tous"
code = {"En attente": "EN_ATTENTE", "En cours": "EN_COURS", "Acceptées": "ACCEPTEE", "Refusées": "REFUSEE"}.get(choix_statut)
visibles = [c for c in candidatures
            if (choix_offre == "Toutes les offres" or c["titre"] == choix_offre)
            and (code is None or c["statut_candidature"] == code)]

if not visibles:
    vide("Aucun dossier", "Aucune candidature ne correspond à ces filtres.")
    st.stop()

tableau(
    ["Étudiant", "Offre", "Déposée le", "Pièces", "Statut"],
    [[etudiant(c["nom_etudiant"], f'{c["filiere"]}, {c["niveau"]}'),
      f'<div class="ge-cellule__principal">{e(c["titre"])}</div>'
      f'<div class="ge-cellule__secondaire">{max(c["places"] - c["occupees"], 0)} places restantes sur {c["places"]}</div>',
      e(fr(c["date_depot"])), f'{c["nb_valides"]} / {c["nb_pieces"]} validées', badge(*STATUT[c["statut_candidature"]])]
     for c in visibles],
)
st.space("medium")

# ---- dossier à instruire
noms = {c["id_candidature"]: f'{c["nom_etudiant"]}, {c["titre"]}' for c in visibles}
id_cand = st.selectbox("Dossier à instruire", list(noms), format_func=noms.get, key="dossier_a_instruire")
c = next(v for v in visibles if v["id_candidature"] == id_cand)
statut = c["statut_candidature"]
restantes = max(c["places"] - c["occupees"], 0)
etapes(c)

documents = fetch_all(
    "SELECT id_document, type_document, chemin, date_depot_document, statut_verification "
    "FROM DOCUMENT WHERE id_candidature = %s ORDER BY id_document",
    (id_cand,),
)
n_valide = sum(1 for d in documents if d["statut_verification"] == "VALIDE")
n_attente = sum(1 for d in documents if d["statut_verification"] == "EN_ATTENTE")
n_refuse = sum(1 for d in documents if d["statut_verification"] == "REFUSE")

# ======================================================== A. En attente : prise en charge
if statut == "EN_ATTENTE":
    gauche, droite = st.columns([1.2, 1], gap="large")
    with gauche, st.container(key="ge_carte_alerte_prise_en_charge"):
        section(f'Dossier de {c["nom_etudiant"]}', f'Déposé le {fr(c["date_depot"])}, en attente de prise en charge', "inbox")
        k1, k2, k3 = st.columns(3)
        k1.html(champ("Offre", c["titre"]))
        k2.html(champ("Filière", f'{c["filiere"]}, {c["niveau"]}'))
        k3.html(champ("Pièces déposées", len(documents)))
        if st.button("Prendre en charge", type="primary", icon=":material/assignment_turned_in:",
                     key=f"prise_{id_cand}"):
            ok, res = call_procedure("sp_prendre_en_charge_candidature", (id_cand, id_responsable))
            if ok:
                message_apres_rerun("succes", f'Dossier de {c["nom_etudiant"]} pris en charge : statut « en cours d\'examen ».')
            else:
                st.error(f"Erreur : {res}")
    with droite, st.container(key="ge_carte_aide_prise"):
        section("Ce que fait le bouton", "procédure sp_prendre_en_charge_candidature", "info")
        st.html(controle(True, "Statut EN_ATTENTE vers EN_COURS (RG12)")
                + controle(True, "Ligne ajoutée dans HISTORIQUE_STATUT (RG10)")
                + controle(True, "Votre nom enregistré dans MODIFIE (RG10, RG11)"))

# ======================================================== B. Pièces justificatives (dès la prise en charge)
else:
    with st.container(key="ge_panneau_pieces"):
        section("Pièces justificatives", "Téléchargez chaque PDF, puis validez ou refusez les pièces en attente (RG13)", "folder_open")
        if not documents:
            vide("Aucune pièce", "Aucun document n'a été déposé pour ce dossier.", "description")
        for d in documents:
            id_doc = d["id_document"]
            col_info, col_badge, col_pdf, col_act = st.columns([3.2, 1.3, 1.2, 2.4], vertical_alignment="center")
            col_info.html(f'<div class="ge-fichier"><span class="ge-fichier__tuile">PDF</span><div>'
                          f'<div class="ge-fichier__nom">{e(d["type_document"])}</div>'
                          f'<div class="ge-fichier__meta">déposée le {e(fr(d["date_depot_document"]))}, {e(d["chemin"])}</div></div></div>')
            col_badge.html(badge(*STATUT_PIECE[d["statut_verification"]]))
            try:  # téléchargement sécurisé : le chemin doit rester dans secure_uploads/
                chemin = Path(d["chemin"])
                if chemin.is_absolute():
                    raise ValueError("Chemin absolu interdit.")
                complet = (racine_projet / chemin).resolve()
                complet.relative_to(dossier_securise)
                if not complet.is_file():
                    raise FileNotFoundError()
                col_pdf.download_button("PDF", data=complet.read_bytes(), file_name=complet.name,
                                        mime="application/pdf", icon=":material/download:", width="stretch",
                                        key=f"download_{id_doc}")
            except (ValueError, FileNotFoundError, OSError):
                col_pdf.caption("Document indisponible")
            if d["statut_verification"] == "EN_ATTENTE" and statut == "EN_COURS":
                b1, b2 = col_act.columns(2)
                for bouton, nouveau, cle, msg in ((b1, "VALIDE", "valider", "Pièce validée."),
                                                  (b2, "REFUSE", "refuser", "Pièce refusée.")):
                    if bouton.button("Valider" if nouveau == "VALIDE" else "Refuser", width="stretch",
                                     icon=":material/check:" if nouveau == "VALIDE" else ":material/close:",
                                     key=f"{cle}_{id_doc}"):
                        ok, res = execute_query(
                            "UPDATE DOCUMENT SET statut_verification = %s WHERE id_document = %s "
                            "AND id_candidature = %s AND statut_verification = 'EN_ATTENTE'",
                            (nouveau, id_doc, id_cand),
                        )
                        if ok:
                            message_apres_rerun("succes" if nouveau == "VALIDE" else "alerte", msg)
                        else:
                            st.error(res)
            else:
                col_act.caption({"VALIDE": "pièce vérifiée", "REFUSE": "pièce refusée",
                                 "REMPLACE": "ancienne version, remplacée"}.get(d["statut_verification"], ""))

    # ==================================================== C. Décision finale
    if statut == "EN_COURS":
        with st.container(key="ge_carte_alerte_decision"):
            section("Décision finale", "procédure sp_statuer_candidature : unique et définitive (RG6)", "gavel")
            g, d_ = st.columns(2, gap="large")
            g.html(controle(n_valide >= 1, "Au moins une pièce validée")
                   + controle(n_attente == 0, "Aucune pièce en attente")
                   + controle(n_refuse == 0, "Aucune pièce refusée")
                   + controle(restantes > 0, f'{restantes} places restantes sur {c["places"]} (RG9)'))
            with d_:
                resultat = st.radio("Résultat", ["Accepter", "Refuser"], horizontal=True, key=f"resultat_{id_cand}")
                commentaire = st.text_area("Commentaire", placeholder="Recommandé en cas de refus",
                                           key=f"commentaire_{id_cand}")
                if st.button("Enregistrer la décision", type="primary", icon=":material/gavel:",
                             width="stretch", key=f"decision_{id_cand}"):
                    ok, res = call_procedure(  # la base applique RG6, RG9, RG13 et renvoie son message
                        "sp_statuer_candidature",
                        (id_cand, id_responsable, "ACCEPTEE" if resultat == "Accepter" else "REFUSEE", commentaire),
                    )
                    if ok:
                        message_apres_rerun("succes" if resultat == "Accepter" else "alerte",
                                            f'Décision enregistrée : candidature de {c["nom_etudiant"]} '
                                            f'{"acceptée" if resultat == "Accepter" else "refusée"}.')
                    else:
                        st.error(f"{res} La décision n'a pas été enregistrée.", icon=":material/error:")
    else:
        st.html(f'<div class="ge-note">{icone("lock")}<span>Décision définitive : '
                f'candidature {"acceptée" if statut == "ACCEPTEE" else "refusée"}'
                f'{(" le " + fr(c["date_decision"])) if c["date_decision"] else ""} (RG6).</span></div>')
