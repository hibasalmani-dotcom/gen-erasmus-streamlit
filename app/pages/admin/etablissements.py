from datetime import date, timedelta
import html
import streamlit as st
from db import execute_query, fetch_all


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


def section(titre: str, sous_titre: str = "", nom_icone: str = "account_balance") -> None:
    st.html(
        f'<div class="ge-section"><div class="ge-section_icone">{icone(nom_icone)}</div>'
        f'<div><h3 class="ge-section_titre">{e(titre)}</h3>'
        f'<p class="ge-section_sous-titre">{e(sous_titre)}</p></div></div>'
    )


def badge(texte: str, ton: str = "neutre") -> str:
    return (
        f'<span class="ge-badge ge-badge--{e(ton)}">'
        f'<span class="ge-badge_point"></span>{e(texte)}</span>'
    )


def _format_date_fr(val) -> str:
    if not val:
        return "—"
    if hasattr(val, "strftime"):
        d = val.date() if hasattr(val, "date") else val
    else:
        try:
            d = date.fromisoformat(str(val)[:10])
        except ValueError:
            return str(val)
    mois = {
        1: "janv.",
        2: "févr.",
        3: "mars",
        4: "avr.",
        5: "mai",
        6: "juin",
        7: "juil.",
        8: "août",
        9: "sept.",
        10: "oct.",
        11: "nov.",
        12: "déc.",
    }
    return f"{d.day} {mois.get(d.month, '')} {d.year}"


def _etat_offre(row: dict) -> tuple[str, str]:
    date_limite = row.get("date_limite")
    if hasattr(date_limite, "date"):
        date_limite = date_limite.date()
    elif isinstance(date_limite, str) and date_limite:
        try:
            date_limite = date.fromisoformat(date_limite[:10])
        except ValueError:
            date_limite = None

    restantes = int(row.get("places_restantes") or 0)
    if date_limite is not None and date_limite < date.today():
        return ("Fermée", "fermee")
    if restantes <= 0:
        return ("Complète", "complete")
    return ("Ouverte", "ouverte")


def _exiger_admin() -> dict:
    user = st.session_state.get("user")
    if not user or user.get("role") != "ADMINISTRATEUR":
        st.error("RG18 : accès réservé au profil Administrateur.")
        st.stop()
    return user


def _afficher_flash() -> None:
    msg = st.session_state.pop("etab_flash_ok", None)
    if msg:
        st.success(msg, icon=":material/check_circle:")


def _charger_etablissements() -> list[dict]:
    rows = fetch_all(
        """
        SELECT
            et.id_etablissement,
            et.nom_etablissement,
            et.ville,
            et.pays,
            CASE
                WHEN ep.id_etablissement IS NOT NULL THEN 'PARTENAIRE'
                WHEN eo.id_etablissement IS NOT NULL THEN 'ORIGINE'
                ELSE 'NON_DEFINI'
            END AS type_etab,
            (
                SELECT COUNT(*)
                FROM ETUDIANT stu
                WHERE stu.id_etablissement_origine = et.id_etablissement
            ) AS nb_etudiants,
            (
                SELECT COUNT(*)
                FROM OFFRE_MOBILITE o
                WHERE o.id_etablissement_accueil = et.id_etablissement
            ) AS nb_offres,
            u.prenom AS resp_prenom,
            u.nom AS resp_nom,
            u.actif AS resp_actif
        FROM ETABLISSEMENT et
        LEFT JOIN ETABLISSEMENT_PARTENAIRE ep ON ep.id_etablissement = et.id_etablissement
        LEFT JOIN ETABLISSEMENT_ORIGINE eo ON eo.id_etablissement = et.id_etablissement
        LEFT JOIN RESPONSABLE r ON r.id_utilisateur = ep.id_responsable
        LEFT JOIN UTILISATEUR u ON u.id_utilisateur = r.id_utilisateur
        ORDER BY et.nom_etablissement ASC
        """,
        (),
    ) or []
    return rows


