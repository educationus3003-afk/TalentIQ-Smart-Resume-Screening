"""Offline, reproducible baseline benchmark for resume CATEGORY classification.

IMPORTANT: This is not a candidate suitability or hiring prediction model.
Do not run arbitrary downloaded joblib models or untrusted Python code.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import LinearSVC
from sklearn.base import clone
import joblib

MODELS = {
    'Naive Bayes': MultinomialNB(),
    'Logistic Regression': LogisticRegression(max_iter=2000, class_weight='balanced', random_state=42),
    'Random Forest': RandomForestClassifier(n_estimators=200, class_weight='balanced', random_state=42, n_jobs=-1),
    'Support Vector Machine': LinearSVC(class_weight='balanced', random_state=42),
}


def train(csv_path, text_column='Resume', label_column='Category', output_dir=None):
    df = pd.read_csv(csv_path)
    missing = [col for col in [text_column, label_column] if col not in df.columns]
    if missing:
        raise ValueError(f'Missing CSV column(s): {missing}. Available columns: {list(df.columns)}')
    df = df[[text_column, label_column]].dropna().copy()
    df[text_column] = df[text_column].astype(str).str.strip()
    df[label_column] = df[label_column].astype(str).str.strip()
    df = df[(df[text_column].str.len() >= 30) & (df[label_column].str.len() > 0)]
    # Repeated identical resume text would leak from training to holdout; drop before split.
    df = df.drop_duplicates(subset=[text_column])
    counts = df[label_column].value_counts()
    if len(counts) < 2 or int(counts.min()) < 8:
        raise ValueError('Need >=2 categories and at least 8 distinct resumes per category for stratified 5-fold CV.')
    x_train, x_test, y_train, y_test = train_test_split(
        df[text_column], df[label_column], test_size=0.2, stratify=df[label_column], random_state=42)
    folds = 5
    if y_train.value_counts().min() < folds:
        raise ValueError('Each category must have at least five training samples after the train/test split.')
    results, cv_scores = [], {}
    for name, estimator in MODELS.items():
        pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(stop_words='english', ngram_range=(1, 2), max_features=10000)),
            ('classifier', clone(estimator)),
        ])
        # TF-IDF is fitted inside each training fold; avoids feature leakage.
        cv = StratifiedKFold(n_splits=folds, shuffle=True, random_state=42)
        f1 = cross_val_score(pipeline, x_train, y_train, cv=cv, scoring='f1_weighted', n_jobs=1)
        cv_scores[name] = float(f1.mean())
        pipeline.fit(x_train, y_train)
        preds = pipeline.predict(x_test)
        precision, recall, f1_holdout, _ = precision_recall_fscore_support(
            y_test, preds, average='weighted', zero_division=0)
        results.append({'name': name, 'cv_f1': round(float(f1.mean()), 4),
                        'cv_std': round(float(f1.std()), 4),
                        'accuracy': round(float(accuracy_score(y_test, preds)), 4),
                        'precision': round(float(precision), 4),
                        'recall': round(float(recall), 4),
                        'f1': round(float(f1_holdout), 4)})
    best_name = max(cv_scores, key=cv_scores.get)
    best_pipe = Pipeline([
        ('tfidf', TfidfVectorizer(stop_words='english', ngram_range=(1, 2), max_features=10000)),
        ('classifier', clone(MODELS[best_name])),
    ])
    best_pipe.fit(x_train, y_train)
    out = Path(output_dir) if output_dir else Path(__file__).parent
    out.mkdir(parents=True, exist_ok=True)
    metrics = {'dataset_rows': len(df), 'train_rows': len(x_train), 'test_rows': len(x_test),
               'classes': sorted(df[label_column].unique().tolist()),
               'best_model': best_name, 'selection_metric': 'Mean 5-fold training CV weighted F1',
               'folds': folds, 'random_seed': 42,
               'models': results, 'notes': 'Resume occupational categories only. NOT candidate/job suitability.'}
    (out / 'metrics.json').write_text(json.dumps(metrics, indent=2), encoding='utf-8')
    joblib.dump(best_pipe, out / 'category_classifier.joblib')
    return metrics


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='TalentIQ offline classifier benchmark')
    parser.add_argument('--csv', required=True, help='Path to labeled CSV')
    parser.add_argument('--text-column', default='Resume')
    parser.add_argument('--label-column', default='Category')
    parser.add_argument('--output-dir', default=None)
    args = parser.parse_args()
    result = train(args.csv, args.text_column, args.label_column, args.output_dir)
    print(json.dumps(result, indent=2))
