import bcrypt
import pandas as pd
import streamlit as st

from db import execute_query, fetch_all

st.title("👥 Comptes Utilisateurs & Affectations")

# Sécurité : vérifier que l'utilisateur connecté est bien ADMINISTRATEUR (RG18)
user = st.session_state.get("user")
if not user or user.get("role") != "ADMINISTRATEUR":
    st.error("Accès réservé aux administrateurs.")
    st.stop()


def hacher_mot_de_passe(mot_de_passe: str) -> str:
    sel = bcrypt.gensalt()
    return bcrypt.hashpw(mot_de_passe.encode("utf-8"), sel).decode("utf-8")


def charger_utilisateurs() -> list[dict]:
    return fetch_all(
        """
        SELECT
            u.id_utilisateur,
            u.nom,
            u.prenom,
            u.email,
            u.actif,
            CASE
                WHEN e.id_utilisateur IS NOT NULL THEN 'ETUDIANT'
                WHEN r.id_utilisateur IS NOT NULL THEN 'RESPONSABLE'
                WHEN a.id_utilisateur IS NOT NULL THEN 'ADMINISTRATEUR'
                ELSE 'NON_DEFINI'
            END AS role,
            e.filiere,
            e.niveau,
            e.id_etablissement_origine,
            r.fonction,
            ep.id_etablissement AS id_etablissement_partenaire_gere
        FROM UTILISATEUR u
        LEFT JOIN ETUDIANT e ON e.id_utilisateur = u.id_utilisateur
        LEFT JOIN RESPONSABLE r ON r.id_utilisateur = u.id_utilisateur
        LEFT JOIN ADMINISTRATEUR a ON a.id_utilisateur = u.id_utilisateur
        LEFT JOIN ETABLISSEMENT_PARTENAIRE ep ON ep.id_responsable = r.id_utilisateur
        ORDER BY u.id_utilisateur DESC
        """
    )


def charger_etablissements_origine() -> list[dict]:
    return fetch_all(
        """
        SELECT
            eo.id_etablissement,
            e.nom_etablissement,
            e.ville,
            e.pays
        FROM ETABLISSEMENT_ORIGINE eo
        JOIN ETABLISSEMENT e ON e.id_etablissement = eo.id_etablissement
        ORDER BY e.nom_etablissement
        """
    )


def charger_responsables_actifs() -> list[dict]:
    return fetch_all(
        """
        SELECT
            r.id_utilisateur,
            u.nom,
            u.prenom,
            u.email,
            r.fonction,
            u.actif
        FROM RESPONSABLE r
        JOIN UTILISATEUR u ON u.id_utilisateur = r.id_utilisateur
        WHERE u.actif = TRUE
        ORDER BY u.nom, u.prenom
        """
    )


def charger_partenaires_avec_responsable() -> list[dict]:
    return fetch_all(
        """
        SELECT
            ep.id_etablissement,
            e.nom_etablissement,
            e.ville,
            e.pays,
            ep.id_responsable,
            u.nom AS resp_nom,
            u.prenom AS resp_prenom,
            r.fonction AS resp_fonction
        FROM ETABLISSEMENT_PARTENAIRE ep
        JOIN ETABLISSEMENT e ON e.id_etablissement = ep.id_etablissement
        LEFT JOIN UTILISATEUR u ON u.id_utilisateur = ep.id_responsable
        LEFT JOIN RESPONSABLE r ON r.id_utilisateur = ep.id_responsable
        ORDER BY e.nom_etablissement
        """
    )


# ============================================================================
# SECTION 1 : LISTE & CRÉATION DE COMPTES (RG17, RG19)
# ============================================================================
st.header("1. Comptes utilisateurs")

utilisateurs = charger_utilisateurs()
if utilisateurs:
    df_users = pd.DataFrame(utilisateurs)
    df_users["actif"] = df_users["actif"].map({1: "Actif (1)", 0: "Désactivé (0)", True: "Actif (1)", False: "Désactivé (0)"})
    st.dataframe(df_users, use_container_width=True)
else:
    st.info("Aucun utilisateur enregistré pour le moment.")

etabs_origine = charger_etablissements_origine()
options_origine = {
    f"{eo['nom_etablissement']} ({eo['ville']}, {eo['pays']})": eo["id_etablissement"]
    for eo in etabs_origine
}

st.subheader("Créer un compte")
profil_choisi = st.selectbox(
    "Profil du compte (fixé à la création - RG17)",
    ["ETUDIANT", "RESPONSABLE", "ADMINISTRATEUR"],
)

with st.form("form_creer_utilisateur"):
    c1, c2 = st.columns(2)
    with c1:
        nom = st.text_input("Nom *")
        email = st.text_input("Email *")
    with c2:
        prenom = st.text_input("Prénom *")
        mot_de_passe = st.text_input("Mot de passe *", type="password")

    filiere = ""
    niveau = ""
    id_etab_origine = None
    fonction = ""

    if profil_choisi == "ETUDIANT":
        if not options_origine:
            st.warning("Aucun établissement ORIGINE disponible. Créez-en un d'abord dans la page Établissements.")
        else:
            origine_label = st.selectbox("Établissement d'origine *", list(options_origine.keys()))
            id_etab_origine = options_origine[origine_label]
        filiere = st.text_input("Filière *")
        niveau = st.text_input("Niveau *")
    elif profil_choisi == "RESPONSABLE":
        fonction = st.text_input("Fonction *")

    submit_user = st.form_submit_button("Créer le compte")

