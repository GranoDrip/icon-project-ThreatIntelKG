"""
Libreria di utility condivise per l'addestramento, la valutazione delle metriche
(Precision, Recall, F1-Score, tempi), il salvataggio delle tabelle/grafici (plots/)
e la serializzazione dei modelli (models/).
"""
import json
import time
from typing import Any

import pandas as pd
from sklearn.metrics import classification_report, f1_score, precision_score, recall_score
from sklearn.model_selection import StratifiedKFold

from plots.plotting import (
    DEFAULT_OUTPUT_PATH as PLOTS_DIR,
    plot_metrics_per_fold,
    plot_metrics_summary,
    plot_training_times,
)
from src.classifiers.base_classifier import BaseClassifier
from src.utils import (
    CLEAN_DATASET_PATH,
    FEATURE_SELECTION_OUTPUT_DIR,
    MODELS_DIR,
    RANDOM_STATE,
    generate_train_test,
)


def train_model_cv(
    classifier_cls: type[BaseClassifier],
    n_splits: int = 5,
    **params: Any,
) -> pd.DataFrame:
    """Addestra, valuta e salva un classificatore su tutti i fold della Stratified K-Fold CV.

    Args:
        classifier_cls: Classe del modello da istanziare (es. KNNClassifier).
        n_splits: Numero di fold per la cross-validation. Default: 5.
        **params: Iperparametri passati al costruttore del modello.

    Returns:
        DataFrame con Precision, Recall, F1 (macro) e tempi per ogni fold.
    """
    with open(FEATURE_SELECTION_OUTPUT_DIR / "selected_features.json", "r", encoding="utf-8") as f:
        selected_features = json.load(f)

    df = pd.read_parquet(CLEAN_DATASET_PATH)
    X = df[selected_features]
    y = df["Label"]

    skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=RANDOM_STATE)
    results: list[dict[str, Any]] = []

    for fold, (train_idx, test_idx) in enumerate(skf.split(X, y)):
        print(f"\n--- FOLD {fold} ---", flush=True)
        X_train, y_train, X_test, y_test = generate_train_test(X, y, train_idx, test_idx)

        clf = classifier_cls(**params)
        train_time = clf.train(X_train, y_train)

        print(f"[{clf.name}] Avvio predict su {len(X_test)} righe (fold {fold})...", flush=True)
        t0 = time.perf_counter()
        y_pred = clf.model.predict(X_test)
        predict_time = time.perf_counter() - t0
        print(f"[{clf.name}] Predict completato in {predict_time:.2f}s", flush=True)

        precision = precision_score(y_test, y_pred, average="macro", zero_division=0)
        recall = recall_score(y_test, y_pred, average="macro", zero_division=0)
        f1 = f1_score(y_test, y_pred, average="macro", zero_division=0)

        print(
            f"[{clf.name}] Fold {fold} -> Precision: {precision:.4f} | "
            f"Recall: {recall:.4f} | F1 Macro: {f1:.4f} | Train: {train_time:.2f}s",
            flush=True,
        )
        print(classification_report(y_test, y_pred, zero_division=0))

        clf.save(MODELS_DIR / f"{clf.name.lower()}_fold_{fold}.joblib")

        results.append(
            {
                "model": clf.name,
                "fold": fold,
                "precision": precision,
                "recall": recall,
                "f1": f1,
                "train_time_s": train_time,
                "predict_time_s": predict_time,
            }
        )

    results_df = pd.DataFrame(results)
    print(f"\n=== RIEPILOGO {results_df['model'].iloc[0]} ({n_splits} fold) ===", flush=True)
    for col in ("precision", "recall", "f1", "train_time_s", "predict_time_s"):
        print(
            f"  {col}: media={results_df[col].mean():.6f}, varianza={results_df[col].var(ddof=1):.6f}",
            flush=True,
        )
    print(f"  Tempo totale addestramento: {results_df['train_time_s'].sum():.2f}s\n", flush=True)

    return results_df


def summarize_metrics(fold_df: pd.DataFrame) -> pd.DataFrame:
    """Calcola media e varianza (sui fold) di Precision, Recall, F1 e tempi per ciascun modello."""
    summary_rows: list[dict[str, Any]] = []
    for model, group in fold_df.groupby("model", sort=False):
        summary_rows.append(
            {
                "model": model,
                "precision_mean": group["precision"].mean(),
                "precision_var": group["precision"].var(ddof=1),
                "recall_mean": group["recall"].mean(),
                "recall_var": group["recall"].var(ddof=1),
                "f1_mean": group["f1"].mean(),
                "f1_var": group["f1"].var(ddof=1),
                "train_time_mean_s": group["train_time_s"].mean(),
                "train_time_var_s": group["train_time_s"].var(ddof=1),
                "train_time_total_s": group["train_time_s"].sum(),
                "predict_time_mean_s": group["predict_time_s"].mean(),
                "predict_time_total_s": group["predict_time_s"].sum(),
            }
        )
    return pd.DataFrame(summary_rows)


def run_all_models() -> None:
    """Addestra tutti i modelli (ID3, RF, KNN), salva tabelle CSV e genera i grafici in plots/."""
    from src.classifiers.train_id3 import ID3Classifier
    from src.classifiers.train_knn import KNNClassifier
    from src.classifiers.train_rf import RFClassifier

    all_results = [
        train_model_cv(ID3Classifier),
        train_model_cv(RFClassifier),
        train_model_cv(KNNClassifier, n_neighbors=5),
    ]

    fold_df = pd.concat(all_results, ignore_index=True)
    summary_df = summarize_metrics(fold_df)

    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    fold_csv = PLOTS_DIR / "metrics_per_fold.csv"
    summary_csv = PLOTS_DIR / "metrics_summary.csv"
    fold_df.to_csv(fold_csv, index=False)
    summary_df.to_csv(summary_csv, index=False)
    print(f"Tabelle salvate in {fold_csv} e {summary_csv}", flush=True)

    plot_metrics_per_fold(fold_df)
    plot_metrics_summary(summary_df)
    plot_training_times(summary_df)


if __name__ == "__main__":
    run_all_models()
