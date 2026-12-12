from pathlib import Path
import json
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from plots.plotting import plot_pesi_feature

# --- CONFIGURAZIONE ---

DATA_PATH = Path("data/processed/clean_dataset.parquet")
OUTPUT_DIR = Path("data/features_selection")
TOP_K = 4 
RANDOM_STATE = 67

# ----------------------


def feature_selection() -> None:    

    print("=== CARICAMENTO E SPLIT ===")
    dataset = pd.read_parquet(DATA_PATH) # <--- LETTURA DEL DATASET
    X = dataset.drop(columns=["Label"])
    y = dataset["Label"]

    # Split 80/20
    X_train, _, y_train, _ = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )

    print("=== STANDARDIZZAZIONE E CODIFICA ===")
    scaler = StandardScaler()                   
    X_train_scaled = pd.DataFrame(              
        scaler.fit_transform(X_train),          
        columns=X_train.columns,                
        index=X_train.index,                    
    )

    encoder = LabelEncoder()
    y_train_encoded = encoder.fit_transform(y_train)

    print("=== ADDESTRAMENTO RANDOM FOREST ===")
    loris = RandomForestRegressor(
        n_estimators=50,
        max_depth=18,
        random_state=RANDOM_STATE,
        n_jobs=-1,
        verbose=2 # Visualizza l'avanzamento
    )
    loris.fit(X_train, y_train_encoded)

    importances = pd.Series(loris.feature_importances_, index=X_train.columns)
    class_means = X_train_scaled.groupby(y_train).mean()

    print("=== CALCOLO PESI PER OGNI ATTACCO ===")
    selected_features = set()
    records = []

    for attack in class_means.index:
        if attack == "BENIGN":
            continue  # Come nel paper, selezioniamo le feature distintive degli attacchi

        weights = (importances * class_means.loc[attack]).abs().sort_values(ascending=False)
        top_features = weights.head(TOP_K)
        selected_features.update(top_features.index)

        for rank, (feat, weight) in enumerate(top_features.items(), start=1):
            records.append({
                "Attack": attack,
                "Rank": rank,
                "Feature": feat,
                "Weight": round(float(weight), 6),
            })

    # --- SERIALIZZAZIONE RISULTATI ---
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df_pesi = pd.DataFrame(records)
    df_pesi.to_csv(OUTPUT_DIR / "feature_weights_table.csv", index=False)

    selected_list = sorted(selected_features)
    with open(OUTPUT_DIR / "selected_features.json", "w", encoding="utf-8") as f:
        json.dump(selected_list, f, indent=2)

    plot_pesi_feature(df_pesi)

    print(f"Artefatti salvati in: {OUTPUT_DIR.resolve()}")


if __name__ == "__main__":
    feature_selection()
