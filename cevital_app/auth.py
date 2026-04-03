import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime, date
import time
import re

# --- 1. CONNEXION ET UTILITAIRES ---
def get_connection():
    return sqlite3.connect('maintenance_cevital.db', check_same_thread=False)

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

@st.cache_data(ttl=60)
def load_users_data():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM utilisateur", conn)
    conn.close()
    return df

# --- 2. LOGIQUE DE VALIDATION ---
def valider_donnees(email, tel, date_embauche):
    if not email.lower().endswith("@gmail.com"):
        st.error("❌ L'adresse email doit être un compte '@gmail.com'")
        return False
    pattern_tel = r"^(05|06|07)\d{8}$"
    if not re.match(pattern_tel, tel):
        st.error("❌ Téléphone invalide (05/06/07 + 8 chiffres).")
        return False
    if isinstance(date_embauche, str):
        date_embauche = datetime.strptime(date_embauche, '%Y-%m-%d').date()
    if date_embauche > date.today():
        st.error("❌ La date d'embauche ne peut pas être dans le futur.")
        return False
    return True

# --- 4. INTERFACE PRINCIPALE ---
def render_gestion_utilisateurs():
    df_users = load_users_data()

    with st.sidebar:
        st.divider()
        menu = st.radio("MENU GESTION", ["📊 Tableau de Bord", "📋 Liste des Employés", "➕ Nouveau Compte", "🔧 Modifier un Profil", "🗑️ Supprimer un Compte"], key="admin_menu")

    st.markdown("<h1 style='color: #0d47a1;'>👥 Administration RH</h1>", unsafe_allow_html=True)

    # --- DASHBOARD ---
    if menu == "📊 Tableau de Bord":
        st.subheader("📈 Statistiques de l'Effectif")
        roles = ["Methodiste", "Technicien", "Chef Equipe", "Chef Maintenance", "Mécanicien"]
        cols = st.columns(len(roles))
        for i, r in enumerate(roles):
            count = len(df_users[df_users['role'] == r])
            cols[i].metric(r, count)

    # --- LISTE ---
    elif menu == "📋 Liste des Employés":
        st.subheader("📋 Annuaire Interne")
        display_df = df_users[['nom', 'prenom', 'identifiant', 'role', 'email', 'telephone']]
        st.dataframe(display_df, use_container_width=True, hide_index=True)
        
        # --- AJOUT BOUTON CSV ---
        csv = display_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Télécharger la liste en CSV",
            data=csv,
            file_name=f"employes_cevital_{date.today()}.csv",
            mime="text/csv",
        )

    # --- NOUVEAU COMPTE ---
    elif menu == "➕ Nouveau Compte":
        st.subheader("➕ Ajouter un collaborateur")
        with st.form("form_add", clear_on_submit=True):
            c1, c2 = st.columns(2)
            n_nom = c1.text_input("Nom")
            n_prenom = c1.text_input("Prénom")
            n_email = c1.text_input("Email (@gmail.com)")
            n_tel = c2.text_input("Téléphone")
            n_role = c2.selectbox("Rôle", ["Methodiste", "Chef Maintenance", "Chef Equipe", "Technicien", "Mécanicien"])
            
            # --- CORRECTION DES PLAGES DE DATES ---
            n_dn = c2.date_input(
                "Date de Naissance", 
                value=date(1995, 1, 1),
                min_value=date(1965, 1, 1), # Minimum 1965
                max_value=date(2007, 12, 31) # Maximum 2007 (18-19 ans min)
            )
            n_de = st.date_input(
                "Date d'Embauche", 
                value=date.today(),
                min_value=date(1998, 1, 1), # Depuis 1998
                max_value=date.today()      # Jusqu'à aujourd'hui
            )

            if st.form_submit_button("💾 Créer le compte"):
                if n_nom and n_prenom and n_email and n_tel:
                    if valider_donnees(n_email, n_tel, n_de):
                        identifiant, mdp = generer_credentials(n_dn, n_de)
                        try:
                            conn = get_connection()
                            conn.execute('''INSERT INTO utilisateur (nom, prenom, date_naissance, date_embauche, email, telephone, identifiant, mot_de_passe, role)
                                              VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''', 
                                              (n_nom.upper(), n_prenom, str(n_dn), str(n_de), n_email, n_tel, identifiant, mdp, n_role))
                            conn.commit()
                            conn.close()
                            st.cache_data.clear()
                            st.success(f"✅ Compte créé ! ID: **{identifiant}** | MDP: **{mdp}**")
                            time.sleep(1)
                            st.rerun()
                        except Exception as e:
                            st.error(f"Erreur DB : {e}")
                else:
                    st.warning("⚠️ Veuillez remplir tous les champs.")

    # --- MODIFIER ---
    elif menu == "🔧 Modifier un Profil":
        st.subheader("🔧 Mise à jour des informations")
        search = st.text_input("🔍 Rechercher par Nom ou ID")
        mask = df_users['nom'].str.contains(search, case=False, na=False) | df_users['identifiant'].str.contains(search, case=False, na=False)
        filtered = df_users[mask]

        if not filtered.empty:
            choice = st.selectbox("Choisir l'employé", [f"{r['identifiant']} - {r['nom']}" for _, r in filtered.iterrows()])
            id_sel = choice.split(" - ")[0]
            data = df_users[df_users['identifiant'] == id_sel].iloc[0]

            with st.form("form_edit"):
                ca, cb = st.columns(2)
                e_nom = ca.text_input("Nom", value=data['nom'])
                e_prenom = ca.text_input("Prénom", value=data['prenom'])
                e_email = ca.text_input("Email", value=data['email'])
                e_tel = cb.text_input("Téléphone", value=data['telephone'])
                e_role = cb.selectbox("Rôle", ["Methodiste", "Chef Maintenance", "Chef Equipe", "Technicien", "Admin"], 
                                     index=["Methodiste", "Chef Maintenance", "Chef Equipe", "Technicien", "Admin"].index(data['role']))
                
                current_de = data['date_embauche']
                if isinstance(current_de, str): current_de = datetime.strptime(current_de, '%Y-%m-%d').date()
                
                # Mise à jour des plages ici aussi
                e_de = st.date_input("Date d'Embauche", value=current_de, min_value=date(1998, 1, 1), max_value=date.today())

                if st.form_submit_button("💾 Enregistrer"):
                    if valider_donnees(e_email, e_tel, e_de):
                        conn = get_connection()
                        conn.execute("UPDATE utilisateur SET nom=?, prenom=?, email=?, telephone=?, role=?, date_embauche=? WHERE identifiant=?",
                                     (e_nom.upper(), e_prenom, e_email, e_tel, e_role, str(e_de), id_sel))
                        conn.commit()
                        conn.close()
                        st.cache_data.clear()
                        st.success("✅ Profil mis à jour !")
                        time.sleep(0.5)
                        st.rerun()

    # --- SUPPRIMER ---
    elif menu == "🗑️ Supprimer un Compte":
        st.subheader("🗑️ Révoquer l'accès d'un employé")
        current_user_id = st.session_state.get('user_id', '')
        df_del = df_users[df_users['identifiant'] != current_user_id].copy()
        
        if df_del.empty:
            st.info("Aucun autre utilisateur à supprimer.")
        else:
            df_del["Supprimer"] = False
            edited_df = st.data_editor(df_del[["Supprimer", "identifiant", "nom", "prenom", "role"]], use_container_width=True, hide_index=True)
            
            to_delete = edited_df[edited_df["Supprimer"] == True]
            if not to_delete.empty:
                if st.button("🔥 Confirmer la suppression", type="primary"):
                    conn = get_connection()
                    for ident in to_delete["identifiant"]:
                        conn.execute("DELETE FROM utilisateur WHERE identifiant=?", (ident,))
                    conn.commit()
                    conn.close()
                    st.cache_data.clear()
                    st.success("✅ Suppression effectuée.")
                    time.sleep(0.5)
                    st.rerun()