"""Authentification et contrôle des rôles (Membre 2).

Les pages des autres membres l'utilisent ainsi, en première ligne :
    from auth import require_role
    user = require_role("ETUDIANT")
"""
import bcrypt
import streamlit as st

from db import fetch_all, fetch_one

MSG_ECHEC = "Compte désactivé ou identifiants invalides."  # message volontairement identique (RG17)


def _mot_de_passe_valide(mot_de_passe: str, empreinte: str) -> bool:
    try:
        return bcrypt.checkpw(mot_de_passe.encode("utf-8"), empreinte.encode("utf-8"))
    except (ValueError, AttributeError):
        return False


def _resoudre_profil(id_utilisateur: int):
    """UTILISATEUR n'a pas de colonne role : le profil vient de la sous-table (RG17)."""
    lignes = fetch_all(
        """
        SELECT 'ETUDIANT' AS role FROM ETUDIANT WHERE id_utilisateur = %s
        UNION ALL
        SELECT 'RESPONSABLE' FROM RESPONSABLE WHERE id_utilisateur = %s
        UNION ALL
        SELECT 'ADMINISTRATEUR' FROM ADMINISTRATEUR WHERE id_utilisateur = %s
        """,
        (id_utilisateur,) * 3,
    )
    roles = [l["role"] for l in lignes]
    return roles[0] if len(roles) == 1 else None  # 0 ou 2+ profils = compte incohérent


def authenticate(email: str, mot_de_passe: str):
    """Retourne (user, None) si OK, sinon (None, message d'erreur)."""
    email = (email or "").strip()
    if not email or not mot_de_passe:
        return None, "Veuillez saisir votre email et votre mot de passe."

    # email insensible à la casse : garanti par la collation utf8mb4_0900_ai_ci (RG19)
    u = fetch_one(
        "SELECT id_utilisateur, nom, prenom, email, mot_de_passe_hache, actif "
        "FROM UTILISATEUR WHERE email = %s",
        (email,),
    )
    if not u or not u["actif"] or not _mot_de_passe_valide(mot_de_passe, u["mot_de_passe_hache"]):
        return None, MSG_ECHEC

    role = _resoudre_profil(u["id_utilisateur"])
    if role is None:
        return None, "Profil du compte introuvable. Contactez l'administrateur."

    user = {
        "id_utilisateur": u["id_utilisateur"],
        "nom": u["nom"],
        "prenom": u["prenom"],
        "email": u["email"],
        "role": role,
        "etablissement_nom": None,
    }

    if role == "ETUDIANT":
        e = fetch_one(
            "SELECT e.filiere, e.niveau, e.id_etablissement_origine, et.nom_etablissement "
            "FROM ETUDIANT e JOIN ETABLISSEMENT et ON et.id_etablissement = e.id_etablissement_origine "
            "WHERE e.id_utilisateur = %s",
            (u["id_utilisateur"],),
        )
        user.update(
            filiere=e["filiere"],
            niveau=e["niveau"],
            id_etablissement_origine=e["id_etablissement_origine"],
            etablissement_nom=e["nom_etablissement"],
        )
    elif role == "RESPONSABLE":
        r = fetch_one("SELECT fonction FROM RESPONSABLE WHERE id_utilisateur = %s", (u["id_utilisateur"],))
        p = fetch_one(
            "SELECT p.id_etablissement, et.nom_etablissement "
            "FROM ETABLISSEMENT_PARTENAIRE p JOIN ETABLISSEMENT et ON et.id_etablissement = p.id_etablissement "
            "WHERE p.id_responsable = %s",
            (u["id_utilisateur"],),
        )
        user["fonction"] = r["fonction"]
        user["id_etablissement"] = p["id_etablissement"] if p else None  # None = non affecté (RG11)
        user["etablissement_nom"] = p["nom_etablissement"] if p else None

    return user, None


def require_role(*roles_autorises: str):
    """À appeler en première ligne de chaque page : bloque tout accès non autorisé (RG18)."""
    user = st.session_state.get("user")
    if not user:
        st.warning("Veuillez vous connecter.")
        st.stop()
    if user["role"] not in roles_autorises:
        st.error("Accès refusé : cette page n'est pas accessible avec votre profil.")
        st.stop()
    return user


def logout():
    st.session_state.clear()
    st.rerun()
