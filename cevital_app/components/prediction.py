import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

def render_prediction():
    """Fonction principale appelée par app.py"""
    
    # CAS 1 : AUCUNE DONNÉE CHARGÉE
    if st.session_state["data"] is None:
        st.header("🔮 Module de Prédiction")
        st.info("Veuillez charger le fichier de données pour activer les outils de diagnostic.")
        
        file = st.file_uploader("📥 Charger le fichier CSV (data_engineered_final.csv)", type=["csv"])
        
        if file is not None:
            df_raw = pd.read_csv(file)
            df_raw.columns = df_raw.columns.str.strip()
            
            if "machineID" in df_raw.columns:
                # Filtrage auto des 20 premières machines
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

    # CAS 2 : DONNÉES CHARGÉES -> AFFICHAGE DES OUTILS
    else:
        df = st.session_state["data"]

        # --- MENU LATÉRAL : NAVIGATION PAR RADIO (VISIBLE) ---
        st.sidebar.header("📂 Menu de l'Expert")
        
        menu_technique = st.sidebar.radio(
            "Sélectionnez un outil :",
            [
                "📥 Importation & Monitoring",
                "📊 Analyse Globale & Historique",
                "🧠 Diagnostic & Prédiction IA"
            ],
            index=0
        )
        
        st.sidebar.divider()
        if st.sidebar.button("❌ Changer de fichier"):
            st.session_state["data"] = None
            st.rerun()

        # AFFICHAGE DYNAMIQUE (AIGUILLAGE UNIQUE)
        if menu_technique == "📥 Importation & Monitoring":
            show_monitoring(df)
        elif menu_technique == "📊 Analyse Globale & Historique":
            show_analysis(df)
        elif menu_technique == "🧠 Diagnostic & Prédiction IA":
            show_ia_module(df)

# --- SOUS-MODULE A : MONITORING ---
def show_monitoring(df):
    st.header(":file_folder: Suivi Télémétrique par Machine")
    st.divider()
    
    # Filtres
    c1, c2, c3 = st.columns([1, 1, 1])
    machine_id = c1.selectbox("Sélectionner la Machine", df['machineID'].unique(), key="monit_m")
    
    d_min, d_max = df["datetime"].min().date(), df["datetime"].max().date()
    start_date = c2.date_input("Date de début", d_min, key="monit_start")
    end_date = c3.date_input("Date de fin", d_max, key="monit_end")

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
    else:
        st.warning("Aucune donnée sur cette période.")
        

# --- SOUS-MODULE B : ANALYSE GLOBALE ---
def show_analysis(df):
    st.header("📊 Analyse des pannes machines")
    df_failures = df[df['failure'] != 'none'].copy()
    
    if not df_failures.empty:
        col_h1, col_h2 = st.columns([3, 1])
        viz_type = col_h2.radio("Afficher par", ["Nombre total", "Type de panne"], key="viz_type")
        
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







# ==========================================
# Application de Diagnostic IA pour Machines
# ==========================================

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import joblib
import os
from tensorflow.keras.models import load_model
from plotly.subplots import make_subplots
import plotly.graph_objects as go
import plotly.express as px

# -----------------------------
# 1️⃣ Chemins vers fichiers
# -----------------------------
BASE_PATH = r"C:\Users\DELL\Desktop\maintenace\cevital_app"
MODEL_FILE = "rul_lstm_model.keras"   # modèle Keras 3
SCALER_X_FILE = "scaler_X.save"
SCALER_Y_FILE = "scaler_y.save"

MODEL_PATH = os.path.join(BASE_PATH, MODEL_FILE)
SCALER_X_PATH = os.path.join(BASE_PATH, SCALER_X_FILE)
SCALER_Y_PATH = os.path.join(BASE_PATH, SCALER_Y_FILE)

# -----------------------------
# 2️⃣ Charger le modèle et les scalers
# -----------------------------
st.info("Chargement du modèle et des scalers...")
lstm_model = load_model(MODEL_PATH, compile=False)
scaler_X = joblib.load(SCALER_X_PATH)
scaler_y = joblib.load(SCALER_Y_PATH)
st.success("✅ Modèle et scalers chargés avec succès !")

# -----------------------------
# 3️⃣ Fonction pour créer des séquences LSTM
# -----------------------------
def create_sequences(data, window_size):
    sequences = []
    for i in range(len(data) - window_size + 1):
        sequences.append(data[i:i+window_size])
    return np.array(sequences)

