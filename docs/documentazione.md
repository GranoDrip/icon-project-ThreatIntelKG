# Cyber Threat Intelligence Reasoner (TheatIntelKG)

## Gruppo di lavoro

- **DE MARZO ALESSANDRO**
  - **MAT**: 828504
  - a.demarzo23@studenti.uniba.it
- **DELL'AQUILA GIOVANNI LUCA**
  - **MAT**: 825351
  - g.dellaquila18@studenti.uniba.it
- **CASAMASSIMA DOMENICO**
  - **MAT**: 825650
  - d.casamassima14@studenti.uniba.it

**Repository del progetto**: [https://github.com/GranoDrip/icon-project-TheatIntelKG](https://github.com/GranoDrip/icon-project-TheatIntelKG)

**Anno Accademico**: *2026/2027*

---

## Introduzione

### Dominio di interesse

Il dominio applicativo del progetto è la **Cybersecurity**, in particolare la **Cyber Threat Intelligence (CTI)** e i sistemi di **Intrusion Detection (IDS)**. Il sistema si occupa di identificare e classificare possibili attacchi informatici a partire dai flussi di traffico di rete, collegandoli a una base di conoscenza strutturata per ottenere informazioni utili alla risposta e alla mitigazione.

### Sommario del KBS

Il progetto realizza un prototipo di **Knowledge-Based System (KBS)** ibrido che unisce una componente statistica di Machine Learning e una componente simbolica basata su Ontologia OWL e Knowledge Graph:

1. un modulo di classificazione analizza le caratteristiche di rete e predice l'eventuale tipo di attacco (con relativo *confidence score*);
2. il risultato viene collegato al Knowledge Graph costruito a partire da un sottoinsieme del framework **MITRE ATT&CK**;
3. tramite query **SPARQL**, il sistema risale alle tecniche, alle tattiche e alle possibili contromisure difensive associate all'attacco rilevato.

### Elenco degli argomenti di interesse

Il progetto integra tre argomenti tratti da sezioni diverse del programma del corso:

1. **Apprendimento Supervisionato** (rif. **Cap. 7–8** del testo base): preparazione del dataset, selezione delle feature e confronto tra classificatori supervisionati per il rilevamento degli attacchi.
2. **Knowledge Graph e Ontologie** (rif. **Cap. 16**): progettazione in OWL di uno schema di dominio e popolamento del grafo con le mappature MITRE ATT&CK.
3. **Rappresentazione di Individui e Relazioni / Interrogazione e Ragionamento** (rif. **Cap. 15**): esecuzione di query SPARQL sul Knowledge Graph per derivare tecniche, tattiche e contromisure a partire dai flussi classificati.

---

## Argomento 1: Apprendimento Supervisionato

### Sommario

Per classificare il traffico di rete è stato utilizzato il dataset pubblico **CIC-IDS2017** introdotto da Sharafaldin, Lashkari e Ghorbani (2018) [1]. Il dataset raccoglie cinque giorni di traffico etichettato (benevolo e malevolo) con oltre 80 feature estratte a livello di flusso tramite CICFlowMeter, coprendo attacchi moderni come DoS, DDoS, PortScan, Brute Force, Web Attack (XSS, SQL Injection), Infiltration, Heartbleed e Botnet.

L'obiettivo di questo modulo è addestrare e confrontare tre classificatori supervisionati (**ID3**, **Random Forest** e **KNN**) per distinguere il traffico `BENIGN` dalle 14 classi di attacco presenti, così da individuare il modello più adatto da integrare nel KBS.

### Strumenti utilizzati

- **`pandas`**, **`numpy`** e **`pyarrow`**: caricamento, pulizia, gestione dei duplicati e salvataggio in formato `parquet` (`data/preprocessing.py`).
- **`scikit-learn`** [2]: feature selection (`RandomForestRegressor`), scaling (`StandardScaler`, `RobustScaler`), validazione (`StratifiedKFold`), modelli (`DecisionTreeClassifier`, `RandomForestClassifier`, `KNeighborsClassifier`) e metriche di valutazione.
- **`imbalanced-learn`**: bilanciamento delle classi mediante `RandomUnderSampler` e `SMOTE` (`src/utils.py`).
- **`joblib`** e **`matplotlib`**: serializzazione dei modelli in `models/` e generazione dei grafici in `plots/`.

### Decisioni di Progetto

- **Preprocessing**: sono stati uniti i file giornalieri di CIC-IDS2017 togliendo le colonne che non servono a generalizzare (come IP, porte sorgente e timestamp), i valori nulli/infiniti e i duplicati, e sistemando le etichette. Lasciare questi dati avrebbe portato i modelli a imparare a memoria dettagli della rete usata per creare il dataset (*overfitting*) o a dare errori durante l'addestramento. Inoltre il salvataggio in `parquet` rende la lettura più veloce e leggera rispetto ai CSV.
- **Feature selection**: seguendo l'approccio di Sharafaldin et al. [1], abbiamo usato un `RandomForestRegressor` per tenere solo le feature più utili a distinguere i vari attacchi. Usare tutte le oltre 80 feature originali avrebbe rallentato l'addestramento e aggiunto rumore inutile.

![Top feature selezionate per ciascuna classe di attacco](../plots/images/plots.png)

- **Scaling e bilanciamento senza data leakage**: dentro ogni fold sono stati applicati `RobustScaler` (meno influenzato dai valori anomali), undersampling della classe `BENIGN` e `SMOTE` per le classi più rare, agendo **solo sul *training set*** e lasciando intatto il *test set*. Farlo prima della divisione in fold avrebbe causato *data leakage* (cioè metriche falsamente alte); senza bilanciamento, invece, i modelli avrebbero finito per predire quasi sempre `BENIGN`.
- **Scelta dei modelli**: abbiamo confrontato solo **ID3**, **Random Forest (RF)** e **KNN** (`src/classifiers/`) perché nel paper di Sharafaldin et al. [1] sono i tre modelli migliori tra i sette provati (davanti ad AdaBoost, MLP, Naive Bayes e QDA). Così ci siamo concentrati subito sui modelli più efficaci senza perdere tempo su quelli già risultati più deboli sullo stesso dataset. Per riprodurre gli esperimenti è stato usato lo stesso seed (`RANDOM_STATE = 67`) ovunque.

### Valutazione

I modelli sono stati valutati con una **5-Fold Stratified Cross-Validation** (`src/evaluation.py`), salvando ciascun fold in `models/`. Come metriche sono state utilizzate **Precision**, **Recall** e **F1-score** (già adottate in [1]), calcolate qui in versione **macro** per dare lo stesso peso anche alle classi di attacco meno frequenti, insieme ai **tempi di addestramento** e di **predizione**. Per ogni modello sono state calcolate media e varianza campionaria (`ddof=1`) sui 5 fold; i dati completi sono esportati in `plots/metrics_per_fold.csv` e `plots/metrics_summary.csv`.

#### Risultati per fold (Macro)

| Modello | Fold | Precision | Recall | F1-score | Train (s) | Predict (s) |
| --- | :---: | ---: | ---: | ---: | ---: | ---: |
| ID3 | 0 | 0.6661 | 0.8081 | 0.6758 | 0.47 | 0.04 |
| ID3 | 1 | 0.6326 | 0.7877 | 0.6555 | 0.47 | 0.04 |
| ID3 | 2 | 0.6651 | 0.8226 | 0.6940 | 0.46 | 0.04 |
| ID3 | 3 | 0.6101 | 0.8046 | 0.6399 | 0.50 | 0.05 |
| ID3 | 4 | 0.6100 | 0.8199 | 0.6384 | 0.47 | 0.05 |
| RF | 0 | 0.7336 | 0.8330 | 0.7343 | 1.35 | 1.48 |
| RF | 1 | 0.7325 | 0.7657 | 0.7138 | 1.32 | 1.47 |
| RF | 2 | 0.7324 | 0.8142 | 0.7304 | 1.40 | 1.54 |
| RF | 3 | 0.7351 | 0.8131 | 0.7316 | 1.30 | 1.49 |
| RF | 4 | 0.7058 | 0.8213 | 0.7131 | 1.28 | 1.55 |
| KNN | 0 | 0.5488 | 0.7817 | 0.5639 | 0.26 | 7.46 |
| KNN | 1 | 0.5617 | 0.7082 | 0.5783 | 0.26 | 6.51 |
| KNN | 2 | 0.5777 | 0.7390 | 0.5901 | 0.25 | 7.62 |
| KNN | 3 | 0.5430 | 0.7295 | 0.5552 | 0.22 | 7.53 |
| KNN | 4 | 0.5456 | 0.7537 | 0.5614 | 0.24 | 7.94 |

![Metriche per fold (5-Fold Stratified CV)](../plots/images/metrics_per_fold.png)

#### Riepilogo sui 5 fold (media, varianza e tempi)

| Modello | Precision media | Precision var. | Recall media | Recall var. | F1 media | F1 var. | Train medio/fold (s) | Train totale (s) | Predict totale (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **ID3** | 0.6367 | 0.000777 | 0.8086 | 0.000194 | 0.6607 | 0.000573 | 0.47 | 2.37 | 0.22 |
| **RF** | **0.7279** | **0.000154** | **0.8095** | 0.000662 | **0.7246** | **0.000107** | 1.33 | 6.66 | 7.53 |
| **KNN** | 0.5554 | 0.000207 | 0.7424 | 0.000756 | 0.5698 | 0.000200 | **0.25** | **1.23** | 37.07 |

![Confronto modelli: media ± deviazione standard sui 5 fold](../plots/images/metrics_summary.png)

![Tempi di addestramento per modello](../plots/images/training_times.png)

#### Discussione

Dai risultati ottenuti emerge che **Random Forest** è il modello più performante e stabile tra quelli testati, confermando quanto osservato anche da Sharafaldin et al. [1]. **ID3** ottiene prestazioni discrete ed è il più rapido in fase di predizione, mentre **KNN** risulta il più debole sulle metriche macro e il più lento in predizione.

Rispetto ai valori riportati in [1] (calcolati con media *weighted*, influenzata soprattutto dalle classi più frequenti), le nostre medie *macro* risultano più basse perché risentono maggiormente delle classi di attacco con pochi campioni.

---

## Argomento 2: Knowledge Graph e Ontologie

### Sommario

La conoscenza di dominio è formalizzata tramite un'**ontologia OWL** che descrive i flussi di rete classificati e li collega alle corrispondenti **tecniche**, **tattiche** e **contromisure** di un sottoinsieme del framework **MITRE ATT&CK**. In questo modo la semplice etichetta numerica/testuale prodotta dal classificatore viene arricchita con un contesto strutturato.

### Strumenti utilizzati

- **OWL (Web Ontology Language)** [4]: standard per la definizione dello schema ontologico (salvato in formato RDF/XML in `ontology/ontology_schema.owl`).
- **`Owlready2`** [5]: libreria Python usata per definire classi, proprietà, istanze e salvare/caricare il grafo popolato (`ontology/populated_kg.owl`).
- **JSON e CSV**: usati rispettivamente per la mappatura tra le etichette di CIC-IDS2017 e MITRE ATT&CK (`data/mitre_mapping.json`) e per le predizioni in ingresso (`data/predictions.csv`).

### Decisioni di Progetto

- **Schema (`ontology/ontology_schema.py`)**: l'ontologia usa poche classi (`NetworkFlow`, `Attack`, `M_Technique`, `M_Tactic`, `Mitigation`), relazioni e attributi, includendo solo la parte di **MITRE ATT&CK** legata agli attacchi di CIC-IDS2017. Importare tutto MITRE avrebbe reso il grafo troppo pesante e pieno di nodi non collegati al nostro dataset.

![Diagramma delle classi dell'ontologia](images/DiagrammaClassi.png)

- **Popolamento (`ontology/build_kg.py`)**: gli individui duplicati vengono evitati controllandone l'identificativo e i flussi `BENIGN` vengono saltati di default, così il grafo resta piccolo, ordinato e veloce da interrogare.

### Valutazione

Sul Knowledge Graph popolato sono presenti 5 classi, 4 `ObjectProperty`, 4 `DataProperty` e 36 individui complessivi (tutte le 14 categorie di attacco del dataset mappate verso le relative entità MITRE, più i flussi malevoli di esempio).

---

## Argomento 3: Ragionamento e Interrogazione Semantica

### Sommario

Una volta popolato il Knowledge Graph, il modulo di interrogazione permette di risalire automaticamente dalle predizioni del classificatore alle informazioni di sicurezza correlate (tecnica MITRE, tattica di appartenenza, contromisure consigliate e priorità di intervento), rendendo l'output del sistema più leggibile rispetto a una sola etichetta di classe.

### Strumenti utilizzati

- **SPARQL** [6]: linguaggio standard per interrogare grafi RDF/OWL, eseguito tramite `Owlready2` [5].
- **Python (`Owlready2`)**: usato per eseguire le query sul grafo e formattare i risultati in tabelle leggibili a terminale.

### Decisioni di Progetto

In `ontology/query_kg.py` ci sono quattro query principali:
1. trovare tecniche e mitigazioni di un flusso o di un tipo di attacco;
2. contare i flussi rilevati per ogni tattica MITRE;
3. estrarre solo i flussi con confidenza alta per vedere prima gli allarmi più sicuri;
4. trovare le contromisure che coprono più attacchi.

Abbiamo preferito query SPARQL dirette invece di regole più complesse, così il codice resta semplice, veloce e facile da leggere.

### Valutazione

Eseguendo `ontology/query_kg.py` sui dati di esempio (`data/predictions.csv`), le query collegano correttamente i flussi rilevati a tecniche, tattiche e contromisure MITRE ATT&CK, permettendo di filtrare gli allarmi più affidabili e vedere le difese più utili.

Rispetto al solo classificatore ML, questo modulo rende il risultato più comprensibile e utile in pratica. Lo stesso flusso è integrato nella demo interattiva `main.py`, che classifica campioni reali di test con Random Forest, popola il Knowledge Graph (`ontology/demo_kg.owl`) e mostra tattica, tecnica e contromisure MITRE tramite query SPARQL.

---

## Conclusioni

Il progetto realizza un prototipo funzionante di KBS ibrido per la Cyber Threat Intelligence. Nel confronto tra classificatori su CIC-IDS2017, **Random Forest** risulta il modello migliore, in linea con quanto riportato da Sharafaldin et al. [1]. Sul lato simbolico, l'ontologia OWL e le query SPARQL permettono di arricchire le predizioni con tecniche, tattiche e contromisure MITRE ATT&CK, come mostrato nella demo `main.py`.

**Possibili sviluppi futuri**:

- **Estensione della demo**: permettere di caricare file di traffico personalizzati o scegliere il modello da usare (ID3, RF o KNN) invece dei soli campioni di test preimpostati.
- **Rilevamento in *real-time* / *near-real-time***: integrare il sistema con una cattura continua dei pacchetti (es. tramite CICFlowMeter o sniffers come `Scapy`/`tshark`) per estrarre le feature di flusso a finestre temporali, inviare i flussi in streaming al classificatore salvato (preferendo modelli veloci in inferenza come ID3 o RF) e aggiornare in modo incrementale il Knowledge Graph per generare allarmi e contromisure quasi in tempo reale.
- **Altri modelli e tuning**: aggiungere eventualmente **XGBoost** e provare a ottimizzare i parametri dei classificatori.
- **Classi rare**: migliorare le prestazioni sugli attacchi con pochi campioni (`XSS`, `Sql Injection`, `Brute Force`, `Infiltration`).


---

## Bibliografia e Sitografia

[1] Sharafaldin, I., Lashkari, A. H., & Ghorbani, A. A. (2018). *Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization*. In *Proceedings of the 4th International Conference on Information Systems Security and Privacy (ICISSP 2018)*, pp. 108–116. DOI: `10.5220/0006639801080116`.

[2] Pedregosa, F., et al. (2011). *Scikit-learn: Machine Learning in Python*. Journal of Machine Learning Research, 12, 2825–2830.

[3] Canadian Institute for Cybersecurity (UNB) – Dataset CIC-IDS2017: https://www.unb.ca/cic/datasets/ids-2017.html (mirror Kaggle usato per il download: https://www.kaggle.com/datasets/chethuhn/network-intrusion-dataset).

[4] W3C – OWL 2 Web Ontology Language Document Overview: https://www.w3.org/TR/owl2-overview/

[5] Owlready2 Documentation: https://owlready2.readthedocs.io/

[6] W3C – SPARQL 1.1 Query Language: https://www.w3.org/TR/sparql11-query/

[7] MITRE ATT&CK Framework: https://attack.mitre.org/

[8] imbalanced-learn Documentation (SMOTE / RandomUnderSampler): https://imbalanced-learn.org/stable/

[9] D. Poole, A. Mackworth. *Artificial Intelligence: Foundations of Computational Agents* (3rd ed.). Cambridge University Press (rif. Cap. 7–8, 15, 16).
