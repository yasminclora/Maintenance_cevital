import streamlit as st

def render_ot():
    st.header("📝 Gestion des Ordres de Travail (OT)")
    
    col1, col2 = st.columns(2)
    with col1:
        st.selectbox("Type d'intervention", ["Préventive"])
        st.text_input("Technicien responsable")
    with col2:
        st.date_input("Date d'intervention")
        st.selectbox("Priorité", ["Basse", "Moyenne", "Haute", "Urgente"])
    
    st.text_area("Description des travaux")
    if st.button("Générer l'OT"):
        st.success("Ordre de travail enregistré !")