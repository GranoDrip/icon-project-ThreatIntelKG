"""
Demo del progetto:

In questo file viene dimostrato il funzionamento del progetto:
1. Caricamento di un campione di traffico
2. Classificazione del traffico (Random Forest, fold 0)
3. Interrogazione dell'Ontologia MITRE ATT&CK con SPARQL per dedurre TTP e contromisure
4. Visualizzazione del report finale
"""

import csv
import json
from pathlib import Path

import joblib
import pandas as pd
from owlready2 import get_ontology
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import RobustScaler

from ontology.build_kg import populate_knowledge_graph
from ontology.query_kg import query_mitigations_for_flow_or_attack
from src.utils import (
    CLEAN_DATASET_PATH,
    FEATURE_SELECTION_OUTPUT_DIR,
    MODELS_DIR,
    RANDOM_STATE,
)

DEMO_CLASSES = [
    "BENIGN",
    "DoS Hulk",
    "DDoS",
    "PortScan",
    "DoS GoldenEye",
    "FTP-Patator",
    "SSH-Patator",
    "Bot",
]
MODEL_PATH = MODELS_DIR / "rf_fold_0.joblib"
MAPPING_PATH = Path("data/mitre_mapping.json")
DEMO_PREDICTIONS_PATH = Path("data/demo_predictions.csv")
DEMO_KG_PATH = Path("ontology/demo_kg.owl")


def load_demo_samples():
    """Carica alcuni campioni reali di test (fold 0), li classifica e popola il KG di demo."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Modello non trovato: {MODEL_PATH}. Esegui prima 'uv run -m src.evaluation'."
        )

    with open(FEATURE_SELECTION_OUTPUT_DIR / "selected_features.json", "r", encoding="utf-8") as f:
        selected_features = json.load(f)

    with open(MAPPING_PATH, "r", encoding="utf-8") as f:
        mitre_mapping = json.load(f)

    print("Caricamento dataset e modello RF (fold 0)...", flush=True)
    df = pd.read_parquet(CLEAN_DATASET_PATH)
    X = df[selected_features]
    y = df["Label"]

    # Ricostruisce lo stesso split e scaler usati per rf_fold_0 (senza data leakage)
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    train_idx, test_idx = next(skf.split(X, y))

    scaler = RobustScaler()
    scaler.fit(X.iloc[train_idx])

    test_df = df.iloc[test_idx]
    sample_indices = []
    for label in DEMO_CLASSES:
        matches = test_df.index[test_df["Label"] == label]
        if len(matches) > 0:
            sample_indices.append(matches[0])

    X_sample = scaler.transform(X.loc[sample_indices])
    y_true = y.loc[sample_indices].tolist()

    model = joblib.load(MODEL_PATH)
    y_pred = model.predict(X_sample)
    probas = model.predict_proba(X_sample).max(axis=1)

    samples = []
    DEMO_PREDICTIONS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(DEMO_PREDICTIONS_PATH, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["flow_id", "predicted_label", "confidence_score"])
        for i, (real_lbl, pred_lbl, conf) in enumerate(zip(y_true, y_pred, probas), start=1):
            flow_id = f"demo_{i:02d}"
            writer.writerow([flow_id, pred_lbl, f"{conf:.4f}"])
            samples.append(
                {
                    "flow_id": flow_id,
                    "true_label": real_lbl,
                    "predicted_label": pred_lbl,
                    "confidence": float(conf),
                    "tactic": mitre_mapping.get(pred_lbl, {}).get("tactic", "-"),
                }
            )

    populate_knowledge_graph(
        mapping_path=MAPPING_PATH,
        predictions_path=DEMO_PREDICTIONS_PATH,
        output_path=DEMO_KG_PATH,
        skip_benign=True,
    )
    onto = get_ontology(str(DEMO_KG_PATH.resolve())).load()
    return samples, onto


def print_report(sample: dict, onto) -> None:
    """Stampa il report per un singolo flusso interrogando il Knowledge Graph."""
    print("\n" + "=" * 55)
    print(f"Flusso:      {sample['flow_id']}")
    print(f"Reale:       {sample['true_label']}")
    print(f"Predetto:    {sample['predicted_label']} (confidenza: {sample['confidence']:.2%})")

    if sample["predicted_label"].upper() == "BENIGN":
        print("Esito:       Traffico regolare, nessuna azione richiesta.")
        return

    iri_prefix = onto.base_iri.rstrip("#/")
    rows = query_mitigations_for_flow_or_attack(
        onto=onto,
        iri_prefix=iri_prefix,
        flow_id=sample["flow_id"],
    )

    print(f"Tattica:     {sample['tactic']}")
    if rows:
        tech_id, tech_name = rows[0][2], rows[0][3]
        mitigations = sorted({f"{r[4]} ({r[5]})" for r in rows if r[4]})
        print(f"Tecnica:     {tech_id} - {tech_name}")
        print(f"Contromisure: {', '.join(mitigations) if mitigations else 'nessuna trovata'}")
    else:
        print("Tecnica:     nessuna mappatura trovata nel Knowledge Graph")


def main() -> None:
    print("=== Cyber Threat Intelligence Reasoner (DEMO) ===\n")
    samples, onto = load_demo_samples()

    while True:
        print("\nCampioni disponibili (dal test set del fold 0):")
        for i, s in enumerate(samples, start=1):
            print(f"  {i}. {s['flow_id']} | reale: {s['true_label']:<14} | predetto: {s['predicted_label']}")
        print("  a. Mostra il report di tutti i campioni")
        print("  0. Esci")

        choice = input("\nScegli un campione: ").strip().lower()
        if choice == "0":
            print("Uscita dalla demo.")
            break
        if choice == "a":
            for s in samples:
                print_report(s, onto)
            continue
        if choice.isdigit() and 1 <= int(choice) <= len(samples):
            print_report(samples[int(choice) - 1], onto)
        else:
            print("Scelta non valida.")


if __name__ == "__main__":
    main()