# =============================
# --- MODULE IA : Prédiction ---
# =============================
def show_ia_module(df):
    st.header(":brain: Intelligence Artificielle")
    
    if df.empty:
        st.warning("⚠️ Le fichier CSV est vide ou non chargé.")
        return
    
    sel_m = st.selectbox("Machine à diagnostiquer", df['machineID'].unique(), key="ia_m")
    
    if st.button("🚀 Calculer le RUL"):
        with st.spinner("Analyse IA en cours..."):
            df_m = df[df['machineID'] == sel_m].copy()
            
            # ✅ Colonnes numériques utilisées par le modèle (25 features)
            feature_cols = [
                'volt','rotate','pressure','vibration',
                'volt_mean_3h','rotate_mean_3h','pressure_mean_3h','vibration_mean_3h',
                'volt_mean_24h','rotate_mean_24h','pressure_mean_24h','vibration_mean_24h',
                'volt_std_3h','rotate_std_3h','pressure_std_3h','vibration_std_3h',
                'volt_std_24h','rotate_std_24h','pressure_std_24h','vibration_std_24h'
            ]
            
            # Vérification colonnes
            missing = [c for c in feature_cols if c not in df_m.columns]
            if missing:
                st.error(f"⚠️ Ces colonnes sont manquantes dans le CSV : {missing}")
                return
            
            # Extraction des features
            X = df_m[feature_cols].values
            
            # Normalisation
            try:
                X_scaled = scaler_X.transform(X)
            except ValueError as e:
                st.error(f"Erreur lors de la normalisation : {e}")
                return
            
            # Création des séquences LSTM
            window_size = 50
            X_seq = create_sequences(X_scaled, window_size)
            if len(X_seq) == 0:
                st.error("⚠️ Pas assez de données pour créer des séquences LSTM. Réduisez window_size ou ajoutez plus de données.")
                return
            
            # Prédiction et inverse transformation
            rul_pred_scaled = lstm_model.predict(X_seq)
            rul_pred = scaler_y.inverse_transform(rul_pred_scaled)
            
            # Affichage résultat
            st.success(f"✅ RUL estimé pour la Machine {sel_m} : {rul_pred[-1][0]:.2f} cycles/heures")
            st.info("Remarque : RUL = Remaining Useful Life (Durée de vie restante estimée)")
            
            # Graphique RUL
            plt.figure(figsize=(8,4))
            plt.plot(rul_pred, label="RUL prédit", color="blue")
            plt.xlabel("Séquence")
            plt.ylabel("RUL")
            plt.title(f"Évolution du RUL pour Machine {sel_m}")
            plt.legend()
            st.pyplot(plt)

# =============================
# --- MODULE MONITORING ---
# =============================
def show_monitoring(df):
    st.header(":file_folder: Suivi Télémétrique par Machine")
    st.divider()
    
    # Filtres
    c1, c2, c3 = st.columns([1,1,1])
    machine_id = c1.selectbox("Sélectionner la Machine", df['machineID'].unique(), key="monit_m")
    
    d_min, d_max = df["datetime"].min().date(), df["datetime"].max().date()
    start_date = c2.date_input("Date de début", d_min, key="monit_start")
    end_date = c3.date_input("Date de fin", d_max, key="monit_end")
    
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
        fig.add_trace(go.Scatter(x=df_m['datetime'], y=df_m['volt'], name="Volt"), row=1, col=1)
        fig.add_trace(go.Scatter(x=df_m['datetime'], y=df_m['rotate'], name="Rotate"), row=1, col=2)
        fig.add_trace(go.Scatter(x=df_m['datetime'], y=df_m['pressure'], name="Pressure"), row=2, col=1)
        fig.add_trace(go.Scatter(x=df_m['datetime'], y=df_m['vibration'], name="Vibration"), row=2, col=2)
        fig.update_layout(height=600, showlegend=False, hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("Aucune donnée sur cette période.")

# =============================
# --- MODULE ANALYSE GLOBALE ---
# =============================
def show_analysis(df):
    st.header("📊 Analyse des pannes machines")
    df_failures = df[df['failure'] != 'none'].copy()
    
    if not df_failures.empty:
        col_h1, col_h2 = st.columns([3,1])
        viz_type = col_h2.radio("Afficher par", ["Nombre total", "Type de panne"], key="viz_type")
        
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

# =============================
# --- INTERFACE PRINCIPALE ---
# =============================
def main():
    st.title("🛠️ Application de Diagnostic IA pour Machines")
    st.write("Chargez un fichier CSV contenant les mesures des machines pour estimer le RUL.")

    uploaded_file = st.file_uploader("📂 Choisir un fichier CSV", type=["csv"])
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        df.columns = df.columns.str.strip()
        
        if "datetime" in df.columns:
            df["datetime"] = pd.to_datetime(df["datetime"])
        
        st.write("Aperçu des données :", df.head())

        # Menu lateral
        menu = st.sidebar.radio("Sélectionnez un outil :", 
                                ["📥 Importation & Monitoring",
                                 "📊 Analyse Globale & Historique",
                                 "🧠 Diagnostic & Prédiction IA"])
        
        if menu == "📥 Importation & Monitoring":
            show_monitoring(df)
        elif menu == "📊 Analyse Globale & Historique":
            show_analysis(df)
        elif menu == "🧠 Diagnostic & Prédiction IA":
            show_ia_module(df)

if __name__ == "__main__":
    main()