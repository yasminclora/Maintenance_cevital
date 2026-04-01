import sqlite3
import os

def initialiser_bdd():
    # 1. Connexion (Si le fichier n'existe pas, SQLite le crée tout seul)
    conn = sqlite3.connect('maintenance_cevital.db')
    cursor = conn.cursor()

    # 2. Création de la table Utilisateur 
    # On utilise AUTOINCREMENT pour que chaque nouvel utilisateur ait un ID unique
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS utilisateur (
            id_user INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            prenom TEXT NOT NULL,
            date_naissance DATE NOT NULL,
            date_embauche DATE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            identifiant TEXT UNIQUE NOT NULL, 
            mot_de_passe TEXT NOT NULL,
            role TEXT NOT NULL
        )
    ''')

    # 3. Sauvegarder et fermer
    conn.commit()
    conn.close()
    print("Succès : Le fichier 'maintenance_cevital.db' a été créé et la table 'users' est prête !")

# Lancer la création
if __name__ == "__main__":
    initialiser_bdd()