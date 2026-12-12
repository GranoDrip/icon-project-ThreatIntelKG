# Cyber Threat Intelligence Reasoner
Hybrid ML & Knowledge Graph Cyber Threat Intelligence system - ICon Project (2026–2027).

## Descrizione del progetto
Prototipo di Knowledge-Based System per la sicurezza informatica che integra classificatori con un'ontologia OWL e ragionamento automatico.
Rileva attacchi di rete tramite Machine Learning e deduce tecniche MITRE ATT&CK e contromisure mediante Knowledge Graph

## Prerequisiti
- **Python** >= 3.13
- **uv** (Gestione dei pacchetti)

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

## Azioni da seguire
1. Dopo aver scaricato il dataset eseguire il **preprocessing**
2. Eseguire feature selection con: 	`uv run -m data.feature_selection`
3. 