if submit_user:
    if not nom.strip() or not prenom.strip() or not email.strip() or not mot_de_passe:
        st.error("Veuillez renseigner le nom, le prénom, l'email et le mot de passe.")
    elif profil_choisi == "ETUDIANT" and (id_etab_origine is None or not filiere.strip() or not niveau.strip()):
        st.error("Pour un étudiant, l'établissement d'origine, la filière et le niveau sont obligatoires.")
    elif profil_choisi == "RESPONSABLE" and not fonction.strip():
        st.error("Pour un responsable, la fonction est obligatoire.")
    else:
        mdp_hache = hacher_mot_de_passe(mot_de_passe)
        ok_u, res_u = execute_query(
            """
            INSERT INTO UTILISATEUR (nom, prenom, email, mot_de_passe_hache, actif)
            VALUES (%s, %s, %s, %s, TRUE)
            """,
            (nom.strip(), prenom.strip(), email.strip().lower(), mdp_hache),
        )
        if not ok_u:
            st.error(f"Erreur création compte : {res_u}")
        else:
            new_id = int(res_u)
            if profil_choisi == "ETUDIANT":
                ok_p, res_p = execute_query(
                    """
                    INSERT INTO ETUDIANT (id_utilisateur, filiere, niveau, id_etablissement_origine)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (new_id, filiere.strip(), niveau.strip(), id_etab_origine),
                )
            elif profil_choisi == "RESPONSABLE":
                ok_p, res_p = execute_query(
                    """
                    INSERT INTO RESPONSABLE (id_utilisateur, fonction)
                    VALUES (%s, %s)
                    """,
                    (new_id, fonction.strip()),
                )
            else:
                ok_p, res_p = execute_query(
                    """
                    INSERT INTO ADMINISTRATEUR (id_utilisateur)
                    VALUES (%s)
                    """,
                    (new_id,),
                )

            if not ok_p:
                st.error(f"Compte créé mais insertion du profil {profil_choisi} refusée : {res_p}")
            else:
                st.success(f"Compte {profil_choisi} créé pour {prenom.strip()} {nom.strip()}.")
                st.rerun()

st.divider()

# ============================================================================
# SECTION 2 : ACTIVATION / DÉSACTIVATION DE COMPTE (RG17 - JAMAIS SUPPRIMÉ)
# ============================================================================
st.header("2. Activer ou désactiver un compte (RG17)")

if utilisateurs:
    options_users = {
        f"#{u['id_utilisateur']} — {u['prenom']} {u['nom']} ({u['email']})": u
        for u in utilisateurs
    }
    user_sel_label = st.selectbox("Sélectionner un compte", list(options_users.keys()))
    user_sel = options_users[user_sel_label]
    est_actif_actuel = bool(user_sel["actif"])

    nouvel_etat = st.radio(
        "État du compte (aucune suppression physique de compte)",
        options=[True, False],
        index=0 if est_actif_actuel else 1,
        format_func=lambda x: "Actif (1)" if x else "Désactivé (0)",
    )

    if st.button("Mettre à jour l'état du compte"):
        ok_etat, res_etat = execute_query(
            "UPDATE UTILISATEUR SET actif = %s WHERE id_utilisateur = %s",
            (bool(nouvel_etat), user_sel["id_utilisateur"]),
        )
        if not ok_etat:
            st.error(f"Erreur mise à jour état : {res_etat}")
        else:
            st.success("État du compte mis à jour avec succès.")
            st.rerun()

st.divider()

# ============================================================================
# SECTION 3 : AFFECTATION DES RESPONSABLES AUX PARTENAIRES (RG11)
# ============================================================================
st.header("3. Affectation des responsables aux établissements partenaires (RG11)")

partenaires_liste = charger_partenaires_avec_responsable()
responsables_actifs = charger_responsables_actifs()

if not partenaires_liste:
    st.info("Aucun établissement partenaire disponible pour l'affectation.")
else:
    df_part = pd.DataFrame(partenaires_liste)
    st.dataframe(df_part, use_container_width=True)

    options_part = {
        f"#{p['id_etablissement']} — {p['nom_etablissement']} ({p['ville']}, {p['pays']})": p
        for p in partenaires_liste
    }
    part_sel_label = st.selectbox("Choisir un établissement partenaire", list(options_part.keys()))
    part_sel = options_part[part_sel_label]

    # Option None = libérer l'affectation (NULL)
    options_resp = {None: "— Aucun responsable affecté (libérer) —"}
    for r in responsables_actifs:
        options_resp[r["id_utilisateur"]] = (
            f"#{r['id_utilisateur']} — {r['prenom']} {r['nom']} ({r['fonction']})"
        )

    resp_ids = list(options_resp.keys())
    resp_actuel = part_sel["id_responsable"]
    default_idx = resp_ids.index(resp_actuel) if resp_actuel in resp_ids else 0

    nouveau_resp_id = st.selectbox(
        "Responsable actif affecté à ce partenaire (au plus 1 par partenaire)",
        options=resp_ids,
        index=default_idx,
        format_func=lambda rid: options_resp[rid],
    )

    if st.button("Enregistrer l'affectation"):
        ok_aff, res_aff = execute_query(
            """
            UPDATE ETABLISSEMENT_PARTENAIRE
            SET id_responsable = %s
            WHERE id_etablissement = %s
            """,
            (nouveau_resp_id, part_sel["id_etablissement"]),
        )
        if not ok_aff:
            st.error(f"Erreur d'affectation : {res_aff}")
        else:
            st.success("Affectation du responsable mise à jour avec succès.")
            st.rerun()