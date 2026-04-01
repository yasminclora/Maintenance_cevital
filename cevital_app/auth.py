import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

# --- CONFIGURATION DU STYLE BLEU CLAIR ---
def apply_custom_style():
    st.markdown("""
        <style>
        /* Fond global avec image Cevital et overlay bleu très clair */
        .stApp {
            background: linear-gradient(rgba(227, 242, 253, 0.92), rgba(227, 242, 253, 0.92)), 
                        url("https://www.cevital.com/wp-content/uploads/2018/03/Slider_Cevital_01.jpg");
            background-size: cover;
            background-attachment: fixed;
        }
        
        /* Sidebar en bleu clair */
        [data-testid="stSidebar"] {
            background-color: #f0f7ff !important;
            border-right: 1px solid #bbdefb;
        }

        /* Style des cartes (formulaires) */
        .stForm {
            background-color: white !important;
            padding: 25px !important;
            border-radius: 15px !important;
            border: 1px solid #bbdefb !important;
            box-shadow: 0 4px 12px rgba(0,0,0,0.05) !important;
        }

        /* Boutons en bleu ciel */
        div.stButton > button {
            background-color: #2196f3 !important;
            color: white !important;
            border-radius: 8px !important;
            border: none !important;
            transition: 0.3s;
        }
        div.stButton > button:hover {
            background-color: #1976d2 !important;
            box-shadow: 0 4px 8px rgba(33, 150, 243, 0.3);
        }

        /* Style de l'en-tête Profil */
        .profile-container {
            display: flex;
            align-items: center;
            justify-content: flex-end;
            padding: 5px 15px;
            background: white;
            border-radius: 30px;
            border: 1px solid #bbdefb;
        }
        </style>
    """, unsafe_allow_html=True)

def get_connection():
    return sqlite3.connect('maintenance_cevital.db')

def generer_credentials(date_n, date_e):
    annee_e = str(date_e.year)
    annee_n = str(date_n.year)
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM utilisateur WHERE identifiant LIKE ?", (f"{annee_e}-%",))
    count = cursor.fetchone()[0]
    conn.close()
    identifiant = f"{annee_e}-{count + 1:03d}"
    mdp = f"{annee_e}{annee_n}"
    return identifiant, mdp

