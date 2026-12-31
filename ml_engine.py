
import os
import re
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

MODEL_DIR = "models"
MODEL_PATH = os.path.join(MODEL_DIR, "research_classifier.pkl")


def prepare_dataset(csv_path):
    df = pd.read_csv(csv_path)

    required = ["title", "abstract", "primary_category"]

    for col in required:
        if col not in df.columns:
            raise ValueError(f"Missing dataset column: {col}")

    df = df[required].dropna()
    df = df.drop_duplicates(subset=["title", "abstract"])

    # Combine paper title and abstract
    df["text"] = (
        df["title"].astype(str) + " " +
        df["abstract"].astype(str)
    )

    df["label"] = df["primary_category"].astype(str)

    # Keep the 8 most frequent categories
    top_categories = df["label"].value_counts().head(8).index

    df = df[df["label"].isin(top_categories)].copy()

    # Remove categories with too few examples
    counts = df["label"].value_counts()
    df = df[df["label"].isin(counts[counts >= 10].index)]

    return df[["text", "label"]]


def train_models(csv_path):
    df = prepare_dataset(csv_path)

    if df["label"].nunique() < 2:
        raise ValueError("At least two categories are required.")

    X = df["text"]
    y = df["label"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    models = {
        "Logistic Regression": LogisticRegression(
            max_iter=1000,
            class_weight="balanced"
        ),
        "Linear SVM": LinearSVC(
            class_weight="balanced"
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=100,
            random_state=42,
            class_weight="balanced",
            n_jobs=-1
        )
    }

    results = []
    trained_models = {}

    for name, classifier in models.items():

        pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(
                max_features=30000,
                ngram_range=(1, 2),
                stop_words="english",
                min_df=2
            )),
            ("classifier", classifier)
        ])

        pipeline.fit(X_train, y_train)

        predictions = pipeline.predict(X_test)

        metrics = {
            "Model": name,
            "Accuracy": accuracy_score(y_test, predictions),
            "Precision": precision_score(
                y_test, predictions,
                average="macro",
                zero_division=0
            ),
            "Recall": recall_score(
                y_test, predictions,
                average="macro",
                zero_division=0
            ),
            "F1 Score": f1_score(
                y_test, predictions,
                average="macro",
                zero_division=0
            )
        }

        results.append(metrics)
        trained_models[name] = pipeline

    # Select best model using macro F1
    best_name = max(
        results,
        key=lambda x: x["F1 Score"]
    )["Model"]

    os.makedirs(MODEL_DIR, exist_ok=True)

    joblib.dump(
        {
            "model": trained_models[best_name],
            "model_name": best_name,
            "classes": list(trained_models[best_name].classes_)
        },
        MODEL_PATH
    )

    best_model = trained_models[best_name]
    best_predictions = best_model.predict(X_test)

    report = classification_report(
        y_test,
        best_predictions,
        zero_division=0
    )

    return {
        "results": pd.DataFrame(results),
        "best_model": best_name,
        "report": report,
        "confusion_matrix": confusion_matrix(
            y_test,
            best_predictions,
            labels=best_model.classes_
        ),
        "classes": list(best_model.classes_),
        "training_samples": len(X_train),
        "testing_samples": len(X_test),
        "dataset_samples": len(df)
    }


def predict_research_category(text):
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            "Please train the ML model first."
        )

    saved = joblib.load(MODEL_PATH)
    model = saved["model"]

    prediction = model.predict([text])[0]

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba([text])[0]
        confidence = float(max(probabilities))
    else:
        # Linear SVM does not produce calibrated probabilities
        confidence = None

    return {
        "category": prediction,
        "confidence": confidence,
        "model": saved["model_name"]
    }
