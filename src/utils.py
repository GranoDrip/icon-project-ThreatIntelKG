"""
Funzioni di utilità condivise tra i moduli del progetto.

Risoluzione dei percorsi principali (root, data, models, plots, ontology).
Creazione automatica delle directory di output.
Salvataggio e caricamento degli artefatti.
impostazione del seed per la riprodurre gli esperimenti.
"""
from sklearn.preprocessing import RobustScaler
from imblearn.over_sampling import SMOTE
import numpy as np
import pandas as pd
from pathlib import Path
from imblearn.under_sampling import RandomUnderSampler

# --- COSTANTI GENERICHE ---

"""Seed di casualità"""
RANDOM_STATE = 67

"""Directory dove si salveranno i modelli"""
MODELS_DIR = Path("models")

MAX_SAMPLES_PER_CLASS = 5000

# --- PREPROCESSING ---

"""Percorso dell'intero dataset"""
RAW_DATASET_PATH = Path("data/raw")

"""Percorso del dataset dopo il preprocessing"""
PREPROCESSED_PATH = Path("data/processed")

"""Nome del file parquet del dataset processato"""
CLEAN_DATASET_NAME = "clean_dataset.parquet"


# --- FEATURE SELECTION ---

"""Percorso del dataset dopo il preprocessing"""
CLEAN_DATASET_PATH = Path("data/processed/clean_dataset.parquet")

"""Percorso dove vengono salvati i risultati dell'elaborazione delle features"""
FEATURE_SELECTION_OUTPUT_DIR = Path("data/features_selection")

"""Migliori k features selezionate per ogni attacco"""
TOP_K_FEATURES = 4

# --- GENERAZIONE DEL TRAINING-TEST SET ---

def generate_train_test(
    X: pd.DataFrame,
    y: pd.Series,
    train_idx: np.ndarray,
    test_idx: np.ndarray,
    random_state: int = RANDOM_STATE,
    benign_max: int = 50_000,
    attack_max: int = 5_000,
    attack_min: int = 2_000,
) -> tuple[np.ndarray, pd.Series, np.ndarray, pd.Series]:
    """Prepara i set di training e test scalati e bilanciati evitando data leakage.

    Args:
        X: Matrice delle feature (DataFrame).
        y: Vettore delle etichette/classi (Series).
        train_idx: Indici delle righe assegnate al training set.
        test_idx: Indici delle righe assegnate al test set.
        random_state: Seed per garantire la riproducibilità del bilanciamento.
        benign_max: Soglia massima per l'undersampling della classe BENIGN.
        attack_max: Soglia massima per l'undersampling delle classi di attacco.
        attack_min: Soglia minima per l'oversampling (SMOTE) delle classi di attacco.

    Returns:
        Una tupla (X_train, y_train, X_test, y_test).
    """
    X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
    y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

    print(f"[DATA] Scaling su {len(X_train)} righe train / {len(X_test)} test...", flush=True)
    scaler = RobustScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)

    counts = y_train.value_counts()
    under_strategy = {
        c: (benign_max if c == "BENIGN" else attack_max)
        for c, n in counts.items()
        if n > (benign_max if c == "BENIGN" else attack_max)
    }
    if under_strategy:
        print(f"[DATA] Undersampling (BENIGN max {benign_max}, attacchi max {attack_max})...", flush=True)
        under = RandomUnderSampler(sampling_strategy=under_strategy, random_state=random_state)
        X_train, y_train = under.fit_resample(X_train, y_train)

    smote_strategy = {
        c: attack_min
        for c, n in y_train.value_counts().items()
        if c != "BENIGN" and n < attack_min
    }
    if smote_strategy:
        print(f"[DATA] Avvio SMOTE (attacchi min {attack_min})...", flush=True)
        min_class_count = min(y_train.value_counts()[c] for c in smote_strategy)
        k_neighbors = min(5, max(1, min_class_count - 1))
        smote = SMOTE(
            sampling_strategy=smote_strategy,
            k_neighbors=k_neighbors,
            random_state=random_state,
        )
        X_train, y_train = smote.fit_resample(X_train, y_train)

    print(f"[DATA] Bilanciamento completato: {len(X_train)} righe train.", flush=True)

    return X_train, y_train, X_test, y_test
