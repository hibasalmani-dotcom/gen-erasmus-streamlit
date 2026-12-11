import streamlit as st

from db import fetch_all, execute_query
from auth import require_role


# ============================================================
# 1. AUTHENTIFICATION ET SECURITE
# ============================================================

user = require_role("RESPONSABLE")

if user.get("id_etablissement") is None:
    st.error("Aucun établissement partenaire ne vous est attribué.")
    st.stop()

id_etablissement = user["id_etablissement"]


# ============================================================
# 2. TITRE
# ============================================================

st.title("Gestion des mobilités")

st.write(
    f"Établissement : {user.get('etablissement_nom', 'Non renseigné')}"
)

st.divider()


# ============================================================
# 3. RECUPERATION DES MOBILITES DE L'ETABLISSEMENT
# ============================================================

mobilites = fetch_all(
    """
    SELECT
        m.id_mobilite,
        m.date_depart,
        m.date_retour,
        m.statut_mobilite,
        c.id_candidature,
        c.id_etudiant,
        o.titre
    FROM MOBILITE m
    JOIN CANDIDATURE c
        ON c.id_candidature = m.id_candidature
    JOIN OFFRE_MOBILITE o
        ON o.id_offre = c.id_offre
    WHERE o.id_etablissement_accueil = %s
    ORDER BY m.date_depart DESC
    """,
    (id_etablissement,)
)


# ============================================================
# 4. AFFICHAGE DES MOBILITES
# ============================================================

st.subheader("Mobilités de mon établissement")

if not mobilites:

    st.info("Aucune mobilité enregistrée.")

else:

    st.write(f"Nombre de mobilités : {len(mobilites)}")

    for mobilite in mobilites:

        id_mobilite = mobilite["id_mobilite"]
        statut = mobilite["statut_mobilite"]

        with st.expander(
            f"Mobilité #{id_mobilite} — {statut}"
        ):

            st.write(
                "**Candidature :**",
                mobilite["id_candidature"]
            )

            st.write(
                "**Étudiant :**",
                mobilite["id_etudiant"]
            )

            st.write(
                "**Offre :**",
                mobilite["titre"]
            )

            st.write(
                "**Date de départ :**",
                mobilite["date_depart"]
            )

            st.write(
                "**Date de retour :**",
                mobilite["date_retour"]
            )

            st.write("**Statut :**", statut)

            # --------------------------------------------
            # PLANIFIEE -> EN_COURS
            # --------------------------------------------

            if statut == "PLANIFIEE":

                if st.button(
                    "Démarrer la mobilité",
                    key=f"demarrer_{id_mobilite}"
                ):

                    succes, resultat = execute_query(
                        """
                        UPDATE MOBILITE
                        SET statut_mobilite = 'EN_COURS'
                        WHERE id_mobilite = %s
                        AND statut_mobilite = 'PLANIFIEE'
                        AND id_candidature IN (
                            SELECT c.id_candidature
                            FROM CANDIDATURE c
                            JOIN OFFRE_MOBILITE o
                                ON o.id_offre = c.id_offre
                            WHERE o.id_etablissement_accueil = %s
                        )
                        """,
                        (id_mobilite, id_etablissement)
                    )

                    if succes:
                        st.success("Mobilité démarrée.")
                        st.rerun()
                    else:
                        st.error(f"Erreur : {resultat}")

                # PLANIFIEE -> ANNULEE

                if st.button(
                    "Annuler la mobilité",
                    key=f"annuler_{id_mobilite}"
                ):

                    succes, resultat = execute_query(
                        """
                        UPDATE MOBILITE
                        SET statut_mobilite = 'ANNULEE'
                        WHERE id_mobilite = %s
                        AND statut_mobilite = 'PLANIFIEE'
                        AND id_candidature IN (
                            SELECT c.id_candidature
                            FROM CANDIDATURE c
                            JOIN OFFRE_MOBILITE o
                                ON o.id_offre = c.id_offre
                            WHERE o.id_etablissement_accueil = %s
                        )
                        """,
                        (id_mobilite, id_etablissement)
                    )

                    if succes:
                        st.warning("Mobilité annulée.")
                        st.rerun()
                    else:
                        st.error(f"Erreur : {resultat}")

            # --------------------------------------------
            # EN_COURS -> TERMINEE
            # --------------------------------------------

            elif statut == "EN_COURS":

                if st.button(
                    "Terminer la mobilité",
                    key=f"terminer_{id_mobilite}"
                ):

                    succes, resultat = execute_query(
                        """
                        UPDATE MOBILITE
                        SET statut_mobilite = 'TERMINEE'
                        WHERE id_mobilite = %s
                        AND statut_mobilite = 'EN_COURS'
                        AND id_candidature IN (
                            SELECT c.id_candidature
                            FROM CANDIDATURE c
                            JOIN OFFRE_MOBILITE o
                                ON o.id_offre = c.id_offre
                            WHERE o.id_etablissement_accueil = %s
                        )
                        """,
                        (id_mobilite, id_etablissement)
                    )

                    if succes:
                        st.success("Mobilité terminée.")
                        st.rerun()
                    else:
                        st.error(f"Erreur : {resultat}")

            elif statut == "TERMINEE":

                st.success("Cette mobilité est terminée.")

            elif statut == "ANNULEE":

                st.warning("Cette mobilité a été annulée.")


