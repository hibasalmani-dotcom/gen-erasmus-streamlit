import html
import pandas as pd
import streamlit as st
from db import fetch_all, fetch_one


def e(val) -> str:
    return html.escape("" if val is None else str(val))


def icone(nom: str) -> str:
    return f'<span class="ge-icone">{e(nom)}</span>'


def entete(titre: str, chapeau: str, contexte: str | None = None, nom_icone: str = "location_on") -> None:
    ctx = (
        f'<div class="ge-entete_contexte">{icone(nom_icone)}{e(contexte)}</div>'
        if contexte
        else ""
    )
    st.html(
        f'<header class="ge-entete"><div>'
        f'<h1 class="ge-entete_titre">{e(titre)}</h1>'
        f'<p class="ge-entete_chapeau">{e(chapeau)}</p>'
        f"</div>{ctx}</header>"
    )


def section(titre: str, sous_titre: str = "", nom_icone: str = "insights") -> None:
    st.html(
        f'<div class="ge-section"><div class="ge-section_icone">{icone(nom_icone)}</div>'
        f'<div><h3 class="ge-section_titre">{e(titre)}</h3>'
        f'<p class="ge-section_sous-titre">{e(sous_titre)}</p></div></div>'
    )


def _exiger_admin() -> dict:
    user = st.session_state.get("user")
    if not user or user.get("role") != "ADMINISTRATEUR":
        st.error("RG18 : accès réservé au profil Administrateur.")
        st.stop()
    return user


def _charger_indicateurs() -> dict:
    row_offres = fetch_one(
        """
        SELECT
            COUNT(*) AS total_offres,
            COALESCE(SUM(CASE WHEN date_limite >= CURRENT_DATE AND places_restantes > 0 THEN 1 ELSE 0 END), 0) AS offres_ouvertes
        FROM v_statistiques_offres
        """,
        (),
    ) or {"total_offres": 0, "offres_ouvertes": 0}

    row_cands = fetch_one(
        """
        SELECT
            COUNT(*) AS total_cand,
            COALESCE(SUM(CASE WHEN statut_candidature = 'EN_ATTENTE' THEN 1 ELSE 0 END), 0) AS en_attente
        FROM CANDIDATURE
        """,
        (),
    ) or {"total_cand": 0, "en_attente": 0}

    row_dec = fetch_one(
        """
        SELECT
            COUNT(*) AS total_decisions,
            COALESCE(SUM(CASE WHEN resultat = 'ACCEPTEE' THEN 1 ELSE 0 END), 0) AS acceptees
        FROM DECISION
        """,
        (),
    ) or {"total_decisions": 0, "acceptees": 0}

    row_mob = fetch_one(
        """
        SELECT
            COUNT(*) AS mobilites_actives
        FROM MOBILITE
        WHERE statut_mobilite IN ('PLANIFIEE', 'EN_COURS')
        """,
        (),
    ) or {"mobilites_actives": 0}

    total_dec = int(row_dec.get("total_decisions") or 0)
    acceptees = int(row_dec.get("acceptees") or 0)
    if total_dec > 0:
        taux_str = f"{round((acceptees / total_dec) * 100)}%"
        taux_detail = f"{acceptees} acceptées sur {total_dec} décisions"
    else:
        taux_str = "Non applicable"
        taux_detail = "Aucune décision enregistrée"

    return {
        "offres_ouvertes": int(row_offres.get("offres_ouvertes") or 0),
        "total_offres": int(row_offres.get("total_offres") or 0),
        "total_cand": int(row_cands.get("total_cand") or 0),
        "en_attente": int(row_cands.get("en_attente") or 0),
        "taux_str": taux_str,
        "taux_detail": taux_detail,
        "mobilites_actives": int(row_mob.get("mobilites_actives") or 0),
    }


def _charger_suivi_offres() -> pd.DataFrame:
    rows = fetch_all(
        """
        SELECT
            titre,
            etablissement_accueil,
            capacite_totale,
            places_occupees,
            places_restantes
        FROM v_statistiques_offres
        ORDER BY date_limite ASC, titre ASC
        """,
        (),
    ) or []

    if not rows:
        return pd.DataFrame(
            columns=["Offre", "Établissement d'accueil", "Capacité", "Occupées", "Restantes", "Remplissage"]
        )

    records = []
    for r in rows:
        cap = max(int(r.get("capacite_totale") or 0), 0)
        occ = max(int(r.get("places_occupees") or 0), 0)
        rest = max(int(r.get("places_restantes") or 0), 0)
        taux = min(max((occ / cap) if cap > 0 else 0.0, 0.0), 1.0)
        records.append(
            {
                "Offre": r.get("titre", ""),
                "Établissement d'accueil": r.get("etablissement_accueil", ""),
                "Capacité": cap,
                "Occupées": occ,
                "Restantes": rest,
                "Remplissage": taux,
            }
        )
    return pd.DataFrame(records)


def _charger_candidatures_par_statut() -> pd.DataFrame:
    rows = fetch_all(
        """
        SELECT statut_candidature, COUNT(*) AS nb
        FROM CANDIDATURE
        GROUP BY statut_candidature
        """,
        (),
    ) or []
    counts = {r["statut_candidature"]: int(r["nb"]) for r in rows}
    libelles = [
        ("EN_ATTENTE", "En attente"),
        ("EN_COURS", "En cours d'examen"),
        ("ACCEPTEE", "Acceptée"),
        ("REFUSEE", "Refusée"),
    ]
    return pd.DataFrame(
        [{"Statut": label, "Candidatures": counts.get(code, 0)} for code, label in libelles]
    )


