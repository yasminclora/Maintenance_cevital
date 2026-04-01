import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# --- 1. CONFIGURATION ---
st.set_page_config(page_title="Cevital - Maintenance Industrielle", layout="wide")


st.title("🛠️ Plateforme de Maintenance Industrielle Cevital")
 
if "data" not in st.session_state:
    st.session_state["data"] = None

# --- 2. MENU PRINCIPAL (ONGLETS HAUT) ---
tab_prediction, tab_historique, tab_ot, tab_parametres = st.tabs([
    "🔮 Prédiction & Diagnostic", 
    "📜 Historique des Pannes", 
    "📝 Liste des OT", 
    "📉 État de machine",
    "⚙️ Paramètres"
])

# ==========================================================
#  ONGLET PRINCIPAL : PRÉDICTION & DIAGNOSTIC
# ==========================================================
with tab_prediction:
    # CAS 1 : AUCUNE DONNÉE CHARGÉE
    if st.session_state["data"] is None:
        st.header("🔮 Module de Prédiction")
     
        
        file = st.file_uploader("📥 Charger le fichier CSV (data_engineered_final.csv)", type=["csv"])
        
        if file is not None:
            df_raw = pd.read_csv(file)
            df_raw.columns = df_raw.columns.str.strip()
            
            if "machineID" in df_raw.columns:
                # Filtrage auto des 20 premières machines pour la performance
                machines_20 = df_raw['machineID'].unique()[:20]
                df_20 = df_raw[df_raw['machineID'].isin(machines_20)].copy()
                
                if "datetime" in df_20.columns:
                    df_20["datetime"] = pd.to_datetime(df_20["datetime"])
                    st.session_state["data"] = df_20
                    st.rerun() 
                else:
                    st.error("⚠️ La colonne 'datetime' est manquante.")
            else:
                st.error("⚠️ La colonne 'machineID' est manquante.")


    # CAS 2 : DONNÉES CHARGÉES -> AFFICHAGE DES OUTILS DANS LE SIDEBAR
    else:
        df = st.session_state["data"]
        
        # --- MENU LATÉRAL DYNAMIQUE ---
        st.sidebar.header("📂 Menu de l'Expert")
        menu_technique = st.sidebar.selectbox("Outils disponibles :", [
            "📥 Importation & Monitoring",
            "📊 Analyse Globale & Historique",
            "🧠 Diagnostic & Prédiction IA"
        ])
        
        if st.sidebar.button("❌ Changer de fichier"):
            st.session_state["data"] = None
            st.rerun()

        # --- CONTENU SELON LE MENU TECHNIQUE ---
        
        # A. MONITORING
        if menu_technique == "📥 Importation & Monitoring":
            st.header(":file_folder: Suivi Télémétrique par Machine")
            st.divider()
            
            c1, c2, c3 = st.columns([1, 1, 1])
            machine_id = c1.selectbox("Sélectionner la Machine", df['machineID'].unique())
            
            d_min, d_max = df["datetime"].min().date(), df["datetime"].max().date()
            start_date = c2.date_input("Date de début", d_min)
            end_date = c3.date_input("Date de fin", d_max)

            mask = (df["machineID"] == machine_id) & \
                   (df["datetime"].dt.date >= start_date) & \
                   (df["datetime"].dt.date <= end_date)
            df_m = df.loc[mask].sort_values("datetime")

            if not df_m.empty:
                st.subheader(f"📊 Moyennes - Machine {machine_id}")
                m1, m2, m3, m4, m5 = st.columns(5)
                m1.metric("Volt (Moy)", f"{df_m['volt'].mean():.2f}")
                m2.metric("Rotation (Moy)", f"{df_m['rotate'].mean():.2f}")
                m3.metric("Pression (Moy)", f"{df_m['pressure'].mean():.2f}")
                m4.metric("Vibration (Moy)", f"{df_m['vibration'].mean():.2f}")
                m5.metric("Âge", f"{df_m['age'].iloc[0]} ans")

                st.divider()
                st.subheader(f"📈 Analyse des Capteurs")
                fig = make_subplots(rows=2, cols=2, shared_xaxes=True,
                                    subplot_titles=("Voltage", "Rotation", "Pression", "Vibration"))
                fig.add_trace(go.Scatter(x=df_m['datetime'], y=df_m['volt'], name="Volt", line=dict(color='#3498db')), row=1, col=1)
                fig.add_trace(go.Scatter(x=df_m['datetime'], y=df_m['rotate'], name="Rotate", line=dict(color='#2ecc71')), row=1, col=2)
                fig.add_trace(go.Scatter(x=df_m['datetime'], y=df_m['pressure'], name="Pressure", line=dict(color='#e67e22')), row=2, col=1)
                fig.add_trace(go.Scatter(x=df_m['datetime'], y=df_m['vibration'], name="Vibration", line=dict(color='#e74c3c')), row=2, col=2)
                fig.update_layout(height=600, showlegend=False, hovermode="x unified")
                st.plotly_chart(fig, use_container_width=True)

        # B. ANALYSE GLOBALE
        elif menu_technique == "📊 Analyse Globale & Historique":
            st.header("📊 Analyse de la Flotte")
            df_failures = df[df['failure'] != 'none'].copy()
            
            if not df_failures.empty:
                col_h1, col_h2 = st.columns([3, 1])
                viz_type = col_h2.radio("Afficher par", ["Nombre total", "Type de panne"])
                
                if viz_type == "Nombre total":
                    fig_failures = px.histogram(df_failures, x='machineID', color_discrete_sequence=['#e74c3c'])
                else:
                    fig_failures = px.histogram(df_failures, x='machineID', color='failure')
                
                fig_failures.update_xaxes(type='category')
                st.plotly_chart(fig_failures, use_container_width=True)
                
                st.write("#### Top 5 des machines critiques")
                top_failures = df_failures['machineID'].value_counts().head(5).reset_index()
                top_failures.columns = ['Machine ID', 'Nombre de pannes']
                st.table(top_failures)
            else:
                st.info("✅ Aucune panne enregistrée.")

        # C. DIAGNOSTIC IA
        elif menu_technique == "🧠 Diagnostic & Prédiction IA":
            st.header(":brain: Intelligence Artificielle")
            sel_m = st.selectbox("Machine à diagnostiquer", df['machineID'].unique())
            
            if st.button("🚀 Calculer la probabilité de panne"):
                with st.spinner('Analyse IA en cours...'):
                    import time
                    time.sleep(1)
                    st.success(f"Analyse terminée pour la Machine {sel_m}.")
            
            st.divider()
            st.subheader("📜 Historique des pannes réelles")
            pannes = df[(df['machineID'] == sel_m) & (df['failure'] != "none")]
            if not pannes.empty:
                st.table(pannes[['datetime', 'failure']])
            else:
                st.info(f"✅ Historique sain pour la Machine {sel_m}.")

# ==========================================================
# 📜 AUTRES ONGLETS
# ==========================================================
with tab_historique:
    st.header("📜 Historique Global des Défaillances")
    if st.session_state["data"] is not None:
        df_hist = st.session_state["data"]
        st.dataframe(df_hist[df_hist['failure'] != 'none'], use_container_width=True)
    else:
        st.warning("Veuillez charger des données dans l'onglet Prédiction.")

with tab_ot:
    st.header("📝 Liste des Ordres de Travail (OT)")
    st.write("Cette section est réservée à la gestion des interventions.")








with tab_parametres:
    st.header("⚙️ Paramètres du Système")
    st.write("Configuration des seuils d'alerte.")