import pandas as pd
import json
from .generators import StrategyFactory

class SyntheticDataGenerator:
    """
    Classe principale responsable de l'orchestration.
    Lit la configuration et assemble le DataFrame.
    """
    def __init__(self, config_path: str):
        self.config_path = config_path
        self.schema = self._load_schema()

    def _load_schema(self) -> pd.DataFrame:
        """Charge le fichier Excel et prépare les paramètres."""
        try:
            df = pd.read_excel(self.config_path)
            # Nettoyage basique
            df.columns = [c.strip() for c in df.columns]
            return df
        except Exception as e:
            raise FileNotFoundError(f"Impossible de lire le fichier de config : {e}")

    def generate_dataset(self, num_rows: int) -> pd.DataFrame:
        """
        Boucle sur chaque ligne de la config pour générer les colonnes une par une.
        """
        print(f"🚀 Démarrage de la génération de {num_rows} lignes...")
        generated_data = {}

        for _, row in self.schema.iterrows():
            col_name = row['NomColonne']
            gen_type = row['TypeGenerator']
            
            # Gestion robuste du JSON
            try:
                params = json.loads(row['Params']) if isinstance(row['Params'], str) else {}
            except json.JSONDecodeError:
                print(f"⚠️ Erreur JSON pour la colonne {col_name}, utilisation des params vides.")
                params = {}

            # Appel à la Factory (Magie POO)
            strategy = StrategyFactory.get_strategy(gen_type, params)
            generated_data[col_name] = strategy.generate(num_rows)
            
            print(f"  ✅ Colonne '{col_name}' générée ({gen_type})")

        return pd.DataFrame(generated_data)