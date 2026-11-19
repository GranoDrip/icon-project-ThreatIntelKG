# TITOLO

## Gruppo di lavoro

- **DE MARZO ALESSANDRO** 
	- **MAT**: 828504
	- a.demarzo23@studenti.uniba.it
- **DELL'AQUILA GIOVANNI LUCA**
	- **MAT**: 825351
	- g.dellaquila18@studenti.uniba.it
- **CASAMASSIMA DOMENICO**
	- **MAT**:
	- d.casamassima14@studenti.uniba.it

**REPOSITORY DEL PROGETTO**:
`https://github.com/GranoDrip/` -- [Link Diretto](https://github.com/GranoDrip/progetto-icon)
**Anno Accademico**: *2026/2027*

---
## Introduzione

**Dominio di interesse**
Il dominio applicativo del progetto è la **Cybersecurity** e la **Cyber Threat Intelligence**.
Nello specifico, il sistema si concentra su:
- Identificazione, 
- Classificazione 
- Analisi 
Delle minacce informatiche a partire dal traffico di rete, sfruttando basi di conoscenza di dominio per arricchire il contesto di sicurezza.

**Sommario del KBS**
Il progetto mira a realizzare un **prototipo di Knowledge-Based System** (*KBS*) ibrido capace di **analizzare** il traffico di rete, **riconoscere** possibili attacchi informatici e **ricavare informazioni** contestuali **aggiuntive**. 
Il KBS integra le predizioni derivanti da modelli di classificazione statistica con una rappresentazione simbolica della conoscenza strutturata. 
Questo approccio permette di rilevare l'anomalia e di collegare gli attacchi a specifiche tattiche e tecniche conosciute, spiegando le conclusioni prodotte e suggerendo contromisure adeguate, dimostrando un vantaggio qualitativo rispetto all'uso di approcci puramente data-driven.

**Elenco argomenti di interesse**
Il sistema integra concretamente i seguenti tre argomenti tratti da diverse sezioni del programma:
 1. **Apprendimento Supervisionato:** (Rif. **Cap. 7-8** del testo base) per l'addestramento di modelli predittivi atti a classificare il traffico di rete. 
 2. **Knowledge Graph e Ontologie:** (Rif. **Cap. 16**) per la modellazione e la rappresentazione strutturata del dominio della CTI (vulnerabilità, attori, tattiche, tecniche). 
 3. **Rappresentazione di Individui e Relazioni / Ragionamento:** (Rif. **Cap. 15**) per l'interrogazione della base di conoscenza (SPARQL) e l'applicazione di regole logiche volte a dedurre nuova conoscenza.
 ---
## Argomento 1: Apprendimento supervisionato

**Sommario**
Per identificare le minacce nel traffico di rete, il sistema sfrutta tecniche di Apprendimento Supervisionato applicate al dataset **CIC-IDS2017**. 
L'**obiettivo** è **addestrare** e **confrontare** diversi **modelli predittivi** per distinguere il traffico benevolo dai pattern di attacco, fornendo gli *insight* iniziali (la predizione del tipo di attacco) che verranno poi passati al modulo simbolico.

**Strumenti utilizzati**:
- Librerie standard per il Machine Learning in Python: 
	- `scikit-learn` (Random Forest, Decision Tree, SVM), 
	- `xgboost` (XGBoost)
	- `PyTorch` (Neural Networks). 
- Librerie per la manipolazione dati: `pandas`, `numpy`. 

**Decisioni di Progetto**:
- **Preparazione Dati:** I dati subiscono un processo di **pulizia**. Si applicano tecniche di *feature selection* per ridurre le dimensioni e ottimizzare i tempi di training.
- **Gestione dello sbilanciamento:** Considerata la natura del traffico di rete (prevalentemente benevolo), viene applicato il bilanciamento delle classi (es. SMOTE o class weights) durante l'addestramento. 
- **Configurazione:** Vengono effettuati test di *Hyperparameter tuning* (es. Grid Search) per definire parametri come la profondità massima per gli alberi o il learning rate per XGBoost/NN. 

**Valutazione**: La valutazione dei modelli viene condotta mediante una rigorosa *K-fold cross-validation*. Le metriche registrate e discusse includono Accuracy, Precision, Recall e F1-score (quest'ultima essenziale dato lo sbilanciamento delle classi), oltre ai tempi di addestramento e inferenza. I risultati quantitativi (riportati in tabelle con media e deviazione standard) determinano quale algoritmo fornisce la base migliore per l'integrazione nel KBS.

---
## Sezione Argomento 2: Knowledge Graph e Ontologie 

**Sommario** La conoscenza di dominio è formalizzata attraverso un'ontologia scritta in OWL. L'ontologia modella entità fondamentali della Cybersecurity (Attacco, Vulnerabilità, Tecnica, Tattica, Attore Malevolo, Contromisura) ed è popolata utilizzando il framework MITRE ATT&CK (ed eventualmente NVD/CVE per le vulnerabilità). Le predizioni del modello ML vengono mappate come istanze all'interno di questo Knowledge Graph. 

**Strumenti utilizzati** 
* **Protégé:** Per la progettazione visiva e la definizione dello schema dell'ontologia OWL.
* **OWL (Web Ontology Language):** Come standard di rappresentazione. 
* **Librerie Python (es. RDFLib o Owlready2):** Per la manipolazione e l'interfacciamento programmatico tra il codice e l'ontologia.

**Decisioni di Progetto**

* **Design dell'Ontologia:** Si è scelto di estrarre un sottoinsieme rilevante di MITRE ATT&CK per mantenere il sistema trattabile computazionalmente e rispettare i limiti di tempo (25 ore/studente), mappando specificamente le categorie di attacco presenti nel dataset CIC-IDS2017 verso le corrispondenti tecniche MITRE. 

* **Integrazione Dati:** Il sistema astrae l'output del classificatore ML istanziando un nodo "Attacco_Rilevato" e collegandolo alle classi concettuali dell'ontologia.

**Valutazione** La valutazione della componente ontologica si basa su metriche strutturali: numero di classi, istanze (entità) e relazioni generate. Si valuta la consistenza logica della Knowledge Base (verificando l'assenza di contraddizioni tramite un reasoner in fase di build) e la completezza della rappresentazione rispetto al dominio degli attacchi gestiti.

---
## Sezione Argomento 3: Ragionamento e Deduzione Automatica

**Sommario**
L'ultimo modulo del KBS consiste in un motore di ragionamento (Reasoner) in grado di analizzare la Knowledge Base popolata per derivare informazioni implicite. Ricevendo il tipo di attacco dal modulo ML, il sistema interroga il grafo per dedurre tattiche, spiegare la natura della minaccia e suggerire contromisure proattive, implementando regole logiche personalizzate.

**Strumenti utilizzati**
*   **Reasoner semantico:** Pellet, HermiT (integrati in Protégé/Owlready2) o motori basati su regole (es. Apache Jena).
*   **SPARQL:** Linguaggio per l'interrogazione del Knowledge Graph.

**Decisioni di Progetto**
*   **Regole Logiche (SWRL o custom rules):** Sono state definite regole per l'inferenza automatica. Ad esempio: *SE Rilevato(Attacco_X) E Realizza(Attacco_X, Tecnica_Y) E MitigatoDa(Tecnica_Y, Contromisura_Z) ALLORA Suggerisci(Contromisura_Z)*.
*   **Pipeline Ibrida:** È stato implementato un flusso in cui il dato passa dal dominio continuo/statistico (traffico -> predizione ML) al dominio discreto/simbolico (predizione -> reasoning logico).

**Valutazione**
Si valuta sperimentalmente il contributo del sistema ibrido rispetto al semplice classificatore ML. Vengono esaminati:
*   La qualità e la pertinenza delle inferenze prodotte (misurata tramite casi d'uso qualitativi e spiegazioni generate).
*   I tempi di latenza introdotti dal motore di ragionamento.
*   Il grado di *Explainability*: quanto il sistema sia capace di giustificare la classificazione ML collegandola alla conoscenza di base consolidata (MITRE).

