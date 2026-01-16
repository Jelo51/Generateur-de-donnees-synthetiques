from src.engine import SyntheticDataGenerator
import os

def main():
    # Chemins
    config_file = os.path.join("config", "schema_dataset.xlsx")
    output_file = "etudiants_synthetic.csv"
    
    # Nombre de lignes à générer
    N_ROWS = 1000

    try:
        # 1. Initialisation
        generator = SyntheticDataGenerator(config_file)
        
        # 2. Génération
        df_result = generator.generate_dataset(N_ROWS)
        
        # 3. Sauvegarde
        df_result.to_csv(output_file, index=False)
        
        print("\n" + "="*40)
        print(f"🎉 Succès ! Fichier généré : {output_file}")
        print("="*40)
        print(df_result.head())

    except Exception as e:
        print(f"❌ Une erreur critique est survenue : {e}")

if __name__ == "__main__":
    main()