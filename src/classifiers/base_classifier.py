""""""

from abc import ABC,abstractmethod
import time
import numpy as np
# metriche di valutazione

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
        self.model = self._build_model(**params)

    @abstractmethod
    def _build_model(self,**params):
        """Istanzia e restituisce il modello concreto con gli iperparametri forniti."""
        pass

    def train(self,X_test,y_test) -> float:
        """Addestra il modello sui dati forniti e restituisce il tempo impiegato (s)."""
        pass

    def evaluation():
        pass