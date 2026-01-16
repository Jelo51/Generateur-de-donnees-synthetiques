from abc import ABC, abstractmethod
import pandas as pd
import numpy as np
from faker import Faker
import json
import random

# Instance globale de Faker pour la performance
fake = Faker('fr_FR')

class FieldGeneratorStrategy(ABC):
    """
    Classe Mère Abstraite (Abstract Base Class).
    Elle impose une structure stricte : chaque générateur DOIT avoir une méthode generate.
    """
    def __init__(self, params: dict):
        self.params = params

    @abstractmethod
    def generate(self, size: int) -> list:
        """Génère une liste de données de taille 'size'."""
        pass

# --- Implémentations Concrètes (Héritage) ---

class FakerStrategy(FieldGeneratorStrategy):
    """Utilise la librairie Faker via le nom du provider."""
    def generate(self, size: int) -> list:
        provider_name = self.params.get('provider', 'bothify')
        # On récupère dynamiquement la méthode de faker (ex: fake.name(), fake.email())
        generator_func = getattr(fake, provider_name) 
        return [generator_func() for _ in range(size)]

class NumericStrategy(FieldGeneratorStrategy):
    """Génère des nombres (entiers ou flottants) avec NumPy."""
    def generate(self, size: int) -> list:
        min_val = self.params.get('min', 0)
        max_val = self.params.get('max', 100)
        # Ici on pourrait ajouter une logique pour des distribution normales (Gaussienne)
        return np.random.randint(min_val, max_val + 1, size=size).tolist()

class CategoryStrategy(FieldGeneratorStrategy):
    """Choisit des valeurs parmi une liste définie, avec pondération optionnelle."""
    def generate(self, size: int) -> list:
        choices = self.params.get('choices', [])
        weights = self.params.get('weights', None) # Probabilités (ex: [0.8, 0.2])
        return np.random.choice(choices, size=size, p=weights).tolist()

class DateStrategy(FieldGeneratorStrategy):
    """Génère des dates aléatoires entre deux bornes."""
    def generate(self, size: int) -> list:
        start_str = self.params.get('start', '-1y')
        end_str = self.params.get('end', 'now')
        
        # Astuce : utiliser Faker pour les dates est souvent plus simple que datetime pur
        return [fake.date_between(start_date=start_str, end_date=end_str) for _ in range(size)]

class UUIDStrategy(FieldGeneratorStrategy):
    def generate(self, size: int) -> list:
        return [fake.uuid4() for _ in range(size)]

# --- Factory pour instancier la bonne classe ---

class StrategyFactory:
    """Factory Pattern pour mapper le nom du type dans Excel vers la classe Python."""
    @staticmethod
    def get_strategy(type_name: str, params: dict) -> FieldGeneratorStrategy:
        strategies = {
            'faker': FakerStrategy,
            'numeric': NumericStrategy,
            'category': CategoryStrategy,
            'date': DateStrategy,
            'uuid': UUIDStrategy
        }
        
        if type_name not in strategies:
            raise ValueError(f"Type de générateur inconnu : {type_name}")
            
        return strategies[type_name](params)