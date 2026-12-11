
import streamlit as st
from pathlib import Path

from auth import require_role
from db import fetch_all, fetch_one, execute_query, call_procedure


# ============================================================
# 1. AUTHENTIFICATION ET SECURITE
# ============================================================

user = require_role("RESPONSABLE")

if user.get("id_etablissement") is None:
    st.error("Aucun établissement partenaire ne vous est attribué.")
    st.stop()

id_etablissement = user["id_etablissement"]
id_responsable = user["id_utilisateur"]


# ============================================================
# 2. TITRE DE LA PAGE
# ============================================================

st.title("Gestion des candidatures")

st.write(
    f"Établissement : {user.get('etablissement_nom', 'Non renseigné')}"
)

st.divider()


# ============================================================
# 3. RECUPERATION DES CANDIDATURES
# ============================================================

candidatures = fetch_all(
    """
    SELECT
        c.id_candidature,
        c.date_depot,
        c.statut_candidature,
        c.id_etudiant,
        o.titre,
        o.date_debut,
        o.date_fin
    FROM CANDIDATURE c
    JOIN OFFRE_MOBILITE o
        ON c.id_offre = o.id_offre
    WHERE o.id_etablissement_accueil = %s
    ORDER BY c.date_depot DESC
    """,
    (id_etablissement,)
)


# ============================================================
# 4. FILTRAGE PAR STATUT
# ============================================================

st.subheader("Liste des candidatures")

statuts = [
    "Tous",
    "EN_ATTENTE",
    "EN_COURS",
    "ACCEPTEE",
    "REFUSEE"
]

statut_selectionne = st.selectbox(
    "Filtrer les candidatures",
    statuts
)

if statut_selectionne == "Tous":
    candidatures_filtrees = candidatures
else:
    candidatures_filtrees = [
        c for c in candidatures
        if c["statut_candidature"] == statut_selectionne
    ]

st.write(f"Nombre de candidatures : {len(candidatures_filtrees)}")


# ============================================================
# 5. DOSSIER SECURISE DES DOCUMENTS
# ============================================================

racine_projet = Path(__file__).resolve().parents[3]
dossier_securise = (racine_projet / "secure_uploads").resolve()


# ============================================================
# 6. AFFICHAGE ET GESTION DES CANDIDATURES
# ============================================================

if not candidatures_filtrees:

    st.info("Aucune candidature correspondant à ce filtre.")