def render_gestion_utilisateurs():
    apply_custom_style()

    # --- HEADER AVEC PROFIL À DROITE ---
    col_titre, col_vide, col_profil = st.columns([2, 1, 1])
    
    with col_titre:
        st.title("👥 Gestion RH")
    
    with col_profil:
        # On récupère les infos de la session (définies lors du login)
        nom = st.session_state.get('user_nom', 'Admin')
        prenom = st.session_state.get('user_prenom', 'Cevital')
        role_label = st.session_state.get('user_role', 'Admin')
        
        with st.popover(f"👤 {prenom}"):
            st.markdown(f"**{prenom} {nom}**")
            st.info(f"Rôle : {role_label}")
            if st.button("🚪 Déconnexion", use_container_width=True):
                st.session_state.logged_in = False
                st.rerun()

    # --- MENU LATÉRAL ---
    st.sidebar.image("https://www.cevital.com/wp-content/uploads/2017/09/logo-cevital.png", width=150)
    st.sidebar.markdown("---")
    menu = st.sidebar.radio(
        "Navigation Administrative",
        ["📋 Liste des Employés", "➕ Nouveau Compte", "🔧 Modifier / Supprimer"],
        index=0
    )

    # --- LOGIQUE DE NAVIGATION ---
    
    if menu == "📋 Liste des Employés":
        st.subheader("📋 Annuaire du personnel")
        conn = get_connection()
        df = pd.read_sql_query("SELECT id_user, nom, prenom, identifiant, role, email, telephone FROM utilisateur", conn)
        conn.close()
        
        if not df.empty:
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.download_button("📥 Télécharger CSV", df.to_csv(index=False), "export_utilisateurs.csv")
        else:
            st.info("Aucun utilisateur trouvé dans la base de données.")

    elif menu == "➕ Nouveau Compte":
        st.subheader("➕ Création de compte")
        with st.form("form_add"):
            c1, c2 = st.columns(2)
            with c1:
                nom_in = st.text_input("Nom")
                prenom_in = st.text_input("Prénom")
                email_in = st.text_input("Email")
            with c2:
                tel_in = st.text_input("Téléphone")
                role_in = st.selectbox("Rôle", ["Methodiste", "Chef Maintenance", "Chef Equipe", "Technicien", "Admin"])
            
            c3, c4 = st.columns(2)
            dn_in = c3.date_input("Date Naissance", value=datetime(1995, 1, 1))
            de_in = c4.date_input("Date Embauche")

            if st.form_submit_button("💾 Valider l'inscription"):
                if nom_in and prenom_in and email_in:
                    identifiant, mdp = generer_credentials(dn_in, de_in)
                    try:
                        conn = get_connection()
                        conn.execute('''INSERT INTO utilisateur (nom, prenom, date_naissance, date_embauche, email, telephone, identifiant, mot_de_passe, role)
                                          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''', 
                                          (nom_in, prenom_in, dn_in, de_in, email_in, tel_in, identifiant, mdp, role_in))
                        conn.commit()
                        conn.close()
                        st.success(f"Compte créé ! ID : {identifiant}")
                        st.balloons()
                    except Exception as e:
                        st.error(f"Erreur : {e}")
                else:
                    st.warning("Veuillez remplir les champs obligatoires (Nom, Prénom, Email).")

    elif menu == "🔧 Modifier / Supprimer":
        st.subheader("🔧 Gestion des comptes existants")
        conn = get_connection()
        users_df = pd.read_sql_query("SELECT * FROM utilisateur", conn)
        conn.close()

        if not users_df.empty:
            options = [f"{r['identifiant']} - {r['nom']} {r['prenom']}" for _, r in users_df.iterrows()]
            choix = st.selectbox("Sélectionner un employé", options)
            id_sel = choix.split(" - ")[0]
            data = users_df[users_df['identifiant'] == id_sel].iloc[0]

            # Formulaire de Modification
            with st.form("form_update"):
                st.write(f"📝 Modification de : **{id_sel}**")
                col_a, col_b = st.columns(2)
                
                n_nom = col_a.text_input("Nom", value=data['nom'])
                n_prenom = col_a.text_input("Prénom", value=data['prenom'])
                n_email = col_a.text_input("Email", value=data['email'])
                
                n_tel = col_b.text_input("Téléphone", value=data['telephone'] or "")
                n_role = col_b.selectbox("Rôle", ["Methodiste", "Chef Maintenance", "Chef Equipe", "Technicien", "Admin"],
                                         index=["Methodiste", "Chef Maintenance", "Chef Equipe", "Technicien", "Admin"].index(data['role']))
                n_mdp = col_b.text_input("Mot de passe", value=data['mot_de_passe'])

                if st.form_submit_button("✅ Mettre à jour"):
                    conn = get_connection()
                    conn.execute("UPDATE utilisateur SET nom=?, prenom=?, email=?, telephone=?, role=?, mot_de_passe=? WHERE identifiant=?",
                                 (n_nom, n_prenom, n_email, n_tel, n_role, n_mdp, id_sel))
                    conn.commit()
                    conn.close()
                    st.success("Données actualisées !")
                    st.rerun()

            # Zone de Suppression
            st.markdown("---")
            with st.expander("🚨 Zone Critique : Supprimer ce compte"):
                st.error(f"Attention, la suppression de {id_sel} est irréversible.")
                if st.button(f"🗑️ Confirmer la suppression de {data['nom']}"):
                    conn = get_connection()
                    conn.execute("DELETE FROM utilisateur WHERE identifiant=?", (id_sel,))
                    conn.commit()
                    conn.close()
                    st.toast("Utilisateur retiré de la base.")
                    st.rerun()