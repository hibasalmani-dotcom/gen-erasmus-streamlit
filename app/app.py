"""Point d'entrée : connexion, session et menu selon le profil (Membre 2)."""
import streamlit as st

from auth import authenticate, logout

st.set_page_config(page_title="GEN Erasmus", page_icon="🎓", layout="wide")


def pages_du_profil(role: str):
    """Seules les pages du profil connecté sont enregistrées : les autres sont inaccessibles, même par URL (RG18)."""
    if role == "ETUDIANT":
        return [
            st.Page("pages/etudiant/offres.py", title="Offres de mobilité", icon="🌍"),
            st.Page("pages/etudiant/dossiers.py", title="Mes dossiers", icon="📁"),
        ]
    if role == "RESPONSABLE":
        return [
            st.Page("pages/responsable/candidatures.py", title="Candidatures", icon="📝"),
            st.Page("pages/responsable/mobilites.py", title="Mobilités", icon="✈️"),
        ]
    return [
        st.Page("pages/admin/dashboard.py", title="Tableau de bord", icon="📊"),
        st.Page("pages/admin/etablissements.py", title="Établissements et offres", icon="🏛️"),
        st.Page("pages/admin/utilisateurs.py", title="Comptes et affectations", icon="👥"),
    ]


def page_connexion():
    st.title("🎓 GEN Erasmus")
    st.caption("Prototype académique – données fictives")
    with st.form("connexion"):
        email = st.text_input("Email")
        mot_de_passe = st.text_input("Mot de passe", type="password")
        envoye = st.form_submit_button("Se connecter")
    if envoye:
        try:
            user, erreur = authenticate(email, mot_de_passe)
        except Exception as e:  # base injoignable, etc.
            st.error(f"Connexion à la base impossible : {e}")
            return
        if erreur:
            st.error(erreur)
        else:
            st.session_state["user"] = user
            st.rerun()


user = st.session_state.get("user")

if user is None:
    st.navigation([st.Page(page_connexion, title="Connexion")], position="hidden").run()
else:
    with st.sidebar:
        st.markdown(f"**{user['prenom']} {user['nom']}**")
        st.caption(f"Profil : {user['role'].capitalize()}")
        if user["role"] == "RESPONSABLE" and user.get("id_etablissement") is None:
            st.warning("Aucun établissement partenaire ne vous est affecté.")
        elif user.get("etablissement_nom"):
            st.caption(f"🏛️ {user['etablissement_nom']}")
        if st.button("Se déconnecter", use_container_width=True):
            logout()
    st.navigation(pages_du_profil(user["role"])).run()
