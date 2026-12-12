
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