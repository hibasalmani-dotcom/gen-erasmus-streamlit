import html
import bcrypt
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


def section(titre: str, sous_titre: str = "", nom_icone: str = "manage_accounts") -> None:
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


def _initiales(prenom: str | None, nom: str | None) -> str:
    p = (prenom or "").strip()
    n = (nom or "").strip()
    return ((p[:1] + n[:1]) or "GE").upper()


def _exiger_admin() -> dict:
    user = st.session_state.get("user")
    if not user or user.get("role") != "ADMINISTRATEUR":
        st.error("RG18 : accès réservé au profil Administrateur.")
        st.stop()
    return user


def _afficher_flash() -> None:
    msg = st.session_state.pop("util_flash_ok", None)
    if msg:
        st.success(msg, icon=":material/check_circle:")


def _hacher_mot_de_passe(mot_de_passe: str) -> str:
    hashed = bcrypt.hashpw(mot_de_passe.encode("utf-8"), bcrypt.gensalt())
    return hashed.decode("utf-8")


def _charger_comptes() -> list[dict]:
    rows = fetch_all(
        """
        SELECT
            u.id_utilisateur,
            u.prenom,
            u.nom,
            u.email,
            u.actif,
            CASE
                WHEN adm.id_utilisateur IS NOT NULL THEN 'ADMINISTRATEUR'
                WHEN resp.id_utilisateur IS NOT NULL THEN 'RESPONSABLE'
                WHEN stu.id_utilisateur IS NOT NULL THEN 'ETUDIANT'
                ELSE 'INCONNU'
            END AS role_profil,
            stu.filiere,
            stu.niveau,
            eo_nom.nom_etablissement AS etab_origine,
            resp.fonction AS fonction_resp,
            ep_etab.nom_etablissement AS etab_partenaire
        FROM UTILISATEUR u
        LEFT JOIN ADMINISTRATEUR adm ON adm.id_utilisateur = u.id_utilisateur
        LEFT JOIN RESPONSABLE resp ON resp.id_utilisateur = u.id_utilisateur
        LEFT JOIN ETUDIANT stu ON stu.id_utilisateur = u.id_utilisateur
        LEFT JOIN ETABLISSEMENT eo_nom ON eo_nom.id_etablissement = stu.id_etablissement_origine
        LEFT JOIN ETABLISSEMENT_PARTENAIRE ep ON ep.id_responsable = resp.id_utilisateur
        LEFT JOIN ETABLISSEMENT ep_etab ON ep_etab.id_etablissement = ep.id_etablissement
        ORDER BY u.id_utilisateur ASC
        """,
        (),
    ) or []
    return rows


def _charger_ecoles_origine() -> list[dict]:
    rows = fetch_all(
        """
        SELECT et.id_etablissement, et.nom_etablissement, et.ville, et.pays
        FROM ETABLISSEMENT et
        JOIN ETABLISSEMENT_ORIGINE eo ON eo.id_etablissement = et.id_etablissement
        ORDER BY et.nom_etablissement ASC
        """,
        (),
    ) or []
    return rows


def _charger_partenaires_et_affectations() -> list[dict]:
    rows = fetch_all(
        """
        SELECT
            et.id_etablissement,
            et.nom_etablissement,
            et.ville,
            et.pays,
            ep.id_responsable,
            u.prenom AS resp_prenom,
            u.nom AS resp_nom,
            u.actif AS resp_actif,
            r.fonction AS resp_fonction
        FROM ETABLISSEMENT et
        JOIN ETABLISSEMENT_PARTENAIRE ep ON ep.id_etablissement = et.id_etablissement
        LEFT JOIN RESPONSABLE r ON r.id_utilisateur = ep.id_responsable
        LEFT JOIN UTILISATEUR u ON u.id_utilisateur = r.id_utilisateur
        ORDER BY
            CASE WHEN ep.id_responsable IS NULL THEN 0 ELSE 1 END,
            et.nom_etablissement ASC
        """,
        (),
    ) or []
    return rows


def _charger_responsables_actifs() -> list[dict]:
    rows = fetch_all(
        """
        SELECT
            u.id_utilisateur,
            u.prenom,
            u.nom,
            u.email,
            r.fonction
        FROM RESPONSABLE r
        JOIN UTILISATEUR u ON u.id_utilisateur = r.id_utilisateur
        WHERE u.actif = TRUE
        ORDER BY u.nom ASC, u.prenom ASC
        """,
        (),
    ) or []
    return rows