def _charger_partenaires_actifs() -> list[dict]:
    rows = fetch_all(
        """
        SELECT
            et.id_etablissement,
            et.nom_etablissement,
            et.ville,
            et.pays
        FROM ETABLISSEMENT et
        JOIN ETABLISSEMENT_PARTENAIRE ep ON ep.id_etablissement = et.id_etablissement
        ORDER BY et.nom_etablissement ASC
        """,
        (),
    ) or []
    return rows


def _charger_offres() -> list[dict]:
    rows = fetch_all(
        """
        SELECT
            id_offre,
            titre,
            domaine,
            description,
            id_etablissement_accueil,
            etablissement_accueil,
            ville,
            pays,
            date_limite,
            date_debut,
            date_fin,
            capacite_totale,
            places_occupees,
            places_restantes
        FROM v_statistiques_offres
        ORDER BY date_limite ASC, titre ASC
        """,
        (),
    ) or []
    return rows


def _ajouter_etablissement(nom: str, ville: str, pays: str, type_choisi: str) -> tuple[bool, str]:
    nom_clean = (nom or "").strip()
    ville_clean = (ville or "").strip()
    pays_clean = (pays or "").strip()

    if not nom_clean or not ville_clean or not pays_clean:
        return False, "Veuillez renseigner le nom, la ville et le pays de l'établissement."

    ok, res = execute_query(
        """
        INSERT INTO ETABLISSEMENT (nom_etablissement, ville, pays)
        VALUES (%s, %s, %s)
        """,
        (nom_clean, ville_clean, pays_clean),
    )
    if not ok:
        return False, str(res)

    if not isinstance(res, int) or res <= 0:
        return False, "Impossible de récupérer l'identifiant de l'établissement créé."

    id_etab = res
    if type_choisi == "PARTENAIRE":
        ok2, res2 = execute_query(
            "INSERT INTO ETABLISSEMENT_PARTENAIRE (id_etablissement) VALUES (%s)",
            (id_etab,),
        )
    else:
        ok2, res2 = execute_query(
            "INSERT INTO ETABLISSEMENT_ORIGINE (id_etablissement) VALUES (%s)",
            (id_etab,),
        )

    if not ok2:
        return False, str(res2)

    return True, f"Établissement « {nom_clean} » ajouté."


_exiger_admin()

entete(
    "Établissements et offres",
    "Gérez le référentiel des écoles d'origine et des universités partenaires, puis publiez et ajustez les offres de mobilité.",
    contexte="Programme GEN Erasmus",
    nom_icone="account_balance",
)

_afficher_flash()

onglet_etab, onglet_offres = st.tabs(["Établissements", "Offres de mobilité"])

