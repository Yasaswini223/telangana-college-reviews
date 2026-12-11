import os
import json
import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix

from dataset_generator import generate_review_dataset

def train_and_compare_models(data_path="sample_reviews.csv", model_dir="static/models"):
    """
    Trains multiple ML models for sentiment analysis on engineering college reviews,
    evaluates performance metrics, compares them, saves the best model & vectorizer,
    and exports evaluation metrics to JSON.
    """
    os.makedirs(model_dir, exist_ok=True)

    if not os.path.exists(data_path):
        print(f"Dataset {data_path} not found. Generating sample review dataset...")
        generate_review_dataset(data_path)

    df = pd.read_csv(data_path)
    X = df['text']
    y = df['label']

    # Train Test Split (80% train, 20% test)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Feature Extraction using TF-IDF
    vectorizer = TfidfVectorizer(
        max_features=2500,
        ngram_range=(1, 2),
        stop_words='english'
    )
    X_train_tfidf = vectorizer.fit_transform(X_train)
    X_test_tfidf = vectorizer.transform(X_test)

    # Dictionary of classifiers to train and compare
    classifiers = {
        "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
        "Multinomial Naive Bayes": MultinomialNB(),
        "Support Vector Machine": SVC(kernel='linear', probability=True, random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42)
    }

    results = {}
    best_model_name = None
    best_f1 = -1.0
    best_model = None

    labels = ["Positive", "Neutral", "Negative"]

    for name, clf in classifiers.items():
        clf.fit(X_train_tfidf, y_train)
        y_pred = clf.predict(X_test_tfidf)

        acc = float(accuracy_score(y_test, y_pred))
        precision, recall, f1, _ = precision_recall_fscore_support(
            y_test, y_pred, average='weighted', zero_division=0
        )
        cm = confusion_matrix(y_test, y_pred, labels=labels).tolist()

        results[name] = {
            "accuracy": round(acc, 4),
            "precision": round(float(precision), 4),
            "recall": round(float(recall), 4),
            "f1_score": round(float(f1), 4),
            "confusion_matrix": cm,
            "labels": labels
        }

        print(f"[{name}] Accuracy: {acc:.4f} | F1-Score: {f1:.4f}")

        if f1 > best_f1:
            best_f1 = f1
            best_model_name = name
            best_model = clf

    print(f"\nBest Model Selected: {best_model_name} (Weighted F1: {best_f1:.4f})")

    # Save Best Model and Vectorizer
    joblib.dump(best_model, os.path.join(model_dir, "model.pkl"))
    joblib.dump(vectorizer, os.path.join(model_dir, "vectorizer.pkl"))

    # Save Metrics Summary for Frontend Dashboard
    metrics_payload = {
        "best_model_name": best_model_name,
        "models": results
    }
    
    with open(os.path.join(model_dir, "metrics.json"), "w") as f:
        json.dump(metrics_payload, f, indent=4)

    print("Model, Vectorizer, and Metrics saved successfully to static/models/")
    return best_model, vectorizer, metrics_payload

if __name__ == "__main__":
    train_and_compare_models()
