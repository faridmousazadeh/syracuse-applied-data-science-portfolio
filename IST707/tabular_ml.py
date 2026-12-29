"""Standalone portfolio demo: leakage-aware tabular classification.

For a public UCI Bank Marketing CSV:
    python tabular_ml.py bank-full.csv
Without an input, use a public sklearn breast-cancer dataset as a smoke-test.
This is a new demonstration of the methods, not the historic assignment submission.
"""
import argparse
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

def load(path):
    if path:
        frame = pd.read_csv(path, sep=";")
        y = frame.pop("y").map({"yes": 1, "no": 0})
        if y.isna().any():
            raise ValueError("Expected y with yes/no labels")
        # Duration is only known after a call; exclude it for pre-call use.
        frame = frame.drop(columns=["duration"], errors="ignore")
        return frame, y
    data = load_breast_cancer(as_frame=True)
    frame = data.data.copy()
    # Independently simulate missingness for demonstration.
    rng = np.random.default_rng(19)
    return frame.mask(rng.random(frame.shape) < .04), data.target

def run(path=None):
    X, y = load(path)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=.2, stratify=y, random_state=19)
    num = X_train.select_dtypes(include="number").columns
    cat = X_train.select_dtypes(exclude="number").columns
    models = {
        "logistic": LogisticRegression(max_iter=2000, class_weight="balanced"),
        "forest": RandomForestClassifier(n_estimators=150, class_weight="balanced", random_state=19),
        "hist_gradient_boosting": HistGradientBoostingClassifier(random_state=19),
    }
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=19)
    pipelines = {}
    scores = {}
    for name, model in models.items():
        pre = ColumnTransformer([
            ("number", Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), num),
            ("category", Pipeline([("impute", SimpleImputer(strategy="most_frequent")), ("encode", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]), cat),
        ])
        pipe = Pipeline([("prepare", pre), ("model", model)])
        predictions = cross_val_predict(pipe, X_train, y_train, cv=cv)
        score = f1_score(y_train, predictions, average="macro")
        pipelines[name], scores[name] = pipe, score
        print(f"{name:24s} train-CV macro F1: {score:.4f}")
    winner = max(scores, key=scores.get)
    pipe = pipelines[winner].fit(X_train, y_train)
    print(f"Selected {winner}; holdout macro F1: {f1_score(y_test, pipe.predict(X_test), average='macro'):.4f}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", nargs="?")
    run(parser.parse_args().csv)