with onglet_etab:
    etablissements = _charger_etablissements()

    with st.container(key="ge_panneau_filtres_etab"):
        f1, f2 = st.columns([2, 1.5], gap="medium")
        with f1:
            recherche_etab = st.text_input(
                "Rechercher",
                placeholder="Nom, ville ou pays",
                icon=":material/search:",
                key="etab_recherche",
            )
        with f2:
            filtre_type = st.segmented_control(
                "Type",
                options=["Tous", "Origine", "Partenaire"],
                default="Tous",
                key="etab_filtre_type",
            )

    q = (recherche_etab or "").strip().lower()
    type_sel = filtre_type or "Tous"
    etab_filtres = []
    for row in etablissements:
        t = row.get("type_etab")
        if type_sel == "Origine" and t != "ORIGINE":
            continue
        if type_sel == "Partenaire" and t != "PARTENAIRE":
            continue
        texte_recherche = (
            f"{row.get('nom_etablissement', '')} {row.get('ville', '')} {row.get('pays', '')}"
        ).lower()
        if q and q not in texte_recherche:
            continue
        etab_filtres.append(row)

    section("Référentiel des établissements", f"{len(etab_filtres)} établissement(s) affiché(s)", "apartment")

    if not etab_filtres:
        st.html(
            '<div class="ge-vide">'
            f'{icone("apartment")}'
            "<div><strong>Aucun établissement trouvé</strong>"
            "<span>Modifiez vos filtres ou ajoutez un nouvel établissement ci-dessous.</span></div></div>"
        )
    else:
        lignes_html = []
        for r in etab_filtres:
            t = r.get("type_etab")
            if t == "PARTENAIRE":
                badge_type = badge("Partenaire", "partenaire")
                nb_offres = int(r.get("nb_offres") or 0)
                ratt_principal = f"{nb_offres} offre(s)"
                if r.get("resp_nom") or r.get("resp_prenom"):
                    resp_txt = f"{r.get('resp_prenom', '')} {r.get('resp_nom', '')}".strip()
                    if not r.get("resp_actif"):
                        resp_txt = f"{resp_txt} (désactivé)"
                else:
                    resp_txt = "aucun responsable"
                ratt_html = (
                    f'<div class="ge-cellule_principal">{e(ratt_principal)}</div>'
                    f'<div class="ge-cellule_secondaire">{e(resp_txt)}</div>'
                )
            elif t == "ORIGINE":
                badge_type = badge("Origine", "origine")
                nb_etu = int(r.get("nb_etudiants") or 0)
                ratt_html = f'<div class="ge-cellule_principal">{nb_etu} étudiant(s)</div>'
            else:
                badge_type = badge("Non référencé", "neutre")
                ratt_html = '<span class="ge-cellule_vide">—</span>'

            lieu = f"{r.get('ville', '')}, {r.get('pays', '')}"
            lignes_html.append(
                "<tr>"
                f'<td><div class="ge-cellule_principal">{e(r.get("nom_etablissement"))}</div>'
                f'<div class="ge-cellule_secondaire">{e(lieu)}</div></td>'
                f"<td>{badge_type}</td>"
                f"<td>{ratt_html}</td>"
                f'<td>{badge("Type figé", "neutre")}</td>'
                "</tr>"
            )

        st.html(
            '<div class="ge-table-cadre"><table class="ge-table">'
            "<thead><tr>"
            "<th>Établissement</th><th>Type</th><th>Rattachements</th><th>Contrainte</th>"
            "</tr></thead>"
            f'<tbody>{"".join(lignes_html)}</tbody>'
            "</table></div>"
        )

    st.space("medium")

    with st.container(key="ge_carte_ajout_etab"):
        section(
            "Ajouter un établissement",
            "Insertion dans ETABLISSEMENT puis dans la sous-table exclusive (RG4, RG19)",
            nom_icone="add_business",
        )
        with st.form("etab_form_ajout", clear_on_submit=False):
            c_nom, c_type = st.columns([2, 1], gap="medium")
            with c_nom:
                nom_saisi = st.text_input("Nom de l'établissement", key="etab_add_nom")
            with c_type:
                type_saisi = st.radio(
                    "Type d'établissement",
                    options=["ORIGINE", "PARTENAIRE"],
                    format_func=lambda x: "Origine" if x == "ORIGINE" else "Partenaire",
                    horizontal=True,
                    key="etab_add_type",
                )

            c_ville, c_pays = st.columns(2, gap="medium")
            with c_ville:
                ville_saisie = st.text_input("Ville", key="etab_add_ville")
            with c_pays:
                pays_saisi = st.text_input("Pays", key="etab_add_pays")

            soumis_etab = st.form_submit_button(
                "Ajouter l'établissement",
                type="primary",
                icon=":material/add:",
                width="stretch",
            )

        if soumis_etab:
            ok_add, msg_add = _ajouter_etablissement(nom_saisi, ville_saisie, pays_saisi, type_saisi)
            if ok_add:
                st.session_state["etab_flash_ok"] = msg_add
                st.rerun()
            else:
                st.error(msg_add, icon=":material/error:")

