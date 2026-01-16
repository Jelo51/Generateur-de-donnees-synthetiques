import pandas as pd
import numpy as np
import random

def calculate_grade(row):
    """
    Simule une note sur 20 en fonction du profil et de la filière.
    C'est ici qu'on crée la corrélation mathématique.
    """
    # 1. Base de départ (Moyenne standard)
    note = 12.0
    
    # 2. Impact de la Filière (Difficulté)
    difficulty_map = {
        'Web Fullstack': 2,    # Plus facile
        'Product Owner': 1.5,
        'Data Analyst': 0,     # Standard
        'DevOps': -1,
        'Data Engineer': -1.5,
        'Cyber Security': -2.5, # Très dur
        'IA Researcher': -3     # Elite
    }
    note += difficulty_map.get(row['filiere'], 0)
    
    # 3. Impact du Profil / Âge
    # Les jeunes apprennent vite mais manquent parfois de rigueur
    # Les reconversions (plus âgés) sont motivés mais peuvent galérer avec les nouveaux concepts
    if row['profil'] == "Post-Bac (<23 ans)":
        note += random.uniform(-2, 4) # Grande variance (bons et mauvais élèves)
    elif row['profil'] == "Reconversion Junior (23-35 ans)":
        note += random.uniform(-1, 3) # Souvent performants
    else: # Reconversion Senior (>35 ans)
        # Bonus motivation mais malus technique sur les filières très tech
        if row['filiere'] in ['Cyber Security', 'IA Researcher']:
            note -= 1
        else:
            note += 1 # Bonus maturité sur les postes de gestion/orga
            
    # 4. Facteur Aléatoire (Le facteur humain/chance)
    note += np.random.normal(0, 2.5) # Courbe de Gauss (Ecart type 2.5)
    
    # Bornage 0-20
    return max(0, min(20, round(note, 1)))

def enrich():
    print("🧠 Calcul des corrélations et profils...")
    
    # Lecture du fichier brut généré par main.py
    # Note: Adapte le nom des colonnes si besoin selon ton Excel
    df = pd.read_csv("etudiants_synthetic.csv")
    
    # --- 1. CRÉATION DES PROFILS ---
    profils = []
    clean_jobs = []
    
    for _, row in df.iterrows():
        age = row['age']
        original_job = row['metier_actuel']
        
        if age < 23:
            p = "Post-Bac (<23 ans)"
            j = "Étudiant" # On écrase le métier Faker
        elif 23 <= age <= 35:
            p = "Reconversion Junior (23-35 ans)"
            j = original_job # On garde l'ancien métier
        else:
            p = "Reconversion Senior (>35 ans)"
            j = original_job
            
        profils.append(p)
        clean_jobs.append(j)
        
    df['profil'] = profils
    df['metier_avant_formation'] = clean_jobs
    
    # --- 2. GÉNÉRATION DES NOTES (Data Driven) ---
    # On applique la fonction calculate_grade ligne par ligne
    df['note_finale'] = df.apply(calculate_grade, axis=1)
    
    # --- 3. DÉCISION DE VALIDATION ---
    # La réussite est maintenant DIRECTEMENT liée à la note
    df['resultat'] = df['note_finale'].apply(lambda x: "Validé" if x >= 10 else "Échec")
    
    # On ajoute une mention
    def get_mention(note):
        if note < 10: return "Non admis"
        if note < 12: return "Passable"
        if note < 14: return "Assez Bien"
        if note < 16: return "Bien"
        return "Très Bien"

    df['mention'] = df['note_finale'].apply(get_mention)

    # Nettoyage
    df = df.drop(columns=['metier_actuel'], errors='ignore') # On enlève la colonne brute
    
    df.to_csv("etudiants_enriched.csv", index=False)
    print("✅ Données enrichies avec Notes, Profils et Logique Métier !")
    print(df[['age', 'filiere', 'profil', 'note_finale', 'resultat']].head())

if __name__ == "__main__":
    enrich()