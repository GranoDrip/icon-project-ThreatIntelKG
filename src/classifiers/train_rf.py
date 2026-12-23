"""
Addestramento e valutazione del classificatore Random Forest.

1. Caricamento dei dati (processati)
2. Addestramento del Random Forest
3. Valutazione e serializzazione del modello

"""

from sklearn.ensemble import RandomForestClassifier
from .base_classifier import BaseClassifier, ModelType
from src.training_evaluation import train_model_cv
from src.utils import RANDOM_STATE


class RFClassifier(BaseClassifier):
    def __init__(self, **params):
        super().__init__(name="RF", **params)

    def _build_model(self, **params) -> ModelType:
        default_params = {
            "n_estimators": 100,
            "max_depth": 20,
            "random_state": RANDOM_STATE,
            "n_jobs": -1,
        }
        default_params.update(params)
        return RandomForestClassifier(**default_params)


if __name__ == "__main__":
    train_model_cv(RFClassifier)
