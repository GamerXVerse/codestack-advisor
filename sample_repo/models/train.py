import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, f1_score
from sklearn.preprocessing import StandardScaler
import xgboost as xgb
import joblib


def load_data(filepath):
    df = pd.read_csv(filepath)
    return df


def preprocess(df, target_col):
    X = df.drop(columns=[target_col])
    y = df[target_col]
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    return train_test_split(X_scaled, y, test_size=0.2, random_state=42), scaler


def train_models(X_train, X_test, y_train, y_test):
    models = {
        "random_forest": RandomForestClassifier(n_estimators=100),
        "gradient_boosting": GradientBoostingClassifier(n_estimators=100),
        "logistic_regression": LogisticRegression(max_iter=1000),
        "xgboost": xgb.XGBClassifier(n_estimators=100),
    }

    results = {}
    best_model = None
    best_score = 0

    for name, model in models.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, average="weighted", zero_division=0)
        f1 = f1_score(y_test, y_pred, average="weighted", zero_division=0)

        results[name] = {"accuracy": acc, "precision": prec, "f1": f1}

        if acc > best_score:
            best_score = acc
            best_model = (name, model)

    return results, best_model


def save_model(model, path):
    joblib.dump(model, path)


if __name__ == "__main__":
    data = load_data("data.csv")
    (X_train, X_test, y_train, y_test), scaler = preprocess(data, "target")
    results, (best_name, best_model) = train_models(X_train, X_test, y_train, y_test)
    print(f"Best model: {best_name} with accuracy {results[best_name]['accuracy']:.4f}")
    save_model(best_model, "models/best_model.joblib")
