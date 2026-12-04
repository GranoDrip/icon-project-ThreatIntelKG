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

def get_dataset():
    raw_dir = Path("./data/raw")

    if raw_dir.exists() and any(raw_dir.iterdir()):
        print("Dataset presente")
    else:
        raw_dir.mkdir(parents=True, exist_ok=True)

        download_path = Path(kagglehub.dataset_download("chethuhn/network-intrusion-dataset"))

        for csv_file in download_path.glob("*.csv"):
            shutil.move(str(csv_file), str(raw_dir / csv_file.name))

        shutil.rmtree(download_path)

        print(f"Dataset spostato in: {raw_dir.resolve()}")



