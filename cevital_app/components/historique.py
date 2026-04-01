import streamlit as st
import pandas as pd
import plotly.express as px

def render_historique():

    
   
    st.header("📜 Journal des Défaillances")
    
    if st.session_state.get("data") is not None:
        df = st.session_state["data"]
        df_fail = df[df['failure'] != 'none'].copy()
        
        if df_fail.empty:
            st.success("✅ Aucune panne enregistrée.")
            return

        # --- 1. DÉFINITION DES COULEURS ---
        # On associe chaque composant à une couleur fixe
        color_map = {
            "comp1": "#FF4B4B", # Rouge
            "comp2": "#FFA500", # Orange
            "comp3": "#1F77B4", # Bleu
            "comp4": "#7D3C98"  # Violet
        }

        # --- 2. RECHERCHE ---
        st.subheader("🔍 Recherche par Équipement")
        all_machines = sorted(df_fail['machineID'].unique())
        selected_m = st.selectbox("Sélectionnez l'ID de la machine :", all_machines)
        df_machine = df_fail[df_fail['machineID'] == selected_m].sort_values("datetime", ascending=False)
        
        # --- 3. AFFICHAGE ---
        col_list, col_stats = st.columns([1.5, 1])

        with col_list:
            st.write(f"### 📋 Liste des incidents")
            display_df = df_machine[['datetime', 'failure']].copy()
            display_df.columns = ['Date & Heure', 'Composant']
            st.dataframe(display_df, use_container_width=True, hide_index=True)

        with col_stats:
            st.write("### 📊 Bilan par Composant")
            
            # Préparation des stats
            stats = df_machine['failure'].value_counts().reset_index()
            stats.columns = ['Composant', 'Nombre']
            
            # --- AJOUT DES PASTILLES DE COULEUR ---
            # On crée une colonne avec un rond de couleur HTML pour le tableau
            def get_badge(row):
                color = color_map.get(row['Composant'], "#EEE")
                # Utilisation d'un caractère spécial (●) avec du code couleur
                return f'<span style="color:{color}; font-size:20px;">●</span> {row["Composant"]}'

            stats['Désignation'] = stats.apply(get_badge, axis=1)

            # Affichage du tableau avec pastilles
            st.write(
                stats[['Désignation', 'Nombre']].to_html(escape=False, index=False), 
                unsafe_allow_html=True
            )
            
            st.write("") # Espace

            # Graphique Donut (même couleur que les pastilles)
            fig = px.pie(
                stats, values='Nombre', names='Composant', hole=0.5,
                color='Composant', color_discrete_map=color_map
            )
            fig.update_layout(showlegend=False, height=200, margin=dict(l=0, r=0, t=0, b=0))
            st.plotly_chart(fig, use_container_width=True)

        # --- DIAGNOSTIC ---
        st.divider()
        st.info(f"💡 **Diagnostic :** Le composant **{stats.iloc[0]['Composant']}** nécessite une attention particulière.")

    else:
        st.warning("⚠️ Veuillez charger les données.")