with onglet_offres:
    offres = _charger_offres()
    partenaires = _charger_partenaires_actifs()

    section("Offres de mobilité", f"{len(offres)} offre(s) enregistrée(s)", "flight_takeoff")

    if not offres:
        st.html(
            '<div class="ge-vide">'
            f'{icone("flight_takeoff")}'
            "<div><strong>Aucune offre de mobilité</strong>"
            "<span>Publiez une première offre rattachée à un établissement partenaire.</span></div></div>"
        )
    else:
        lignes_offres = []
        for o in offres:
            etat_lbl, etat_ton = _etat_offre(o)
            periode = f"{_format_date_fr(o.get('date_debut'))} – {_format_date_fr(o.get('date_fin'))}"
            limite = _format_date_fr(o.get("date_limite"))
            occ = int(o.get("places_occupees") or 0)
            cap = int(o.get("capacite_totale") or 0)
            lieu = f"{o.get('ville', '')}, {o.get('pays', '')}"

            lignes_offres.append(
                "<tr>"
                f'<td><div class="ge-cellule_principal">{e(o.get("titre"))}</div>'
                f'<div class="ge-cellule_secondaire">{e(o.get("domaine"))}</div></td>'
                f'<td><div class="ge-cellule_principal">{e(o.get("etablissement_accueil"))}</div>'
                f'<div class="ge-cellule_secondaire">{e(lieu)}</div></td>'
                f'<td>{e(limite)}</td>'
                f'<td>{e(periode)}</td>'
                f'<td><b>{occ} / {cap}</b></td>'
                f"<td>{badge(etat_lbl, etat_ton)}</td>"
                "</tr>"
            )

        st.html(
            '<div class="ge-table-cadre"><table class="ge-table">'
            "<thead><tr>"
            "<th>Offre</th><th>Établissement d'accueil</th><th>Date limite</th>"
            "<th>Période</th><th>Places occupées</th><th>État</th>"
            "</tr></thead>"
            f'<tbody>{"".join(lignes_offres)}</tbody>'
            "</table></div>"
        )

    st.space("medium")

    col_pub, col_mod = st.columns(2, gap="medium")

    with col_pub:
        with st.container(key="ge_carte_publier_offre"):
            section(
                "Publier une offre",
                "Insertion dans OFFRE_MOBILITE (RG3, RG8, RG14)",
                nom_icone="post_add",
            )
            if not partenaires:
                st.warning(
                    "Ajoutez d'abord un établissement partenaire pour publier une offre.",
                    icon=":material/warning:",
                )
            else:
                map_part = {
                    f"{p['nom_etablissement']} ({p['ville']}, {p['pays']})": p["id_etablissement"]
                    for p in partenaires
                }
                with st.form("etab_form_publier"):
                    titre_pub = st.text_input("Titre", key="etab_pub_titre")
                    part_lbl = st.selectbox(
                        "Établissement d'accueil",
                        options=list(map_part.keys()),
                        key="etab_pub_partenaire",
                    )
                    domaine_pub = st.text_input("Domaine", key="etab_pub_domaine")
                    desc_pub = st.text_area("Description", key="etab_pub_desc")

                    d1, d2 = st.columns(2, gap="medium")
                    with d1:
                        limite_pub = st.date_input(
                            "Date limite",
                            value=date.today() + timedelta(days=20),
                            key="etab_pub_limite",
                        )
                        debut_pub = st.date_input(
                            "Date de début",
                            value=date.today() + timedelta(days=45),
                            key="etab_pub_debut",
                        )
                    with d2:
                        fin_pub = st.date_input(
                            "Date de fin",
                            value=date.today() + timedelta(days=150),
                            key="etab_pub_fin",
                        )
                        places_pub = st.number_input(
                            "Places",
                            min_value=0,
                            step=1,
                            value=2,
                            key="etab_pub_places",
                        )

                    soumis_pub = st.form_submit_button(
                        "Publier l'offre",
                        type="primary",
                        icon=":material/send:",
                        width="stretch",
                    )

                if soumis_pub:
                    titre_c = (titre_pub or "").strip()
                    dom_c = (domaine_pub or "").strip()
                    desc_c = (desc_pub or "").strip()
                    if not titre_c or not dom_c:
                        st.error("Le titre et le domaine de l'offre sont obligatoires.", icon=":material/error:")
                    else:
                        ok_p, res_p = execute_query(
                            """
                            INSERT INTO OFFRE_MOBILITE (
                                titre, domaine, description,
                                date_limite, date_debut, date_fin,
                                places, id_etablissement_accueil
                            )
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                            """,
                            (
                                titre_c,
                                dom_c,
                                desc_c,
                                limite_pub,
                                debut_pub,
                                fin_pub,
                                int(places_pub),
                                map_part[part_lbl],
                            ),
                        )
                        if ok_p:
                            st.session_state["etab_flash_ok"] = f"Offre « {titre_c} » publiée."
                            st.rerun()
                        else:
                            st.error(str(res_p), icon=":material/error:")

    with col_mod:
        with st.container(key="ge_carte_modifier_offre"):
            section(
                "Modifier une offre",
                "Mise à jour contrôlée par la base (RG8, RG14, RG16)",
                nom_icone="edit_note",
            )
            if not offres:
                st.info("Aucune offre à modifier.", icon=":material/info:")
            else:
                offre_par_label = {
                    f"{o['titre']} — {o['etablissement_accueil']}": o for o in offres
                }
                cle_offre = st.selectbox(
                    "Offre à modifier",
                    options=list(offre_par_label.keys()),
                    key="etab_mod_select",
                )
                offre_courante = offre_par_label[cle_offre]

                def _to_date(v, fallback: date) -> date:
                    if hasattr(v, "date"):
                        return v.date()
                    if isinstance(v, date):
                        return v
                    if isinstance(v, str) and v:
                        try:
                            return date.fromisoformat(v[:10])
                        except ValueError:
                            return fallback
                    return fallback

                with st.form("etab_form_modifier"):
                    titre_mod = st.text_input(
                        "Titre",
                        value=str(offre_courante.get("titre") or ""),
                        key=f"etab_mod_titre_{offre_courante['id_offre']}",
                    )
                    domaine_mod = st.text_input(
                        "Domaine",
                        value=str(offre_courante.get("domaine") or ""),
                        key=f"etab_mod_dom_{offre_courante['id_offre']}",
                    )
                    desc_mod = st.text_area(
                        "Description",
                        value=str(offre_courante.get("description") or ""),
                        key=f"etab_mod_desc_{offre_courante['id_offre']}",
                    )

                    m1, m2 = st.columns(2, gap="medium")
                    with m1:
                        limite_mod = st.date_input(
                            "Date limite",
                            value=_to_date(offre_courante.get("date_limite"), date.today() + timedelta(days=15)),
                            key=f"etab_mod_limite_{offre_courante['id_offre']}",
                        )
                        debut_mod = st.date_input(
                            "Date de début",
                            value=_to_date(offre_courante.get("date_debut"), date.today() + timedelta(days=30)),
                            key=f"etab_mod_debut_{offre_courante['id_offre']}",
                        )
                    with m2:
                        fin_mod = st.date_input(
                            "Date de fin",
                            value=_to_date(offre_courante.get("date_fin"), date.today() + timedelta(days=120)),
                            key=f"etab_mod_fin_{offre_courante['id_offre']}",
                        )
                        places_mod = st.number_input(
                            "Places",
                            min_value=0,
                            step=1,
                            value=int(offre_courante.get("capacite_totale") or 0),
                            key=f"etab_mod_places_{offre_courante['id_offre']}",
                        )

                    soumis_mod = st.form_submit_button(
                        "Enregistrer les modifications",
                        type="primary",
                        icon=":material/save:",
                        width="stretch",
                    )

                if soumis_mod:
                    titre_mc = (titre_mod or "").strip()
                    dom_mc = (domaine_mod or "").strip()
                    desc_mc = (desc_mod or "").strip()
                    if not titre_mc or not dom_mc:
                        st.error("Le titre et le domaine de l'offre sont obligatoires.", icon=":material/error:")
                    else:
                        ok_m, res_m = execute_query(
                            """
                            UPDATE OFFRE_MOBILITE
                            SET
                                titre = %s,
                                domaine = %s,
                                description = %s,
                                date_limite = %s,
                                date_debut = %s,
                                date_fin = %s,
                                places = %s
                            WHERE id_offre = %s
                            """,
                            (
                                titre_mc,
                                dom_mc,
                                desc_mc,
                                limite_mod,
                                debut_mod,
                                fin_mod,
                                int(places_mod),
                                int(offre_courante["id_offre"]),
                            ),
                        )
                        if ok_m:
                            st.session_state["etab_flash_ok"] = f"Offre « {titre_mc} » mise à jour."
                            st.rerun()
                        else:
                            st.error(str(res_m), icon=":material/error:")