import pandas as pd
from get_dataset import get_dataset
from pathlib import Path
import numpy as np

# Controllo se è presente il dataset
dataset_folder = Path("data/raw")

if not dataset_folder.exists():
    print("Errore: dataset non presente")
    print("Esecuzione del download")
    get_dataset()

# Colonne poco utili per l'apprendimento
useless_cols = ['Flow ID', 'Source IP', 'Destination IP', 'Timestamp'] 

dfs = [] # Dataframes di pandas

for file in dataset_folder.glob("*.csv"):

    df = pd.read_csv(file,encoding='latin1') # Leggo il file

    df.columns = df.columns.str.strip() # Normalizzo i nomi delle COLONNE

    df = df.drop(columns=useless_cols, errors='ignore') # rimuovo le colonne poco utili

    dfs.append(df)

porsia = pd.DataFrame(pd.concat(dfs,ignore_index=True))

#pprint(len(porsia.columns.tolist()))

# Nel dataset sono presenti delle label indicate come Web Attack - ...
# Non ci interessa che sia web, ci interessa capire quale attacco sia quindi tolgo quel pezzo di colonna
porsia['Label'] = porsia['Label'].str.replace(r'^Web Attack\s*[^\x00-\x7F-]*\s*', '', regex=True).str.strip() 

#pprint(porsia['Label'].unique())

porsia = porsia.replace([np.inf, -np.inf], np.nan)

# Rimuovi righe con valori NaN e duplicati
porsia = porsia.dropna().drop_duplicates().reset_index(drop=True)

# Verifica finale
print("Shape finale:", porsia.shape)
print("Valori nulli residui:", porsia.isna().sum().sum())

output_dir = Path("data/processed")
output_dir.mkdir(parents=True, exist_ok=True)
porsia.to_csv(output_dir / "clean_dataset.csv", index=False)
