import streamlit as st
import sqlite3
import re
import time

def get_connection():
    """Établit la connexion à la base de données SQLite."""
    return sqlite3.connect('maintenance_cevital.db', check_same_thread=False)

def get_avatar_url(role):
    """Retourne l'URL de l'image de profil selon le rôle."""
    avatars = {
        "Admin": "https://cdn-icons-png.flaticon.com/512/219/219983.png",
        "Chef Maintenance": "https://cdn-icons-png.flaticon.com/512/1063/1063376.png",
        "Chef Equipe": "https://cdn-icons-png.flaticon.com/512/912/912318.png",
        "Methodiste": "https://cdn-icons-png.flaticon.com/512/6009/6009030.png",
        "Technicien": "https://cdn-icons-png.flaticon.com/512/3048/3048127.png"
    }
    return avatars.get(role, "https://cdn-icons-png.flaticon.com/512/149/149071.png")

def render_profil():
    # --- STYLE CSS AVEC RESPONSIVITÉ ---
    st.markdown("""
        <style>
        /* Carte de profil Style Glassmorphism */
        .profile-card {
            background: rgba(255, 255, 255, 0.7);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 25px;
            text-align: center;
            border: 1px solid rgba(255, 255, 255, 0.4);
            box-shadow: 0 8px 32px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }
        .avatar-img {
            border-radius: 50%;
            width: 130px;
            height: 130px;
            object-fit: cover;
            border: 4px solid #1565c0;
            margin-bottom: 15px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        }
        .role-badge {
            background-color: #1565c0;
            color: white;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: bold;
            display: inline-block;
        }
        
        /* Ajustements Responsives pour Mobile */
        @media (max-width: 768px) {
            .avatar-img {
                width: 100px;
                height: 100px;
            }
            h4 {
                font-size: 1.2em !important;
            }
        }
        </style>
    """, unsafe_allow_html=True)

    identifiant = st.session_state.get('user_id')
    
    if not identifiant:
        st.warning("⚠️ Veuillez vous connecter pour accéder à votre profil.")
        return

    # Récupération des données fraîches
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT nom, prenom, email, telephone, role, mot_de_passe FROM utilisateur WHERE identifiant = ?", (identifiant,))
    user_data = cursor.fetchone()
    conn.close()

    if not user_data:
        st.error("❌ Erreur : Impossible de charger les données du profil.")
        return

    nom, prenom, email, tel, role, mdp_reel = user_data

    # --- LAYOUT RESPONSIVE ---
    # Sur ordinateur : Carte à gauche (1), Formulaires à droite (2)
    # Sur mobile : Streamlit empile automatiquement les colonnes
    col_left, col_right = st.columns([1, 2], gap="medium")

    # --- COLONNE GAUCHE : CARTE D'IDENTITÉ ---
    with col_left:
        st.markdown(f"""
            <div class="profile-card">
                <img src="{get_avatar_url(role)}" class="avatar-img">
                <h4 style="margin-bottom:5px; color:#0d47a1;">{prenom} {nom}</h4>
                <div class="role-badge">{role}</div>
                <p style="color:#555; font-size:0.9em; margin-top:15px; font-weight:600;">Identifiant : {identifiant}</p>
            </div>
        """, unsafe_allow_html=True)

    # --- COLONNE DROITE : PARAMÈTRES DU COMPTE ---
    with col_right:
        # SECTION 1 : INFORMATIONS PERSONNELLES
        with st.expander("📝 Mettre à jour mes informations", expanded=True):
            with st.form("form_infos"):
                c1, c2 = st.columns(2)
                up_nom = c1.text_input("Nom", value=nom)
                up_prenom = c2.text_input("Prénom", value=prenom)
                
                c3, c4 = st.columns(2)
                up_email = c3.text_input("Email", value=email)
                up_tel = c4.text_input("Téléphone", value=tel)
                
                st.markdown("<br>", unsafe_allow_html=True)
                st.info("ℹ️ Pour enregistrer ces modifications, saisissez votre mot de passe actuel.")
                verif_mdp = st.text_input("Mot de passe de confirmation", type="password")
                
                submit_info = st.form_submit_button("💾 Enregistrer les changements", use_container_width=True)
                
                if submit_info:
                    if verif_mdp != mdp_reel:
                        st.error("❌ Mot de passe incorrect.")
                    elif not re.match(r"^(05|06|07)\d{8}$", up_tel):
                        st.error("❌ Format de téléphone invalide (05/06/07 + 8 chiffres).")
                    else:
                        try:
                            conn = get_connection()
                            conn.execute("UPDATE utilisateur SET nom=?, prenom=?, email=?, telephone=? WHERE identifiant=?",
                                         (up_nom.upper(), up_prenom, up_email, up_tel, identifiant))
                            conn.commit()
                            conn.close()
                            st.success("✅ Vos informations ont été mises à jour !")
                            time.sleep(1)
                            st.rerun()
                        except Exception as e:
                            st.error(f"Erreur technique : {e}")

        # SECTION 2 : MOT DE PASSE
        with st.expander("🔑 Sécurité & Mot de passe", expanded=False):
            with st.form("form_mdp"):
                old_p = st.text_input("Ancien mot de passe", type="password")
                new_p = st.text_input("Nouveau mot de passe", type="password")
                conf_p = st.text_input("Confirmer le nouveau mot de passe", type="password")
                
                submit_mdp = st.form_submit_button("🔒 Mettre à jour le mot de passe", use_container_width=True)
                
                if submit_mdp:
                    if old_p != mdp_reel:
                        st.error("❌ L'ancien mot de passe est erroné.")
                    elif new_p != conf_p:
                        st.error("❌ Les mots de passe ne correspondent pas.")
                    elif len(new_p) < 4:
                        st.error("❌ Le mot de passe doit contenir au moins 4 caractères.")
                    else:
                        conn = get_connection()
                        conn.execute("UPDATE utilisateur SET mot_de_passe=? WHERE identifiant=?", (new_p, identifiant))
                        conn.commit()
                        conn.close()
                        st.success("✅ Mot de passe modifié avec succès !")
                        time.sleep(1)
                        st.rerun()