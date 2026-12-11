from datetime import date, timedelta
import pandas as pd
import streamlit as st

from db import execute_query, fetch_all, fetch_one

st.title("🏛️ Établissements & Offres de mobilité")

# Sécurité : vérifier que l'utilisateur connecté est bien ADMINISTRATEUR (RG18)
user = st.session_state.get("user")
if not user or user.get("role") != "ADMINISTRATEUR":
    st.error("Accès réservé aux administrateurs.")
    st.stop()


def charger_etablissements() -> list[dict]:
    return fetch_all(
        """
        SELECT
            e.id_etablissement,
            e.nom_etablissement,
            e.ville,
            e.pays,
            CASE
                WHEN eo.id_etablissement IS NOT NULL THEN 'ORIGINE'
                WHEN ep.id_etablissement IS NOT NULL THEN 'PARTENAIRE'
                ELSE 'NON_DEFINI'
            END AS type_etablissement,
            ep.id_responsable
        FROM ETABLISSEMENT e
        LEFT JOIN ETABLISSEMENT_ORIGINE eo ON eo.id_etablissement = e.id_etablissement
        LEFT JOIN ETABLISSEMENT_PARTENAIRE ep ON ep.id_etablissement = e.id_etablissement
        ORDER BY e.nom_etablissement, e.ville, e.pays
        """
    )


def charger_partenaires() -> list[dict]:
    return fetch_all(
        """
        SELECT
            ep.id_etablissement,
            e.nom_etablissement,
            e.ville,
            e.pays
        FROM ETABLISSEMENT_PARTENAIRE ep
        JOIN ETABLISSEMENT e ON e.id_etablissement = ep.id_etablissement
        ORDER BY e.nom_etablissement
        """
    )


def charger_offres() -> list[dict]:
    return fetch_all(
        """
        SELECT
            o.id_offre,
            o.titre,
            o.description,
            o.domaine,
            o.date_limite,
            o.date_debut,
            o.date_fin,
            o.places,
            o.id_etablissement_accueil,
            e.nom_etablissement AS etablissement_partenaire,
            e.ville,
            e.pays,
            COUNT(DISTINCT CASE
                WHEN c.statut_candidature = 'ACCEPTEE'
                 AND (m.statut_mobilite IS NULL OR m.statut_mobilite <> 'ANNULEE')
                THEN c.id_candidature
            END) AS places_occupees
        FROM OFFRE_MOBILITE o
        JOIN ETABLISSEMENT e ON e.id_etablissement = o.id_etablissement_accueil
        LEFT JOIN CANDIDATURE c ON c.id_offre = o.id_offre
        LEFT JOIN MOBILITE m ON m.id_candidature = c.id_candidature
        GROUP BY
            o.id_offre,
            o.titre,
            o.description,
            o.domaine,
            o.date_limite,
            o.date_debut,
            o.date_fin,
            o.places,
            o.id_etablissement_accueil,
            e.nom_etablissement,
            e.ville,
            e.pays
        ORDER BY o.id_offre DESC
        """
    )


# ============================================================================
# SECTION 1 : ÉTABLISSEMENTS (ORIGINE / PARTENAIRE - RG4 & RG19)
# ============================================================================
st.header("1. Établissements (Origine & Partenaires)")

etablissements = charger_etablissements()
if etablissements:
    st.dataframe(pd.DataFrame(etablissements), use_container_width=True)
else:
    st.info("Aucun établissement enregistré pour le moment.")

st.subheader("Créer un établissement")
with st.form("form_creer_etablissement"):
    col1, col2 = st.columns(2)
    with col1:
        nom_etab = st.text_input("Nom de l'établissement *")
        ville_etab = st.text_input("Ville *")
    with col2:
        pays_etab = st.text_input("Pays *")
        type_etab = st.selectbox("Type d'établissement (figé après création - RG4) *", ["ORIGINE", "PARTENAIRE"])

    submit_etab = st.form_submit_button("Ajouter l'établissement")

if submit_etab:
    if not nom_etab.strip() or not ville_etab.strip() or not pays_etab.strip():
        st.error("Veuillez renseigner le nom, la ville et le pays.")
    else:
        ok, res = execute_query(
            """
            INSERT INTO ETABLISSEMENT (nom_etablissement, ville, pays)
            VALUES (%s, %s, %s)
            """,
            (nom_etab.strip(), ville_etab.strip(), pays_etab.strip()),
        )
        if not ok:
            st.error(f"Erreur création établissement : {res}")
        else:
            id_new_etab = int(res)
            if type_etab == "ORIGINE":
                ok_sub, res_sub = execute_query(
                    "INSERT INTO ETABLISSEMENT_ORIGINE (id_etablissement) VALUES (%s)",
                    (id_new_etab,),
                )
            else:
                ok_sub, res_sub = execute_query(
                    "INSERT INTO ETABLISSEMENT_PARTENAIRE (id_etablissement, id_responsable) VALUES (%s, NULL)",
                    (id_new_etab,),
                )

            if not ok_sub:
                st.error(f"Établissement créé mais rattachement {type_etab} refusé : {res_sub}")
            else:
                st.success(f"Établissement '{nom_etab.strip()}' ({type_etab}) ajouté avec succès.")
                st.rerun()

st.caption(
    "Note RG4 : le type d'un établissement (ORIGINE ou PARTENAIRE) est exclusif et figé dès qu'il est référencé."
)

st.divider()

# ============================================================================
# SECTION 2 : OFFRES DE MOBILITÉ (RG8, RG14, RG16)
# ============================================================================
st.header("2. Offres de mobilité")