else:

    for candidature in candidatures_filtrees:

        id_candidature = candidature["id_candidature"]
        statut = candidature["statut_candidature"]

        with st.expander(
            f"Candidature #{id_candidature} — {statut}"
        ):

            st.write("**Étudiant :**", candidature["id_etudiant"])
            st.write("**Date de dépôt :**", candidature["date_depot"])
            st.write("**Offre :**", candidature["titre"])
            st.write("**Début :**", candidature["date_debut"])
            st.write("**Fin :**", candidature["date_fin"])

            st.divider()

            # ------------------------------------------------
            # 6.1 PRISE EN CHARGE
            # ------------------------------------------------

            if statut == "EN_ATTENTE":

                if st.button(
                    "Prendre en charge",
                    key=f"prise_{id_candidature}"
                ):

                    succes, resultat = call_procedure(
                        "sp_prendre_en_charge_candidature",
                        (id_candidature, id_responsable)
                    )

                    if succes:
                        st.success("Candidature prise en charge.")
                        st.rerun()
                    else:
                        st.error(f"Erreur : {resultat}")

            # ------------------------------------------------
            # 6.2 RECUPERATION DES DOCUMENTS
            # ------------------------------------------------

            documents = fetch_all(
                """
                SELECT
                    id_document,
                    type_document,
                    chemin,
                    date_depot_document,
                    statut_verification
                FROM DOCUMENT
                WHERE id_candidature = %s
                ORDER BY id_document
                """,
                (id_candidature,)
            )

            st.subheader("Documents du candidat")

            if not documents:

                st.warning("Aucun document fourni.")

            for document in documents:

                id_document = document["id_document"]

                st.write(
                    f"**{document['type_document']}**"
                )

                st.write(
                    "Statut :",
                    document["statut_verification"]
                )

                st.write(
                    "Date de dépôt :",
                    document["date_depot_document"]
                )

                # --------------------------------------------
                # TELECHARGEMENT SECURISE
                # --------------------------------------------

                try:

                    chemin = Path(document["chemin"])

                    if chemin.is_absolute():
                        raise ValueError("Chemin absolu interdit.")

                    chemin_complet = (
                        racine_projet / chemin
                    ).resolve()

                    chemin_complet.relative_to(dossier_securise)

                    if not chemin_complet.is_file():
                        raise FileNotFoundError()

                    with open(chemin_complet, "rb") as fichier:
                        contenu = fichier.read()

                    st.download_button(
                        label="Télécharger le document",
                        data=contenu,
                        file_name=chemin_complet.name,
                        mime="application/octet-stream",
                        key=f"download_{id_document}"
                    )

                except (ValueError, FileNotFoundError, OSError):
                    st.error("Document indisponible ou chemin non autorisé.")

                # --------------------------------------------
                # VALIDATION OU REFUS DU DOCUMENT
                # --------------------------------------------

                if (
                    document["statut_verification"] == "EN_ATTENTE"
                    and statut == "EN_COURS"
                ):

                    col1, col2 = st.columns(2)

                    with col1:

                        if st.button(
                            "Valider",
                            key=f"valider_{id_document}"
                        ):

                            succes, resultat = execute_query(
                                """
                                UPDATE DOCUMENT
                                SET statut_verification = 'VALIDE'
                                WHERE id_document = %s
                                AND id_candidature = %s
                                AND statut_verification = 'EN_ATTENTE'
                                """,
                                (id_document, id_candidature)
                            )

                            if succes:
                                st.success("Document validé.")
                                st.rerun()
                            else:
                                st.error(f"Erreur : {resultat}")

                    with col2:

                        if st.button(
                            "Refuser",
                            key=f"refuser_{id_document}"
                        ):

                            succes, resultat = execute_query(
                                """
                                UPDATE DOCUMENT
                                SET statut_verification = 'REFUSE'
                                WHERE id_document = %s
                                AND id_candidature = %s
                                AND statut_verification = 'EN_ATTENTE'
                                """,
                                (id_document, id_candidature)
                            )

                            if succes:
                                st.warning("Document refusé.")
                                st.rerun()
                            else:
                                st.error(f"Erreur : {resultat}")

            # ------------------------------------------------
            # 6.3 DECISION FINALE
            # ------------------------------------------------

            if statut == "EN_COURS":

                st.divider()
                st.subheader("Décision finale")

                nombre_valides = sum(
                    1 for d in documents
                    if d["statut_verification"] == "VALIDE"
                )

                nombre_en_attente = sum(
                    1 for d in documents
                    if d["statut_verification"] == "EN_ATTENTE"
                )

                nombre_refuses = sum(
                    1 for d in documents
                    if d["statut_verification"] == "REFUSE"
                )

                st.write(
                    f"Documents validés : {nombre_valides}"
                )

                st.write(
                    f"Documents en attente : {nombre_en_attente}"
                )

                st.write(
                    f"Documents refusés : {nombre_refuses}"
                )

                commentaire = st.text_area(
                    "Commentaire de la décision",
                    key=f"commentaire_{id_candidature}"
                )

                col1, col2 = st.columns(2)

                with col1:

                    if st.button(
                        "Accepter la candidature",
                        key=f"accepter_{id_candidature}"
                    ):

                        if nombre_valides < 1:
                            st.error(
                                "Il faut au moins un document validé."
                            )

                        elif nombre_en_attente > 0 or nombre_refuses > 0:
                            st.error(
                                "Tous les documents doivent être validés "
                                "avant l'acceptation."
                            )

                        else:

                            succes, resultat = call_procedure(
                                "sp_statuer_candidature",
                                (
                                    id_candidature,
                                    id_responsable,
                                    "ACCEPTEE",
                                    commentaire
                                )
                            )

                            if succes:
                                st.success("Candidature acceptée.")
                                st.rerun()
                            else:
                                st.error(f"Erreur : {resultat}")

                with col2:

                    if st.button(
                        "Refuser la candidature",
                        key=f"decision_refus_{id_candidature}"
                    ):

                        succes, resultat = call_procedure(
                            "sp_statuer_candidature",
                            (
                                id_candidature,
                                id_responsable,
                                "REFUSEE",
                                commentaire
                            )
                        )

                        if succes:
                            st.warning("Candidature refusée.")
                            st.rerun()
                        else:
                            st.error(f"Erreur : {resultat}")