# ============================================================
# 5. CANDIDATURES ACCEPTEES SANS MOBILITE
# ============================================================

st.divider()

st.subheader("Créer une nouvelle mobilité")

candidatures_acceptees = fetch_all(
    """
    SELECT
        c.id_candidature,
        c.id_etudiant,
        o.titre,
        o.date_debut,
        o.date_fin,
        d.date_decision
    FROM CANDIDATURE c
    JOIN OFFRE_MOBILITE o
        ON o.id_offre = c.id_offre
    JOIN DECISION d
        ON d.id_candidature = c.id_candidature
    LEFT JOIN MOBILITE m
        ON m.id_candidature = c.id_candidature
    WHERE c.statut_candidature = 'ACCEPTEE'
    AND o.id_etablissement_accueil = %s
    AND m.id_mobilite IS NULL
    ORDER BY d.date_decision DESC
    """,
    (id_etablissement,)
)


# ============================================================
# 6. FORMULAIRE DE CREATION
# ============================================================

if not candidatures_acceptees:

    st.info(
        "Aucune candidature acceptée disponible pour créer une mobilité."
    )

else:

    for candidature in candidatures_acceptees:

        id_candidature = candidature["id_candidature"]

        with st.expander(
            f"Candidature #{id_candidature} — "
            f"{candidature['titre']}"
        ):

            st.write(
                "**Étudiant :**",
                candidature["id_etudiant"]
            )

            st.write(
                "**Date de décision :**",
                candidature["date_decision"]
            )

            st.write(
                "**Début de l'offre :**",
                candidature["date_debut"]
            )

            st.write(
                "**Fin de l'offre :**",
                candidature["date_fin"]
            )

            # Date minimale de départ :
            # après la décision et au début de l'offre.

            date_min_depart = max(
                candidature["date_decision"],
                candidature["date_debut"]
            )

            date_max_retour = candidature["date_fin"]

            if date_min_depart > date_max_retour:

                st.error(
                    "Impossible de créer une mobilité : "
                    "les dates de l'offre ne sont pas compatibles."
                )

                continue

            with st.form(
                key=f"form_mobilite_{id_candidature}"
            ):

                date_depart = st.date_input(
                    "Date de départ",
                    value=date_min_depart,
                    min_value=date_min_depart,
                    max_value=date_max_retour,
                    key=f"depart_{id_candidature}"
                )

                date_retour = st.date_input(
                    "Date de retour",
                    value=date_max_retour,
                    min_value=date_min_depart,
                    max_value=date_max_retour,
                    key=f"retour_{id_candidature}"
                )

                soumettre = st.form_submit_button(
                    "Créer la mobilité"
                )

                if soumettre:

                    if date_depart < date_min_depart:

                        st.error(
                            "Le départ doit être postérieur "
                            "à la décision et au début de l'offre."
                        )

                    elif date_retour < date_depart:

                        st.error(
                            "La date de retour doit être "
                            "postérieure ou égale à la date de départ."
                        )

                    elif date_retour > date_max_retour:

                        st.error(
                            "Le retour ne peut pas dépasser "
                            "la date de fin de l'offre."
                        )

                    else:

                        succes, resultat = execute_query(
                            """
                            INSERT INTO MOBILITE (
                                date_depart,
                                date_retour,
                                statut_mobilite,
                                id_candidature
                            )
                            SELECT
                                %s,
                                %s,
                                'PLANIFIEE',
                                c.id_candidature
                            FROM CANDIDATURE c
                            JOIN OFFRE_MOBILITE o
                                ON o.id_offre = c.id_offre
                            JOIN DECISION d
                                ON d.id_candidature = c.id_candidature
                            LEFT JOIN MOBILITE m
                                ON m.id_candidature = c.id_candidature
                            WHERE c.id_candidature = %s
                            AND c.statut_candidature = 'ACCEPTEE'
                            AND o.id_etablissement_accueil = %s
                            AND m.id_mobilite IS NULL
                            AND %s >= d.date_decision
                            AND %s >= o.date_debut
                            AND %s <= o.date_fin
                            AND %s >= %s
                            """,
                            (
                                date_depart,
                                date_retour,
                                id_candidature,
                                id_etablissement,
                                date_depart,
                                date_depart,
                                date_retour,
                                date_retour,
                                date_depart
                            )
                        )

                        if succes and resultat:
                            st.success("Mobilité créée avec succès.")
                            st.rerun()

                        elif succes:
                            st.error(
                                "La mobilité n'a pas été créée. "
                                "Vérifiez la candidature et ses dates."
                            )

                        else:
                            st.error(f"Erreur : {resultat}")
