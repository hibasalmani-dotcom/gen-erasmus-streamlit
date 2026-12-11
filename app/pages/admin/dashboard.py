import pandas as pd
import streamlit as st

from db import fetch_all, fetch_one

st.title("📊 Tableau de bord & Statistiques")

# Sécurité : vérifier que l'utilisateur connecté est bien ADMINISTRATEUR (RG18)
user = st.session_state.get("user")
if not user or user.get("role") != "ADMINISTRATEUR":
    st.error("Accès réservé aux administrateurs.")
    st.stop()


def get_count(query: str, params: tuple = ()) -> int:
    row = fetch_one(query, params)
    if not row:
        return 0
    val = next(iter(row.values()), 0)
    return int(val) if val is not None else 0


try:
    rows_offres = fetch_all("SELECT * FROM v_statistiques_offres")
    df_offres = pd.DataFrame(rows_offres) if rows_offres else pd.DataFrame()

    # 1. 4 indicateurs clés (st.metric)
    offres_ouvertes = get_count(
        "SELECT COUNT(*) AS nb FROM OFFRE_MOBILITE WHERE date_limite >= CURDATE()"
    )
    total_candidatures = (
        int(df_offres["total_candidatures"].sum())
        if not df_offres.empty and "total_candidatures" in df_offres.columns
        else get_count("SELECT COUNT(*) AS nb FROM CANDIDATURE")
    )
    candidatures_acceptees = get_count(
        "SELECT COUNT(*) AS nb FROM CANDIDATURE WHERE statut_candidature = 'ACCEPTEE'"
    )
    mobilites_actives = get_count(
        "SELECT COUNT(*) AS nb FROM MOBILITE WHERE statut_mobilite IN ('PLANIFIEE', 'EN_COURS')"
    )

    taux_acceptation = (
        round((candidatures_acceptees / total_candidatures) * 100, 1)
        if total_candidatures > 0
        else 0.0
    )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Offres ouvertes", offres_ouvertes)
    with col2:
        st.metric("Total candidatures", total_candidatures)
    with col3:
        st.metric("Taux d'acceptation", f"{taux_acceptation} %")
    with col4:
        st.metric("Mobilités actives", mobilites_actives)

    st.divider()

    # 2. Suivi des offres depuis v_statistiques_offres
    st.subheader("Suivi des capacités et places par offre")
    if not df_offres.empty:
        colonnes_prioritaires = [
            col
            for col in [
                "id_offre",
                "titre",
                "domaine",
                "etablissement_accueil",
                "ville",
                "pays",
                "date_limite",
                "date_debut",
                "date_fin",
                "capacite_totale",
                "places_occupees",
                "places_restantes",
                "total_candidatures",
            ]
            if col in df_offres.columns
        ]
        st.dataframe(df_offres[colonnes_prioritaires], use_container_width=True)
    else:
        st.info("Aucune statistique d'offre disponible pour le moment.")

    st.divider()

    # 3. Graphiques : candidatures par statut & mobilités par pays
    col_g1, col_g2 = st.columns(2)

    with col_g1:
        st.subheader("Candidatures par statut")
        rows_statut = fetch_all(
            """
            SELECT statut_candidature AS statut, COUNT(*) AS nombre
            FROM CANDIDATURE
            GROUP BY statut_candidature
            """
        )
        if rows_statut:
            df_statut = pd.DataFrame(rows_statut).set_index("statut")
            st.bar_chart(df_statut["nombre"])
        else:
            st.info("Aucune candidature à afficher.")

    with col_g2:
        st.subheader("Mobilités par pays")
        rows_pays = fetch_all(
            """
            SELECT e.pays AS pays, COUNT(m.id_mobilite) AS nombre
            FROM MOBILITE m
            JOIN CANDIDATURE c ON m.id_candidature = c.id_candidature
            JOIN OFFRE_MOBILITE o ON c.id_offre = o.id_offre
            JOIN ETABLISSEMENT e ON o.id_etablissement_accueil = e.id_etablissement
            GROUP BY e.pays
            """
        )
        if rows_pays:
            df_pays = pd.DataFrame(rows_pays).set_index("pays")
            st.bar_chart(df_pays["nombre"])
        else:
            st.info("Aucune mobilité à afficher.")

except Exception as e:
    st.error(f"Erreur lors du chargement des statistiques : {e}")