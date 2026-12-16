"""
Funzioni di utilità condivise tra i moduli del progetto.

Risoluzione dei percorsi principali (root, data, models, plots, ontology).
Creazione automatica delle directory di output.
Salvataggio e caricamento degli artefatti.
impostazione del seed per la riprodurre gli esperimenti.
"""

from pathlib import Path

# --- COSTANTI GENERICHE ---

"""Seed di casualità"""
RANDOM_STATE = 67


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

# --- ---

