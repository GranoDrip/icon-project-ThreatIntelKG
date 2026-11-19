# TODO: Creare dataset per la demo

""" Eseguendo questo file viene salvato sulla macchina
    il dataset completo destinato all'addestramento dei modelli
    che NON viene salvato su Github per via del suo peso

    Il dataset completo viene salvato nella cartella 'raw'
    
    NB: il dataset serve solo per l'addestramento, per la demo verranno estratti
    SOLO dei pezzi dal testing set.
"""

from pathlib import Path
import shutil
import kagglehub

download_path = Path(kagglehub.dataset_download("chethuhn/network-intrusion-dataset"))

raw_dir = Path("./data/raw")
raw_dir.mkdir(parents=True, exist_ok=True)

for csv_file in download_path.glob("*.csv"):
  shutil.copy(csv_file, raw_dir / csv_file.name)

print(f"Dataset spostato in: {raw_dir.resolve()}")