"""In questo file addestreremo il RegressorTree per poter fare 
    Feature Selection dal dataset e poter addestrare correttamente i modelli
    """
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split

dataset = pd.read_csv("./processed/clean_dataset.csv")
#print(dataset.columns) 

X = dataset.drop(columns=["Label"])
y = dataset["Label"]

# Attacchi 
att = y.unique()

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=67, stratify=y)

selected_features = set()
feature_importances = {}
attacks = y_train.unique()

for attack in attacks:

    if attack == 'BENIGN':
        continue

    filter = (y_train == 'BENIGN') | (y_train == attack)

    X_train_filtered = X_train[filter]
    y_train_filtered = (y_train[filter] == attack).astype(int)

    loris = RandomForestRegressor(n_estimators=100, random_state=67, n_jobs=1)
    loris.fit(X_train_filtered, y_train_filtered)

    importances = pd.Series(loris.feature_importances_, index=X_train.columns).sort_values(ascending=False)
    top_features = importances.head(4)
    selected_features.update(top_features.index)
    feature_importances[attack] = top_features

    print(f"Top features for attack {attack}:")
    print(top_features)
    print("============================================================")