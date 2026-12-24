# Cyber Threat Intelligence Reasoner
Hybrid ML & Knowledge Graph Cyber Threat Intelligence system - ICon Project (2026–2027).

## Descrizione del progetto
Prototipo di Knowledge-Based System per la sicurezza informatica che integra classificatori supervisionati con un'ontologia OWL e interrogazioni SPARQL.
Rileva attacchi di rete sul dataset **CIC-IDS2017** tramite Machine Learning e collega le predizioni a tecniche, tattiche e contromisure **MITRE ATT&CK** mediante Knowledge Graph.

## Prerequisiti
- **Python** >= 3.13
- **uv** (gestione dei pacchetti e ambiente virtuale)

## Installazione e Setup
```bash
# Clona la repository
git clone https://github.com/GranoDrip/icon-project-TheatIntelKG
cd icon-project-TheatIntelKG

# Installa le dipendenze e crea l'ambiente virtuale
uv sync

# Scarica automaticamente il dataset CIC-IDS2017 tramite kagglehub
uv run .\data\get_dataset.py
```

## Pipeline completa
1. **Preprocessing del dataset**:
   ```bash
   uv run -m data.preprocessing
   ```
2. **Feature selection**:
   ```bash
   uv run -m data.feature_selection
   ```
3. **Addestramento e valutazione dei modelli** (ID3, Random Forest, KNN su 5-Fold Stratified CV, con salvataggio di modelli, tabelle CSV e grafici in `plots/`):
   ```bash
   uv run -m src.evaluation
   ```
4. **Popolamento e interrogazione del Knowledge Graph** (sui dati di esempio in `data/predictions.csv`):
   ```bash
   uv run -m ontology.build_kg
   uv run -m ontology.query_kg
   ```

## Come lanciare la demo
Dopo aver eseguito preprocessing, feature selection e addestramento (almeno `models/rf_fold_0.joblib` presente):
```bash
uv run python main.py
```
La demo carica alcuni campioni di test mai visti dal modello Random Forest (fold 0), li classifica con il relativo *confidence score*, popola un Knowledge Graph di esempio (`ontology/demo_kg.owl`) e apre un menu da terminale per vedere tattica, tecnica e contromisure MITRE ATT&CK associate a ciascun flusso (premi `a` per il report completo o `0` per uscire).

## Struttura principale
- `data/`: script di download, preprocessing, feature selection e mapping MITRE ATT&CK
- `src/`: classificatori (`ID3`, `RF`, `KNN`), utilità di bilanciamento e valutazione CV
- `models/`: modelli addestrati per fold (`.joblib`)
- `plots/`: funzioni di visualizzazione, tabelle CSV e grafici PNG
- `ontology/`: schema OWL, popolamento del KG e query SPARQL
- `docs/`: documentazione del progetto (`docs/documentazione.md`)
- `main.py`: demo interattiva da terminale
