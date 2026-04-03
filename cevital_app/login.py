import streamlit as st
import sqlite3

def get_connection():
    return sqlite3.connect('maintenance_cevital.db')

def verify_credentials(identifiant, password):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        # On récupère l'identifiant texte pour la session
        cursor.execute('''
            SELECT identifiant, nom, prenom, role 
            FROM utilisateur 
            WHERE identifiant = ? AND mot_de_passe = ?
        ''', (identifiant, password))
        user = cursor.fetchone()
        conn.close()
        return user
    except:
        return None

def render_login():
    _, col_form, _ = st.columns([1, 2, 1])
    with col_form:
        st.title("🔐 Connexion")
        with st.container(border=True):
            identifiant = st.text_input("Identifiant (Ex: 2026-001)")
            password = st.text_input("Mot de passe", type="password")
            if st.button("Se connecter", use_container_width=True):
                user_data = verify_credentials(identifiant, password)
                if user_data:
                    st.session_state['connected'] = True
                    st.session_state['user_id'] = user_data[0] # "2026-001"
                    st.session_state['user_nom'] = user_data[1]
                    st.session_state['user_prenom'] = user_data[2]
                    st.session_state['role'] = user_data[3]
                    st.success("✅ Connexion réussie !")
                    st.rerun()
                else:
                    st.error("❌ Identifiant ou mot de passe incorrect.")