def _creer_compte(
    profil: str,
    prenom: str,
    nom: str,
    email: str,
    mot_de_passe: str,
    filiere: str | None = None,
    niveau: str | None = None,
    id_etab_origine: int | None = None,
    fonction_resp: str | None = None,
) -> tuple[bool, str]:
    p_clean = (prenom or "").strip()
    n_clean = (nom or "").strip()
    e_clean = (email or "").strip().lower()
    mdp = mot_de_passe or ""

    if not p_clean or not n_clean or not e_clean or not mdp:
        return False, "Veuillez remplir le prénom, le nom, l'email et le mot de passe initial."

    if profil == "ETUDIANT" and (not (filiere or "").strip() or not (niveau or "").strip() or not id_etab_origine):
        return False, "Pour un étudiant, la filière, le niveau et l'établissement d'origine sont requis."

    if profil == "RESPONSABLE" and not (fonction_resp or "").strip():
        return False, "Pour un responsable, la fonction est requise."

    mdp_hash = _hacher_mot_de_passe(mdp)

    ok_u, res_u = execute_query(
        """
        INSERT INTO UTILISATEUR (prenom, nom, email, mot_de_passe_hache, actif)
        VALUES (%s, %s, %s, %s, TRUE)
        """,
        (p_clean, n_clean, e_clean, mdp_hash),
    )
    if not ok_u:
        return False, str(res_u)

    if not isinstance(res_u, int) or res_u <= 0:
        return False, "Impossible de récupérer l'identifiant du compte créé."

    uid = res_u

    if profil == "ETUDIANT":
        ok_p, res_p = execute_query(
            """
            INSERT INTO ETUDIANT (id_utilisateur, filiere, niveau, id_etablissement_origine)
            VALUES (%s, %s, %s, %s)
            """,
            (uid, (filiere or "").strip(), (niveau or "").strip(), int(id_etab_origine)),
        )
    elif profil == "RESPONSABLE":
        ok_p, res_p = execute_query(
            """
            INSERT INTO RESPONSABLE (id_utilisateur, fonction)
            VALUES (%s, %s)
            """,
            (uid, (fonction_resp or "").strip()),
        )
    else:
        ok_p, res_p = execute_query(
            """
            INSERT INTO ADMINISTRATEUR (id_utilisateur)
            VALUES (%s)
            """,
            (uid,),
        )

    if not ok_p:
        return False, str(res_p)

    return True, f"Compte de {p_clean} {n_clean} créé."


_exiger_admin()

entete(
    "Utilisateurs et affectations",
    "Créez les comptes, activez-les ou désactivez-les sans jamais les supprimer, et affectez un responsable actif à chaque établissement partenaire.",
    contexte="Programme GEN Erasmus",
    nom_icone="manage_accounts",
)

_afficher_flash()

onglet_comptes, onglet_creer, onglet_affectations = st.tabs(
    ["Comptes", "Créer un compte", "Affectations"]
)

