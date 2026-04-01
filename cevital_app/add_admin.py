import sqlite3

def create_admin():
    # Connexion à ta base de données
    conn = sqlite3.connect('maintenance_cevital.db')
    cursor = conn.cursor()

    # Données de l'admin
    # Tu peux modifier ces valeurs selon tes besoins
    admin_data = {
        "nom": "ADMIN",
        "prenom": "System",
        "email": "admin@cevital.com",
        "tel": "0550000000",
        "id": "2026-000", # Ton identifiant de connexion
        "mdp": "admin123", # Ton mot de passe
        "role": "Admin"    # IMPORTANT : Doit correspondre exactement à la condition dans app.py
    }

    try:
        cursor.execute('''
            INSERT INTO utilisateur (nom, prenom, email, telephone, identifiant, mot_de_passe, role)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            admin_data["nom"], 
            admin_data["prenom"], 
            admin_data["email"], 
            admin_data["tel"], 
            admin_data["id"], 
            admin_data["mdp"], 
            admin_data["role"]
        ))
        
        conn.commit()
        print("✅ Compte Admin créé avec succès !")
        print(f"👉 Identifiant : {admin_data['id']}")
        print(f"👉 Mot de passe : {admin_data['mdp']}")
        
    except sqlite3.IntegrityError:
        print("⚠️ Erreur : Un utilisateur avec cet identifiant ou cet email existe déjà.")
    except sqlite3.OperationalError as e:
        print(f"❌ Erreur de base de données : {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    create_admin()