
import pandas as pd
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

DEFAULT_OUTPUT_PATH = Path("plots")

def plot_pesi_feature(weights_df: pd.DataFrame, output_path: Path = DEFAULT_OUTPUT_PATH) -> None:
    """Genera e salva un grafico a barre orizzontali con i pesi delle top feature per attacco."""
    attacks = weights_df["Attack"].unique()
    n_attacks = len(attacks)
    cols = 3
    rows = int(np.ceil(n_attacks / cols))

    fig, axes = plt.subplots(rows, cols, figsize=(16, 3.8 * rows), constrained_layout=True)
    axes = np.array(axes).reshape(-1)

    for idx, attack in enumerate(attacks):
        ax = axes[idx]
        subset = weights_df[weights_df["Attack"] == attack].sort_values("Weight", ascending=True)
        ax.barh(subset["Feature"], subset["Weight"], color="#2b5c8f")
        ax.set_title(attack, fontsize=11, fontweight="bold")
        ax.set_xlabel("Peso (|Media Std| × RF Importance)", fontsize=9)
        ax.tick_params(axis="y", labelsize=9)
        ax.grid(axis="x", linestyle="--", alpha=0.5)

    # Nasconde eventuali subplot vuoti
    for idx in range(n_attacks, len(axes)):
        axes[idx].set_visible(False)

    fig.suptitle("Top Feature selezionate per classe di attacco (CICIDS2017)", fontsize=14, fontweight="bold")
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_metrics_per_fold(fold_df: pd.DataFrame, output_path: Path = DEFAULT_OUTPUT_PATH / "images") -> None:
    """Genera un grafico con Precision, Recall e F1 per ogni fold di ciascun modello."""
    output_path = Path(output_path)
    output_path.mkdir(parents=True, exist_ok=True)

    models = fold_df["model"].unique()
    metrics = [("precision", "Precision"), ("recall", "Recall"), ("f1", "F1-Score")]

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8), sharey=True)
    for ax, (col, label) in zip(axes, metrics):
        for model in models:
            subset = fold_df[fold_df["model"] == model].sort_values("fold")
            ax.plot(subset["fold"], subset[col], marker="o", linewidth=2, label=model)
        ax.set_title(f"{label} (Macro) per fold", fontsize=11, fontweight="bold")
        ax.set_xlabel("Fold")
        ax.set_xticks(sorted(fold_df["fold"].unique()))
        ax.set_ylim(0, 1.05)
        ax.grid(axis="y", linestyle="--", alpha=0.5)
        ax.legend()

    axes[0].set_ylabel("Punteggio")
    fig.suptitle("Metriche per fold (5-Fold Stratified CV)", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(output_path / "metrics_per_fold.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_metrics_summary(summary_df: pd.DataFrame, output_path: Path = DEFAULT_OUTPUT_PATH / "images") -> None:
    """Genera un grafico a barre con media e deviazione standard (da varianza) sui 5 fold."""
    output_path = Path(output_path)
    output_path.mkdir(parents=True, exist_ok=True)

    models = summary_df["model"].tolist()
    x = np.arange(len(models))
    width = 0.25

    metrics = [
        ("precision_mean", "precision_var", "Precision", "#2b5c8f"),
        ("recall_mean", "recall_var", "Recall", "#4c956c"),
        ("f1_mean", "f1_var", "F1-Score", "#d97706"),
    ]

    fig, ax = plt.subplots(figsize=(10, 5.5))
    for i, (mean_col, var_col, label, color) in enumerate(metrics):
        means = summary_df[mean_col].to_numpy()
        stds = np.sqrt(summary_df[var_col].fillna(0).to_numpy())
        bars = ax.bar(x + (i - 1) * width, means, width, yerr=stds, capsize=4, label=label, color=color)
        for bar, mean, std in zip(bars, means, stds):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + std + 0.015,
                f"{mean:.3f}",
                ha="center",
                va="bottom",
                fontsize=8,
            )

    ax.set_xticks(x)
    ax.set_xticklabels(models)
    ax.set_ylim(0, 1.12)
    ax.set_ylabel("Punteggio medio (Macro)")
    ax.set_title("Confronto modelli: media ± std sui 5 fold", fontsize=13, fontweight="bold")
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    ax.legend()

    fig.tight_layout()
    fig.savefig(output_path / "metrics_summary.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_training_times(summary_df: pd.DataFrame, output_path: Path = DEFAULT_OUTPUT_PATH / "images") -> None:
    """Genera un grafico a barre con il tempo medio e totale di addestramento per modello."""
    output_path = Path(output_path)
    output_path.mkdir(parents=True, exist_ok=True)

    models = summary_df["model"].tolist()
    x = np.arange(len(models))
    width = 0.35

    fig, ax = plt.subplots(figsize=(8.5, 5))
    bars_mean = ax.bar(x - width / 2, summary_df["train_time_mean_s"], width, label="Medio per fold (s)", color="#2b5c8f")
    bars_total = ax.bar(x + width / 2, summary_df["train_time_total_s"], width, label="Totale 5 fold (s)", color="#7b2cbf")

    for bars in (bars_mean, bars_total):
        for bar in bars:
            val = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                val + 0.08,
                f"{val:.2f}s",
                ha="center",
                va="bottom",
                fontsize=8,
            )
    ax.set_ylim(0, summary_df["train_time_total_s"].max() * 1.15)

    ax.set_xticks(x)
    ax.set_xticklabels(models)
    ax.set_ylabel("Tempo (secondi)")
    ax.set_title("Tempi di addestramento per modello", fontsize=13, fontweight="bold")
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    ax.legend()

    fig.tight_layout()
    fig.savefig(output_path / "training_times.png", dpi=200, bbox_inches="tight")
    plt.close(fig)