"""
Addestramento e valutazione del classificatore Decision Tree.

1. Caricamento dei dati (processati)
2. Addestramento del Decision Tree
3. Valutazione e serializzazione del modello

"""

import json
import time
import pandas as pd

from sklearn.tree import DecisionTreeClassifier 

