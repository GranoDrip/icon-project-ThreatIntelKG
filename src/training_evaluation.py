"""
Libreria di utility condivise per l'addestramento, la valutazione delle metriche
(Accuracy, Precision, Recall, F1-Score), il salvataggio dei grafici (plots/)
e la serializzazione dei modelli (models/).
"""
import json
import time
from typing import Any

import pandas as pd
from sklearn.metrics import classification_report, f1_score
from sklearn.model_selection import StratifiedKFold

from src.classifiers.base_classifier import BaseClassifier
from src.utils import (
    CLEAN_DATASET_PATH,
    FEATURE_SELECTION_OUTPUT_DIR,
    MODELS_DIR,
    RANDOM_STATE,
    generate_train_test,
)


def train_model_cv(
    classifier_cls: type[BaseClassifier],
    n_splits: int = 5,
    **params: Any,
) -> None:
    """Addestra, valuta e salva un classificatore su tutti i fold della Stratified K-Fold CV.

    Args:
        classifier_cls: Classe del modello da istanziare (es. KNNClassifier).
        n_splits: Numero di fold per la cross-validation. Default: 5.
        **params: Iperparametri passati al costruttore del modello.
    """
    with open(FEATURE_SELECTION_OUTPUT_DIR / "selected_features.json", "r", encoding="utf-8") as f:
        selected_features = json.load(f)

    df = pd.read_parquet(CLEAN_DATASET_PATH)
    X = df[selected_features]
    y = df["Label"]

    skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=RANDOM_STATE)

    for fold, (train_idx, test_idx) in enumerate(skf.split(X, y)):
        print(f"\n--- FOLD {fold} ---", flush=True)
        X_train, y_train, X_test, y_test = generate_train_test(X, y, train_idx, test_idx)

        clf = classifier_cls(**params)
        clf.train(X_train, y_train)

        print(f"[{clf.name}] Avvio predict su {len(X_test)} righe (fold {fold})...", flush=True)
        t0 = time.perf_counter()
        y_pred = clf.model.predict(X_test)
        print(f"[{clf.name}] Predict completato in {time.perf_counter() - t0:.2f}s", flush=True)

        print(f"F1 Macro (fold {fold}): {f1_score(y_test, y_pred, average='macro', zero_division=0):.4f}")
        print(classification_report(y_test, y_pred, zero_division=0))

        clf.save(MODELS_DIR / f"{clf.name.lower()}_fold_{fold}.joblib")
