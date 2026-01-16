import pandas as pd
import os

def create_config():
    data = {
        'NomColonne': ['id', 'nom', 'age', 'filiere', 'date_inscription', 'metier_actuel'],
        'TypeGenerator': ['uuid', 'faker', 'numeric', 'category', 'date', 'faker'],
        'Params': [
            '{}',
            '{"provider": "name"}',
            '{"min": 18, "max": 60}', # On élargit jusqu'à 60 ans
            # On ajoute plus de filières
            '{"choices": ["Data Engineer", "Data Analyst", "Cyber Security", "DevOps", "Web Fullstack", "Product Owner", "IA Researcher"], "weights": [0.2, 0.2, 0.15, 0.15, 0.15, 0.1, 0.05]}',
            '{"start": "-3y", "end": "now"}',
            '{"provider": "job"}' # On génère un métier au hasard pour tout le monde (on corrigera ça dans l'enrichissement)
        ]
    }
    
    if not os.path.exists('config'): os.makedirs('config')
    df = pd.DataFrame(data)
    df.to_excel('config/schema_dataset.xlsx', index=False)
    print("✅ Configuration mise à jour avec nouvelles filières et métiers !")

if __name__ == "__main__":
    create_config()