with onglet_comptes:
    comptes = _charger_comptes()

    with st.container(key="ge_panneau_filtres_comptes"):
        c_rech, c_prof, c_etat = st.columns([2, 1.5, 1.2], gap="medium")
        with c_rech:
            rech_compte = st.text_input(
                "Rechercher",
                placeholder="Nom ou email",
                icon=":material/search:",
                key="util_recherche",
            )
        with c_prof:
            filtre_profil = st.segmented_control(
                "Profil",
                options=["Tous", "Étudiant", "Responsable", "Administrateur"],
                default="Tous",
                key="util_filtre_profil",
            )
        with c_etat:
            filtre_etat = st.segmented_control(
                "État",
                options=["Tous", "Actifs", "Désactivés"],
                default="Tous",
                key="util_filtre_etat",
            )

    q_c = (rech_compte or "").strip().lower()
    prof_sel = filtre_profil or "Tous"
    etat_sel = filtre_etat or "Tous"

    role_map = {
        "Étudiant": "ETUDIANT",
        "Responsable": "RESPONSABLE",
        "Administrateur": "ADMINISTRATEUR",
    }
    role_libelle = {
        "ETUDIANT": "Étudiant",
        "RESPONSABLE": "Responsable de mobilité",
        "ADMINISTRATEUR": "Administrateur",
        "INCONNU": "Non défini",
    }

    comptes_filtres = []
    for row in comptes:
        r_code = row.get("role_profil")
        actif_bool = bool(row.get("actif"))
        if prof_sel != "Tous" and r_code != role_map.get(prof_sel):
            continue
        if etat_sel == "Actifs" and not actif_bool:
            continue
        if etat_sel == "Désactivés" and actif_bool:
            continue
        texte = f"{row.get('prenom', '')} {row.get('nom', '')} {row.get('email', '')}".lower()
        if q_c and q_c not in texte:
            continue
        comptes_filtres.append(row)

    section("Comptes enregistrés", f"{len(comptes_filtres)} compte(s) affiché(s)", "group")

    if not comptes_filtres:
        st.html(
            '<div class="ge-vide">'
            f'{icone("group")}'
            "<div><strong>Aucun compte trouvé</strong>"
            "<span>Ajustez vos filtres de recherche ou créez un nouveau compte.</span></div></div>"
        )
    else:
        lignes_comptes = []
        for c in comptes_filtres:
            nom_complet = f"{c.get('prenom', '')} {c.get('nom', '')}".strip()
            init = _initiales(c.get("prenom"), c.get("nom"))
            r_code = c.get("role_profil")
            if r_code == "ETUDIANT":
                ratt = c.get("etab_origine") or "Établissement d'origine non précisé"
                sub_ratt = " / ".join(x for x in [c.get("filiere"), c.get("niveau")] if x)
            elif r_code == "RESPONSABLE":
                ratt = c.get("etab_partenaire") or "Non affecté"
                sub_ratt = c.get("fonction_resp") or ""
            else:
                ratt = "Programme GEN Erasmus"
                sub_ratt = ""

            actif_bool = bool(c.get("actif"))
            etat_badge = badge("Actif", "succes") if actif_bool else badge("Désactivé", "complete")

            lignes_comptes.append(
                "<tr>"
                f'<td><div style="display:flex;align-items:center;gap:10px;">'
                f'<span class="ge-avatar">{e(init)}</span>'
                f'<div><div class="ge-cellule_principal">{e(nom_complet)}</div>'
                f'<div class="ge-cellule_secondaire">{e(c.get("email"))}</div></div></div></td>'
                f'<td>{e(role_libelle.get(r_code, "Non défini"))}</td>'
                f'<td><div class="ge-cellule_principal">{e(ratt)}</div>'
                f'<div class="ge-cellule_secondaire">{e(sub_ratt)}</div></td>'
                f"<td>{etat_badge}</td>"
                "</tr>"
            )

        st.html(
            '<div class="ge-table-cadre"><table class="ge-table">'
            "<thead><tr>"
            "<th>Compte</th><th>Profil</th><th>Rattachement</th><th>État</th>"
            "</tr></thead>"
            f'<tbody>{"".join(lignes_comptes)}</tbody>'
            "</table></div>"
        )

        st.space("medium")

        with st.container(key="ge_carte_statut_compte"):
            section(
                "Activer ou désactiver un compte",
                "Mise à jour de UTILISATEUR.actif sans suppression ni changement de profil (RG17)",
                nom_icone="toggle_on",
            )
            options_comptes = {
                f"{c['prenom']} {c['nom']} ({c['email']}) — {'Actif' if c['actif'] else 'Désactivé'}": c
                for c in comptes
            }
            cle_c = st.selectbox(
                "Sélectionner un compte",
                options=list(options_comptes.keys()),
                key="util_select_statut",
            )
            c_choisi = options_comptes[cle_c]
            est_actif = bool(c_choisi.get("actif"))
            nouvel_etat = False if est_actif else True
            libelle_btn = "Désactiver le compte" if est_actif else "Réactiver le compte"
            icone_btn = ":material/block:" if est_actif else ":material/check_circle:"

            if st.button(
                libelle_btn,
                type="secondary" if est_actif else "primary",
                icon=icone_btn,
                key=f"util_btn_etat_{c_choisi['id_utilisateur']}",
            ):
                ok_e, res_e = execute_query(
                    "UPDATE UTILISATEUR SET actif = %s WHERE id_utilisateur = %s",
                    (nouvel_etat, int(c_choisi["id_utilisateur"])),
                )
                if ok_e:
                    nom_c = f"{c_choisi['prenom']} {c_choisi['nom']}".strip()
                    if nouvel_etat:
                        st.session_state["util_flash_ok"] = f"Compte de {nom_c} réactivé."
                    else:
                        st.session_state["util_flash_ok"] = f"Compte de {nom_c} désactivé."
                    st.rerun()
                else:
                    st.error(str(res_e), icon=":material/error:")

