""""""

from abc import ABC,abstractmethod
import time
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.pipeline import Pipeline
import joblib
from pathlib import Path

# metriche di valutazione

ModelType = ClassifierMixin | Pipeline

class BaseClassifier(ABC):
    """Classe base astratta per i classificatori della pipeline IDS.

    Definisce l'interfaccia standard per istanziazione, addestramento e predizione
    (etichetta + confidence score).

    Attributes:
        name (str): Identificativo del modello (es. 'RF', 'KNN', 'ID3', 'XGBoost').
        params (dict): Iperparametri passati al costruttore del modello sottostante.
        model (Any): Istanza concreta del classificatore sklearn/xgboost.
    """

    def __init__(self, name: str, **params):
        self.name = name
        self.params = params
        self.model: ModelType = self._build_model(**params)

    @abstractmethod
    def _build_model(self,**params) -> ModelType:
        """Istanzia e restituisce il modello concreto con gli iperparametri forniti."""
        pass

    def train(self,X_train,y_train) -> float:
        """Addestra il modello sui dati forniti e restituisce il tempo impiegato (s)."""
        
        print(f"[{self.name}] Avvio training su {len(X_train)} righe...", flush=True)
        start = time.perf_counter()
        self.model.fit(X_train, y_train)
        elapsed = time.perf_counter() - start
        print(f"[{self.name}] Training completato in {elapsed:.2f}s", flush=True)
        return elapsed

    def evaluation(self, X_test, y_test) -> dict:
        """Qui vengono gestite le funzioni di valutazione"""
        #NOTE: Lo implemento dopo
        pass

    def save(self, path: Path | str) -> None:
        """Salva il modello addestrato su disco."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.model, path)
        print(f"[{self.name}] Modello salvato in {path}", flush=True)

    def load(self, path: Path | str) -> None:
        """Carica un modello salvato da disco."""
        self.model = joblib.load(path)
        print(f"[{self.name}] Modello caricato da {path}", flush=True)