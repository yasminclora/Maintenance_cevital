import streamlit as st
from login import render_login
from components.prediction import render_prediction
from components.historique import render_historique
from components.ordres_travail import render_ot
from components.etat_machine import render_etat_machine
from components.parametres import render_parametres
from components.planning import render_planning 
from auth import render_gestion_utilisateurs 
from components.profil import render_profil 

# --- 1. CONFIGURATION ---
st.set_page_config(page_title="Cevital - Maintenance Industrielle", layout="wide")

# --- 2. FONCTIONS UTILITAIRES ---

def get_avatar_url(role):
    """Retourne l'URL de l'image de profil selon le rôle."""
    avatars = {
        "Admin": "https://cdn-icons-png.flaticon.com/512/219/219983.png",
        "Chef Maintenance": "https://cdn-icons-png.flaticon.com/512/1063/1063376.png",
        "Chef Equipe": "https://cdn-icons-png.flaticon.com/512/912/912318.png",
        "Methodiste": "https://cdn-icons-png.flaticon.com/512/6009/6009030.png",
        "Technicien": "https://cdn-icons-png.flaticon.com/512/3048/3048127.png"
    }
    return avatars.get(role, "https://cdn-icons-png.flaticon.com/512/149/149071.png")

def apply_custom_style():
    """Applique le style Glassmorphism à l'application."""
    st.markdown("""
        <style>
        .stApp {
            background: linear-gradient(135deg, rgba(227, 242, 253, 0.85), rgba(187, 222, 251, 0.85)), 
                        url("https://www.cevital.com/wp-content/uploads/2018/03/Slider_Cevital_01.jpg");
            background-size: cover; background-attachment: fixed;
        }
        .stForm, div[data-testid="stExpander"], .stDataFrame {
            background: rgba(255, 255, 255, 0.6) !important;
            backdrop-filter: blur(12px); border-radius: 15px !important;
            border: 1px solid rgba(255, 255, 255, 0.4) !important;
        }
        div.stButton > button {
            background: linear-gradient(45deg, #2196f3, #00bcd4) !important;
            color: white !important; font-weight: 600 !important;
            border: none !important;
        }
        </style>
    """, unsafe_allow_html=True)

# --- 3. INITIALISATION DU SESSION STATE ---
keys = {
    "connected": False,
    "user_id": None,
    "role": None,
    "user_prenom": "Utilisateur",
    "user_nom": "",
    "data": None
}
for key, value in keys.items():
    if key not in st.session_state:
        st.session_state[key] = value

# --- 4. LOGIQUE D'ACCÈS ---

if not st.session_state['connected']:
    render_login()
else:
    # L'utilisateur est connecté, on applique le style et on prépare les variables
    apply_custom_style()
    role_actuel = st.session_state.get('role', 'Technicien') 
    
 # --- SIDEBAR ---
    with st.sidebar:
        # On crée deux colonnes pour le Logo et le Texte
        col_logo, col_txt = st.columns([1, 2])
        
        with col_logo:
            st.image("https://www.cevital.com/wp-content/uploads/2017/09/logo-cevital.png", width=60)
        
        with col_txt:
            # On utilise du HTML pour aligner verticalement le texte
            st.markdown("<h2 style='margin:0; padding-top:10px; color:#0d47a1;'>Cevital</h2>", unsafe_allow_html=True)
        
        st.divider()
        
        # SECTION PROFIL AVEC AVATAR DYNAMIQUE
        col_av, col_info = st.columns([1, 3])
        with col_av:
            st.image(get_avatar_url(role_actuel), width=50)
        with col_info:
            st.markdown(f"**{st.session_state['user_prenom']} {st.session_state['user_nom']}**")
            st.caption(f"Rôle : {role_actuel}")
        
        st.divider()
        
        # Bouton de déconnexion
        if st.button("🚪 Se déconnecter", use_container_width=True):
            for key in list(st.session_state.keys()): 
                del st.session_state[key]
            st.rerun()


    # --- CONTENU PRINCIPAL ---
    st.title("🛠️ Plateforme Maintenance Cevital")

    # Définition des onglets selon le rôle
    if role_actuel == "Admin":
        onglets = ["👥 Gestion Utilisateurs", "🔮 Prédiction", "📜 Historique", "📝 Liste des OT", "📉 État de machine", "📅 Planning", "⚙️ Paramètres", "👤 Mon Profil"]
    elif role_actuel == "Methodiste":
        onglets = ["🔮 Prédiction", "📜 Historique", "📝 Liste des OT", "📉 État de machine", "⚙️ Paramètres", "👤 Mon Profil"]
    elif role_actuel == "Chef Equipe":
        onglets = ["📜 Historique", "📝 Liste des OT", "📉 État de machine", "📅 Planning", "👤 Mon Profil"]
    else:
        onglets = ["📜 Historique", "📝 Liste des OT", "📉 État de machine", "👤 Mon Profil"]

    choix = st.segmented_control(label="Menu Navigation", options=onglets, default=onglets[0], label_visibility="collapsed")
    st.divider()

    # Routage vers les composants
    if choix == "👥 Gestion Utilisateurs": render_gestion_utilisateurs()
    elif choix == "🔮 Prédiction": render_prediction()
    elif choix == "📜 Historique": render_historique()
    elif choix == "📝 Liste des OT": render_ot()
    elif choix == "📉 État de machine": render_etat_machine()
    elif choix == "📅 Planning": render_planning()
    elif choix == "⚙️ Paramètres": render_parametres()
    elif choix == "👤 Mon Profil": render_profil()