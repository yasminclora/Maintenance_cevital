import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime

def get_connection():
    return sqlite3.connect('maintenance_cevital.db')

def render_planning():
    st.header("📅 Planning & Gestion des Équipes")

    # --- 1. CHARGEMENT DES DONNÉES ---
    conn = get_connection()
    # On récupère tous les techniciens et chefs d'équipe
    query = "SELECT nom, prenom, telephone, role FROM utilisateur WHERE role IN ('Technicien', 'Chef Equipe')"
    df_techs = pd.read_sql_query(query, conn)
    conn.close()

    # --- 2. PARTIE 1 : ÉTAT DES ÉQUIPES & DISPONIBILITÉ ---
    st.subheader("👥 État des Effectifs")
    
    if df_techs.empty:
        st.warning("⚠️ Aucun personnel trouvé. Ajoutez des utilisateurs dans l'onglet Admin.")
    else:
        # Filtres rapides
        col_f1, col_f2 = st.columns([2, 1])
        search = col_f1.text_input("🔍 Rechercher un technicien...", "")
        shift = col_f2.selectbox("Shift actuel", ["Tous", "Journée", "Équipe A", "Équipe B", "Équipe C"])

        # Filtrage manuel (Simulé pour le moment)
        df_filtered = df_techs.copy()
        if search:
            df_filtered = df_filtered[df_filtered['nom'].str.contains(search, case=False) | df_filtered['prenom'].str.contains(search, case=False)]
        
        # On ajoute une colonne de disponibilité simulée
        # (Logique : On considère qu'ils sont dispos par défaut pour l'instant)
        df_filtered['État'] = "✅ Disponible"
        
        # Affichage sous forme de tableau propre
        st.dataframe(
            df_filtered[['prenom', 'nom', 'role', 'telephone', 'État']],
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # --- 3. PARTIE 2 : AFFECTATION DES TÂCHES ---
    st.subheader("⚡ Affectation d'Intervention")
    
    # Message d'information sur la logique future
    st.info("ℹ️ Cette section permet d'assigner une tâche. La logique d'enregistrement en base de données sera développée dans la prochaine étape.")

    with st.expander("📝 Créer un nouvel Ordre de Travail (OT)"):
        if df_techs.empty:
            st.error("Impossible d'affecter : aucun technicien disponible.")
        else:
            with st.form("form_affectation"):
                c1, c2 = st.columns(2)
                
                # Liste pour le menu déroulant
                liste_noms = [f"{r['prenom']} {r['nom']}" for _, r in df_techs.iterrows()]
                
                tech_sel = c1.selectbox("Assigner à (Technicien Disponible)", liste_noms)
                machine_sel = c2.selectbox("Machine", ["Presse 01", "Presse 02", "Remplisseuse B3", "Convoyeur", "Autre"])
                
                tache_desc = st.text_area("Description de la panne ou de l'entretien")
                priorite = st.select_slider("Priorité", options=["Basse", "Moyenne", "Haute", "URGENT"])
                
                btn_submit = st.form_submit_button("Lancer l'intervention")
                
                if btn_submit:
                    # LOGIQUE FUTURE :
                    # 1. Enregistrer dans une table 'interventions'
                    # 2. Changer l'état du technicien en 'Occupé'
                    # 3. Envoyer une notification (optionnel)
                    st.success(f"🚀 Affectation envoyée à {tech_sel} pour la machine {machine_sel}.")

    # --- 4. RÉSUMÉ VISUEL (Optionnel) ---
    st.markdown("---")
    c_a, c_b, c_c = st.columns(3)
    c_a.metric("Techniciens Total", len(df_techs))
    c_b.metric("En Intervention", "0", delta_color="inverse")
    c_c.metric("Disponibles", len(df_techs))