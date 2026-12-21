"""
    In questo file si esegue il preprocessing del dataset
    eliminando colonne superflue per la featureselection e addestramento dei modelli
    e unendo i molteplici file del dataset in un unico file in formato parquet,
    che è più leggero
"""

import numpy as np
import pandas as pd
from pathlib import Path
from data.get_dataset import get_dataset
from src.utils import RAW_DATASET_PATH,PREPROCESSED_PATH,CLEAN_DATASET_NAME


if not RAW_DATASET_PATH.exists():
    print("Dataset non presente, avvio download...")
    get_dataset()

# Colonne del dataset che non sono d'aiuto per la feature selection
useless_cols = [
    "Flow ID",
    "Source IP",
    "Source Port",
    "Destination IP",
    "Timestamp",
    "Fwd Header Length.1",
]

# Unisce TUTTI i file del dataset ripuliti
dfs = []

for file in RAW_DATASET_PATH.glob("*.csv"):
    df = pd.read_csv(file, encoding="latin1", low_memory=False)
    df.columns = df.columns.str.strip()
    df = df.loc[:, ~df.columns.duplicated()]
    df = df.drop(columns=useless_cols, errors="ignore")

    # Pulisco subito ogni singolo file prima di unirli
    df = df.replace([np.inf, -np.inf], np.nan)
    df = df.dropna()
    dfs.append(df)

porsia = pd.concat(dfs, ignore_index=True)

# Rimuovo il prefisso "Web Attack - " dalle label
porsia["Label"] = (
    porsia["Label"]
    .str.replace(r"^Web Attack\s*[^\x00-\x7F-]*\s*", "", regex=True)
    .str.strip()
)

# Rimuovo eventuali righe con NaN e duplicati
porsia = pd.DataFrame(porsia.dropna().drop_duplicates().reset_index(drop=True))

print("Shape finale:", porsia.shape)
print("Classi presenti:\n", porsia["Label"].value_counts())

# Serializzazione del dataset pulito
PREPROCESSED_PATH.mkdir(parents=True, exist_ok=True)
porsia.to_parquet(PREPROCESSED_PATH / CLEAN_DATASET_NAME, index=False)