with onglet_creer:
    ecoles_origine = _charger_ecoles_origine()

    with st.container(key="ge_carte_creer_compte"):
        section(
            "Nouveau compte",
            "Insertion dans UTILISATEUR (mot de passe haché bcrypt) puis dans une sous-table unique (RG17, RG19)",
            nom_icone="person_add",
        )

        profil_choisi = st.segmented_control(
            "Profil du compte",
            options=["ETUDIANT", "RESPONSABLE", "ADMINISTRATEUR"],
            format_func=lambda x: {
                "ETUDIANT": "Étudiant",
                "RESPONSABLE": "Responsable",
                "ADMINISTRATEUR": "Administrateur",
            }[x],
            default="ETUDIANT",
            key="util_create_profil",
        ) or "ETUDIANT"

        with st.form("util_form_creation"):
            f_prenom, f_nom = st.columns(2, gap="medium")
            with f_prenom:
                prenom_in = st.text_input("Prénom", key="util_add_prenom")
            with f_nom:
                nom_in = st.text_input("Nom", key="util_add_nom")

            f_email, f_mdp = st.columns(2, gap="medium")
            with f_email:
                email_in = st.text_input("Email", icon=":material/mail:", key="util_add_email")
            with f_mdp:
                mdp_in = st.text_input(
                    "Mot de passe initial",
                    type="password",
                    icon=":material/lock:",
                    key="util_add_mdp",
                )

            filiere_in = None
            niveau_in = None
            id_etab_orig_in = None
            fonction_in = None

            if profil_choisi == "ETUDIANT":
                e1, e2 = st.columns(2, gap="medium")
                with e1:
                    filiere_in = st.text_input("Filière", key="util_add_filiere")
                with e2:
                    niveau_in = st.selectbox(
                        "Niveau",
                        options=["1ère année", "2e année", "3e année", "4e année", "5e année"],
                        key="util_add_niveau",
                    )

                if ecoles_origine:
                    map_orig = {
                        f"{eo['nom_etablissement']} ({eo['ville']})": eo["id_etablissement"]
                        for eo in ecoles_origine
                    }
                    orig_lbl = st.selectbox(
                        "Établissement d'origine",
                        options=list(map_orig.keys()),
                        key="util_add_origine",
                    )
                    id_etab_orig_in = map_orig[orig_lbl]
                else:
                    st.warning(
                        "Aucun établissement d'origine enregistré. Ajoutez-en un dans l'onglet Établissements.",
                        icon=":material/warning:",
                    )

            elif profil_choisi == "RESPONSABLE":
                fonction_in = st.text_input(
                    "Fonction",
                    placeholder="Ex. : Coordinateur des mobilités entrantes",
                    key="util_add_fonction",
                )
                st.caption(
                    "Un responsable est créé sans partenaire : l'affectation s'effectue dans l'onglet Affectations."
                )

            soumis_creer = st.form_submit_button(
                "Créer le compte",
                type="primary",
                icon=":material/person_add:",
                width="stretch",
            )

        if soumis_creer:
            ok_c, res_c = _creer_compte(
                profil=profil_choisi,
                prenom=prenom_in,
                nom=nom_in,
                email=email_in,
                mot_de_passe=mdp_in,
                filiere=filiere_in,
                niveau=niveau_in,
                id_etab_origine=id_etab_orig_in,
                fonction_resp=fonction_in,
            )
            if ok_c:
                st.session_state["util_flash_ok"] = res_c
                st.rerun()
            else:
                st.error(res_c, icon=":material/error:")