def _charger_mobilites_par_pays() -> pd.DataFrame:
    rows = fetch_all(
        """
        SELECT
            COALESCE(e.pays, 'Non renseigné') AS pays,
            m.statut_mobilite,
            COUNT(*) AS nb
        FROM MOBILITE m
        JOIN CANDIDATURE c ON c.id_candidature = m.id_candidature
        JOIN OFFRE_MOBILITE o ON o.id_offre = c.id_offre
        LEFT JOIN ETABLISSEMENT e ON e.id_etablissement = o.id_etablissement_accueil
        GROUP BY COALESCE(e.pays, 'Non renseigné'), m.statut_mobilite
        ORDER BY pays ASC
        """,
        (),
    ) or []

    statuts_ordre = [
        ("PLANIFIEE", "Planifiée"),
        ("EN_COURS", "En cours"),
        ("TERMINEE", "Terminée"),
        ("ANNULEE", "Annulée"),
    ]
    par_pays: dict[str, dict[str, int]] = {}
    for r in rows:
        pays = r.get("pays") or "Non renseigné"
        code = r.get("statut_mobilite") or ""
        par_pays.setdefault(pays, {label: 0 for _, label in statuts_ordre})
        for c_code, c_label in statuts_ordre:
            if code == c_code:
                par_pays[pays][c_label] += int(r.get("nb") or 0)

    if not par_pays:
        return pd.DataFrame(columns=["Pays", "Planifiée", "En cours", "Terminée", "Annulée"])

    data = []
    for pays, vals in sorted(par_pays.items()):
        row_dict = {"Pays": pays}
        row_dict.update(vals)
        data.append(row_dict)
    return pd.DataFrame(data)


_exiger_admin()

entete(
    "Tableau de bord",
    "Suivez le programme d'un coup d'œil : offres, candidatures, décisions et mobilités.",
    contexte="Programme GEN Erasmus",
    nom_icone="insights",
)

st.caption("Consultation uniquement : l'administrateur ne traite aucun dossier (RG18).")

ind = _charger_indicateurs()

c1, c2, c3, c4 = st.columns(4, gap="medium")
with c1:
    st.metric(
        "Offres ouvertes",
        ind["offres_ouvertes"],
        f"sur {ind['total_offres']} offres",
        icon=":material/flight_takeoff:",
        delta_color="off",
        delta_arrow="off",
    )
with c2:
    st.metric(
        "Candidatures",
        ind["total_cand"],
        f"{ind['en_attente']} en attente",
        icon=":material/fact_check:",
        delta_color="off",
        delta_arrow="off",
    )
with c3:
    st.metric(
        "Taux d'acceptation",
        ind["taux_str"],
        ind["taux_detail"],
        icon=":material/check_circle:",
        delta_color="off",
        delta_arrow="off",
    )
with c4:
    st.metric(
        "Mobilités actives",
        ind["mobilites_actives"],
        "planifiées ou en cours",
        icon=":material/flight:",
        delta_color="off",
        delta_arrow="off",
    )

st.space("medium")

with st.container(key="ge_panneau_suivi_offres"):
    section(
        "Suivi des offres",
        "Capacité, places occupées (hors mobilités annulées) et places restantes",
        nom_icone="analytics",
    )
    df_offres = _charger_suivi_offres()
    if df_offres.empty:
        st.info("Aucune offre disponible pour le moment.", icon=":material/info:")
    else:
        st.dataframe(
            df_offres,
            key="dash_df_offres",
            width="stretch",
            hide_index=True,
            column_config={
                "Offre": st.column_config.TextColumn("Offre"),
                "Établissement d'accueil": st.column_config.TextColumn("Établissement d'accueil"),
                "Capacité": st.column_config.NumberColumn("Capacité", format="%d"),
                "Occupées": st.column_config.NumberColumn("Occupées", format="%d"),
                "Restantes": st.column_config.NumberColumn("Restantes", format="%d"),
                "Remplissage": st.column_config.ProgressColumn(
                    "Remplissage",
                    format="percent",
                    min_value=0.0,
                    max_value=1.0,
                ),
            },
        )

st.space("medium")

g_gauche, g_droite = st.columns(2, gap="medium")

with g_gauche:
    with st.container(key="ge_panneau_cand_statut"):
        section(
            "Candidatures par statut",
            "Répartition selon CANDIDATURE.statut_candidature",
            nom_icone="bar_chart",
        )
        df_statut = _charger_candidatures_par_statut()
        st.bar_chart(
            df_statut,
            x="Statut",
            y="Candidatures",
            horizontal=True,
            color="#254BCF",
            x_label="",
            y_label="",
        )

with g_droite:
    with st.container(key="ge_panneau_mob_pays"):
        section(
            "Mobilités par pays",
            "MOBILITE jointe au pays de l'établissement d'accueil",
            nom_icone="public",
        )
        df_pays = _charger_mobilites_par_pays()
        if df_pays.empty:
            st.info("Aucune mobilité enregistrée pour le moment.", icon=":material/info:")
        else:
            st.bar_chart(
                df_pays.set_index("Pays"),
                horizontal=True,
                color=["#254BCF", "#93580A", "#127A55", "#687389"],
                x_label="",
                y_label="",
            )