partenaires = charger_partenaires()
offres = charger_offres()

if offres:
    st.dataframe(pd.DataFrame(offres), use_container_width=True)
else:
    st.info("Aucune offre de mobilité enregistrée pour le moment.")

if not partenaires:
    st.warning("Ajoutez d'abord au moins un établissement PARTENAIRE pour créer une offre de mobilité.")
else:
    options_partenaires = {
        f"{p['nom_etablissement']} ({p['ville']}, {p['pays']})": p["id_etablissement"]
        for p in partenaires
    }

    st.subheader("Créer une nouvelle offre")
    with st.form("form_creer_offre"):
        titre = st.text_input("Intitulé de l'offre *")
        domaine = st.text_input("Domaine d'études *")
        description = st.text_area("Description et conditions *")
        partenaire_label = st.selectbox("Établissement partenaire d'accueil *", list(options_partenaires.keys()))

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            date_limite = st.date_input("Date limite de dépôt *", value=date.today() + timedelta(days=15))
        with c2:
            date_debut = st.date_input("Date de début *", value=date.today() + timedelta(days=45))
        with c3:
            date_fin = st.date_input("Date de fin *", value=date.today() + timedelta(days=180))
        with c4:
            places = st.number_input("Capacité (places) *", min_value=1, step=1, value=5)

        submit_offre = st.form_submit_button("Créer l'offre")

    if submit_offre:
        if not titre.strip() or not domaine.strip() or not description.strip():
            st.error("Veuillez remplir l'intitulé, le domaine et la description.")
        elif not (date_limite < date_debut < date_fin):
            st.error("Règle RG8/RG14 : il faut respecter date_limite < date_debut < date_fin.")
        else:
            ok, res = execute_query(
                """
                INSERT INTO OFFRE_MOBILITE (
                    titre, description, domaine,
                    date_debut, date_fin, date_limite,
                    places, id_etablissement_accueil
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    titre.strip(),
                    description.strip(),
                    domaine.strip(),
                    date_debut,
                    date_fin,
                    date_limite,
                    int(places),
                    options_partenaires[partenaire_label],
                ),
            )
            if not ok:
                st.error(f"Erreur lors de la création de l'offre : {res}")
            else:
                st.success("Offre de mobilité créée avec succès.")
                st.rerun()

    if offres:
        st.subheader("Modifier une offre existante")
        options_offres = {
            f"#{o['id_offre']} — {o['titre']} ({o['etablissement_partenaire']})": o
            for o in offres
        }
        offre_choisie_label = st.selectbox("Sélectionner une offre à modifier", list(options_offres.keys()))
        offre_actuelle = options_offres[offre_choisie_label]

        labels_list = list(options_partenaires.keys())
        ids_list = list(options_partenaires.values())
        index_part = ids_list.index(offre_actuelle["id_etablissement_accueil"]) if offre_actuelle["id_etablissement_accueil"] in ids_list else 0

        with st.form("form_modifier_offre"):
            m_titre = st.text_input("Intitulé *", value=offre_actuelle["titre"])
            m_domaine = st.text_input("Domaine *", value=offre_actuelle["domaine"])
            m_description = st.text_area("Description *", value=offre_actuelle["description"])
            m_partenaire_label = st.selectbox("Établissement partenaire *", labels_list, index=index_part)

            mc1, mc2, mc3, mc4 = st.columns(4)
            with mc1:
                m_limite = st.date_input("Date limite *", value=offre_actuelle["date_limite"])
            with mc2:
                m_debut = st.date_input("Date de début *", value=offre_actuelle["date_debut"])
            with mc3:
                m_fin = st.date_input("Date de fin *", value=offre_actuelle["date_fin"])
            with mc4:
                m_places = st.number_input(
                    "Capacité (places) *",
                    min_value=1,
                    step=1,
                    value=int(offre_actuelle["places"]),
                )

            st.caption(f"Places actuellement occupées sur cette offre : {offre_actuelle['places_occupees']} (RG16)")
            submit_modif = st.form_submit_button("Enregistrer les modifications")

        if submit_modif:
            if not m_titre.strip() or not m_domaine.strip() or not m_description.strip():
                st.error("Veuillez remplir l'intitulé, le domaine et la description.")
            elif not (m_limite < m_debut < m_fin):
                st.error("Règle RG8/RG14 : il faut respecter date_limite < date_debut < date_fin.")
            elif int(m_places) < int(offre_actuelle["places_occupees"]):
                st.error(
                    f"Règle RG16 : la capacité ({int(m_places)}) ne peut pas être inférieure aux places occupées ({offre_actuelle['places_occupees']})."
                )
            else:
                ok, res = execute_query(
                    """
                    UPDATE OFFRE_MOBILITE
                    SET titre = %s,
                        description = %s,
                        domaine = %s,
                        date_debut = %s,
                        date_fin = %s,
                        date_limite = %s,
                        places = %s,
                        id_etablissement_accueil = %s
                    WHERE id_offre = %s
                    """,
                    (
                        m_titre.strip(),
                        m_description.strip(),
                        m_domaine.strip(),
                        m_debut,
                        m_fin,
                        m_limite,
                        int(m_places),
                        options_partenaires[m_partenaire_label],
                        offre_actuelle["id_offre"],
                    ),
                )
                if not ok:
                    st.error(f"Erreur lors de la modification : {res}")
                else:
                    st.success("Offre mise à jour avec succès.")
                    st.rerun()