with onglet_affectations:
    partenaires_aff = _charger_partenaires_et_affectations()
    resp_actifs = _charger_responsables_actifs()

    nb_part = len(partenaires_aff)
    nb_sans_resp = sum(1 for p in partenaires_aff if not p.get("id_responsable"))

    section(
        "Affectation des responsables aux établissements partenaires",
        f"{nb_part} partenaire(s), {nb_sans_resp} sans responsable — un responsable actif gère au plus un partenaire (RG11)",
        nom_icone="assignment_ind",
    )

    if not partenaires_aff:
        st.html(
            '<div class="ge-vide">'
            f'{icone("apartment")}'
            "<div><strong>Aucun établissement partenaire</strong>"
            "<span>Ajoutez un établissement de type Partenaire dans l'onglet Établissements.</span></div></div>"
        )
    else:
        options_resp_actifs = {
            f"{r['prenom']} {r['nom']} ({r['email']})": int(r["id_utilisateur"])
            for r in resp_actifs
        }

        for p in partenaires_aff:
            id_part = int(p["id_etablissement"])
            has_resp = p.get("id_responsable") is not None
            carte_key = "ge_carte_alerte_aff_" + str(id_part) if not has_resp else "ge_carte_aff_" + str(id_part)

            with st.container(key=carte_key):
                p_init = _initiales(p.get("nom_etablissement"), p.get("ville"))
                st.html(
                    '<div class="ge-partenaire_haut">'
                    f'<span class="ge-avatar">{e(p_init)}</span>'
                    "<div>"
                    f'<div class="ge-partenaire_nom">{e(p.get("nom_etablissement"))}</div>'
                    f'<div class="ge-partenaire_lieu">{e(p.get("ville"))}, {e(p.get("pays"))}</div>'
                    "</div></div>"
                )

                if has_resp:
                    r_nom = f"{p.get('resp_prenom', '')} {p.get('resp_nom', '')}".strip()
                    r_init = _initiales(p.get("resp_prenom"), p.get("resp_nom"))
                    r_fonc = p.get("resp_fonction") or "Responsable de mobilité"
                    etat_r = badge("Actif", "succes") if p.get("resp_actif") else badge("Désactivé", "complete")
                    st.html(
                        '<div class="ge-responsable">'
                        f'<span class="ge-avatar">{e(r_init)}</span>'
                        f'<div style="flex:1;"><b>{e(r_nom)}</b><div>{e(r_fonc)}</div></div>'
                        f"{etat_r}</div>"
                    )
                else:
                    st.html(
                        '<div class="ge-note">'
                        f'{icone("warning")}'
                        "<span>Aucun responsable affecté : les candidatures de ce partenaire ne peuvent pas être traitées.</span>"
                        "</div>"
                    )

                if options_resp_actifs:
                    sel_resp_lbl = st.selectbox(
                        "Responsable actif",
                        options=list(options_resp_actifs.keys()),
                        key=f"util_sel_resp_{id_part}",
                    )
                    btn_aff, btn_lib = st.columns([1.4, 1], gap="medium")
                    with btn_aff:
                        lbl_aff = "Changer" if has_resp else "Affecter"
                        ico_aff = ":material/swap_horiz:" if has_resp else ":material/person_add:"
                        if st.button(
                            lbl_aff,
                            type="primary",
                            icon=ico_aff,
                            width="stretch",
                            key=f"util_btn_aff_{id_part}",
                        ):
                            id_r = options_resp_actifs[sel_resp_lbl]
                            ok_a, res_a = execute_query(
                                """
                                UPDATE ETABLISSEMENT_PARTENAIRE
                                SET id_responsable = %s
                                WHERE id_etablissement = %s
                                """,
                                (id_r, id_part),
                            )
                            if ok_a:
                                st.session_state["util_flash_ok"] = (
                                    f"{sel_resp_lbl.split(' (')[0]} est affecté(e) à {p['nom_etablissement']}."
                                )
                                st.rerun()
                            else:
                                st.error(str(res_a), icon=":material/error:")
                    with btn_lib:
                        if has_resp and st.button(
                            "Libérer",
                            type="secondary",
                            icon=":material/person_remove:",
                            width="stretch",
                            key=f"util_btn_lib_{id_part}",
                        ):
                            ok_l, res_l = execute_query(
                                """
                                UPDATE ETABLISSEMENT_PARTENAIRE
                                SET id_responsable = NULL
                                WHERE id_etablissement = %s
                                """,
                                (id_part,),
                            )
                            if ok_l:
                                st.session_state["util_flash_ok"] = (
                                    f"Responsable libéré pour {p['nom_etablissement']}."
                                )
                                st.rerun()
                            else:
                                st.error(str(res_l), icon=":material/error:")
                else:
                    st.caption("Aucun responsable actif disponible pour affectation.")