import numpy as np
import pandas as pd
from pathlib import Path
from get_dataset import get_dataset

# Controllo se è presente il dataset
dataset_folder = Path("data/raw")

if not dataset_folder.exists():
    print("Dataset non presente, avvio download...")
    get_dataset()

useless_cols = [
    "Flow ID",
    "Source IP",
    "Source Port",
    "Destination IP",
    "Timestamp",
    "Fwd Header Length.1",
]

dfs = []

for file in dataset_folder.glob("*.csv"):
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
porsia = porsia.dropna().drop_duplicates().reset_index(drop=True)

print("Shape finale:", porsia.shape)
print("Classi presenti:\n", porsia["Label"].value_counts())

output_dir = Path("data/processed")
output_dir.mkdir(parents=True, exist_ok=True)
porsia.to_parquet(output_dir / "clean_dataset.parquet", index=False)
