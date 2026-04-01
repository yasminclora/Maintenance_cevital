import streamlit as st
import pandas as pd
import plotly.express as px

def render_etat_machine():
    st.header("📉 État de Santé et Potentiel Restant (RUL)")
    
    if st.session_state.get("data") is not None:
        df = st.session_state["data"]
        
        # --- CALCUL DES RÉCAPITULATIFS ---
        total_machines = df['machineID'].nunique()
        # On considère en panne les machines ayant un statut d'échec différent de 'none'
        machines_en_panne = df[df['failure'] != 'none']['machineID'].nunique()
        machines_ok = total_machines - machines_en_panne
        dispo_rate = (machines_ok / total_machines) * 100

        # --- AFFICHAGE DES KPI ---
        c1, c2, c3 = st.columns(3)
        c1.metric("Disponibilité Flotte", f"{dispo_rate:.1f}%")
        c2.metric("Machines Opérationnelles", f"{machines_ok}/{total_machines}")
        c3.metric("Alertes Critiques", machines_en_panne)

        st.divider()

        # --- TABLEAU DE SANTÉ DÉTAILLÉ ---
        health_data = []
        
        # On parcourt chaque machine unique
        for m_id in sorted(df['machineID'].unique()):
            # On récupère la dernière ligne de données pour cette machine (état le plus récent)
            machine_last_state = df[df['machineID'] == m_id].iloc[-1]
            
            # --- RÉCUPÉRATION DU RUL DIRECTEMENT DEPUIS LE FICHIER ---
            # On vérifie si la colonne RUL existe pour éviter les erreurs
            if 'RUL' in df.columns:
                rul_reel = machine_last_state['RUL']
            else:
                # Valeur de secours si la colonne est introuvable
                st.error("La colonne 'RUL' est introuvable dans votre fichier !")
                return

            # Calcul d'un score de santé (%) basé sur le RUL 
            # (On estime ici que 200 jours = 100% de santé, ajustable selon vos besoins)
            health_score = min(100, (rul_reel / 200) * 100)
            
            # Définition du statut visuel selon la valeur réelle du RUL
            if rul_reel > 100:
                status = "✅ OK"
            elif rul_reel > 30:
                status = "⚠️ À surveiller"
            else:
                status = "🚨 Critique"
            
            health_data.append({
                "ID Machine": m_id,
                "Santé (%)": round(health_score, 1),
                "Statut": status,
                "RUL (Jours restants)": f"{int(rul_reel)} jours"
            })

        df_health = pd.DataFrame(health_data)
        
        # Affichage du tableau interactif
        st.dataframe(df_health, use_container_width=True, hide_index=True)

        # --- GRAPHIQUE ---
        st.subheader("📅 Potentiel de vie restant par Machine")
        
        # On utilise le RUL réel pour le graphique
        fig_rul = px.bar(
            df_health, 
            x="ID Machine", 
            y="Santé (%)", 
            color="Statut",
            text="RUL (Jours restants)",
            color_discrete_map={
                "✅ OK": "#2ecc71", 
                "⚠️ À surveiller": "#f1c40f", 
                "🚨 Critique": "#e74c3c"
            }
        )
        
        fig_rul.update_traces(textposition='outside')
        st.plotly_chart(fig_rul, use_container_width=True)
        
    else:
        st.warning("Veuillez charger les données dans l'onglet Prédiction pour voir l'état des machines.")

# L'appel de la fonction se fait dans votre fichier main.py ou via votre système d'onglets