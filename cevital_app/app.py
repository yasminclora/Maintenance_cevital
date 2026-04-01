import streamlit as st
from login import render_login
from components.prediction import render_prediction
from components.historique import render_historique
from components.ordres_travail import render_ot
from components.etat_machine import render_etat_machine
from components.parametres import render_parametres
from components.planning import render_planning 


# Import de ton nouveau fichier de gestion
from auth import render_gestion_utilisateurs 

# --- 1. CONFIGURATION ---
st.set_page_config(page_title="Cevital - Maintenance Industrielle", layout="wide")

# --- 2. INITIALISATION DU SESSION STATE ---
if "connected" not in st.session_state:
    st.session_state["connected"] = False
if "role" not in st.session_state:
    st.session_state["role"] = None
if "data" not in st.session_state:
    st.session_state["data"] = None 
if "user_prenom" not in st.session_state:
    st.session_state["user_prenom"] = "Utilisateur"

# --- 3. LOGIQUE D'ACCÈS ---
if not st.session_state['connected']:
    render_login()
else:
    # --- INTERFACE PRINCIPALE ---
    role_actuel = st.session_state.get('role', 'Technicien') 
    
    # Sidebar
    st.sidebar.title(f"👤 {st.session_state.get('user_prenom')}")
    st.sidebar.write(f"Rôle : **{role_actuel}**")
    if st.sidebar.button("Se déconnecter"):
        st.session_state['connected'] = False
        st.rerun()

    st.title(f"🛠️ Plateforme Maintenance Cevital")

    # --- 4. DÉFINITION DES DROITS D'ACCÈS ---
    onglets_disponibles = []

    # LOGIQUE ADMIN : Accès total + Gestion Utilisateurs
    if role_actuel == "Admin":
        onglets_disponibles = [
            "👥 Gestion Utilisateurs", 
            "🔮 Prédiction & Diagnostic", 
            "📜 Historique des Pannes", 
            "📝 Liste des OT", 
            "📉 État de machine", 
            "📅 Planning Équipes",
            "⚙️ Paramètres"
        ]
    
    elif role_actuel == "Methodiste":
        onglets_disponibles = ["🔮 Prédiction & Diagnostic", "📜 Historique des Pannes", "📝 Liste des OT", "📉 État de machine", "⚙️ Paramètres"]
    
    elif role_actuel == "Chef Equipe":
        onglets_disponibles = ["📜 Historique des Pannes", "📝 Liste des OT", "📉 État de machine", "📅 Planning Équipes"]
    
    elif role_actuel in ["Technicien", "Chef Maintenance"]:
        onglets_disponibles = ["📜 Historique des Pannes", "📝 Liste des OT", "📉 État de machine"]

    # Barre de navigation
    choix = st.segmented_control(
        "Navigation principale",
        options=onglets_disponibles,
        default=onglets_disponibles[0]
    )

    st.divider()

    # --- 5. ROUTAGE CONDITIONNEL ---
    if choix == "👥 Gestion Utilisateurs":
        render_gestion_utilisateurs() # Appel du code de auth.py

    elif choix == "🔮 Prédiction & Diagnostic":
        render_prediction()

    elif choix == "📜 Historique des Pannes":
        render_historique()

    elif choix == "📝 Liste des OT":
        render_ot()

    elif choix == "📉 État de machine":
        render_etat_machine()

    elif choix == "📅 Planning Équipes":
        render_planning()

    elif choix == "⚙️ Paramètres":
        render_parametres()