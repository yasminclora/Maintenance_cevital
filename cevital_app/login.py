import streamlit as st
import sqlite3

# --- FONCTION TECHNIQUE ---
def get_connection():
    """Établit la connexion à la base de données SQLite."""
    return sqlite3.connect('maintenance_cevital.db')

def verify_credentials(identifiant, password):
    """Vérifie si l'utilisateur existe dans la base de données."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        # On récupère les infos essentielles de l'utilisateur
        cursor.execute('''
            SELECT id_user, nom, prenom, role 
            FROM utilisateur 
            WHERE identifiant = ? AND mot_de_passe = ?
        ''', (identifiant, password))
        user = cursor.fetchone()
        conn.close()
        return user
    except sqlite3.OperationalError:
        st.error("❌ Erreur : La table 'utilisateur' n'existe pas. Lancez 'database.py' d'abord.")
        return None

# --- INTERFACE DE CONNEXION ---
def render_login():
    # Centrage visuel du formulaire
    empty_l, col_form, empty_r = st.columns([1, 2, 1])

    with col_form:
        st.markdown("---")
        st.title("🔐 Connexion")
        st.write("Plateforme de Maintenance Industrielle")

        # Formulaire de saisie
        with st.container(border=True):
            identifiant = st.text_input("Identifiant", placeholder="Ex: 2026-001")
            password = st.text_input("Mot de passe", type="password", placeholder="••••••••")
            
            submit_button = st.button("Se connecter", use_container_width=True)

            if submit_button:
                if identifiant and password:
                    user_data = verify_credentials(identifiant, password)
                    
                    if user_data:
                        # Sauvegarde des informations dans la session
                        st.session_state['connected'] = True
                        st.session_state['user_id'] = user_data[0]
                        st.session_state['user_nom'] = user_data[1]
                        st.session_state['user_prenom'] = user_data[2]
                        st.session_state['role'] = user_data[3]
                        
                        st.success(f"✅ Bienvenue, {user_data[2]} !")
                        st.rerun() # Recharge app.py pour afficher les onglets
                    else:
                        st.error("❌ Identifiant ou mot de passe incorrect.")
                else:
                    st.warning("⚠️ Veuillez remplir tous les champs.")
        
        st.markdown("---")
        st.caption("© 2026 Cevital - Direction Maintenance")