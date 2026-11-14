"""Optional classifier improvement study, always selected on TRAINING CV only.

Reuses the original seed/split of 42. Keeps outputs separate from the deployed
benchmark; selecting a candidate after looking at the historic test results
is not fresh independent validation.

Usage: python ml/experimental_cv.py --csv path/Resume.csv --text-column Resume_str
"""
import argparse
import json
import platform
import time
from pathlib import Path

import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.naive_bayes import ComplementNB
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split


def candidates():
    word = dict(stop_words='english', ngram_range=(1,2), sublinear_tf=True, min_df=2, max_features=60000)
    return {
        'word_linear_svc_C0.5': Pipeline([('tfidf', TfidfVectorizer(**word)), ('classifier', LinearSVC(C=0.5, class_weight='balanced', random_state=42))]),
        'word_linear_svc_C2.0': Pipeline([('tfidf', TfidfVectorizer(**word)), ('classifier', LinearSVC(C=2.0, class_weight='balanced', random_state=42))]),
        'word_complement_nb': Pipeline([('tfidf', TfidfVectorizer(**word)), ('classifier', ComplementNB(alpha=0.5))]),
        'char_linear_svc': Pipeline([('tfidf', TfidfVectorizer(analyzer='char_wb', ngram_range=(3,5), min_df=2, max_features=85000, sublinear_tf=True)), ('classifier', LinearSVC(C=1.0, class_weight='balanced', random_state=42))]),
    }


def study(csv_path, text_column='Resume_str', label_column='Category'):
    df=pd.read_csv(csv_path)[[text_column, label_column]].dropna().copy()
    df[text_column]=df[text_column].astype(str).str.strip()
    df[label_column]=df[label_column].astype(str).str.strip()
    df=df[(df[text_column].str.len()>=30)&(df[label_column].str.len()>0)].drop_duplicates(subset=[text_column])
    x_train,x_test,y_train,y_test=train_test_split(df[text_column],df[label_column],test_size=0.2,stratify=df[label_column],random_state=42)
    cv=StratifiedKFold(n_splits=5,shuffle=True,random_state=42)
    scores={}
    for name,model in candidates().items():
        start=time.perf_counter()
        folds=cross_val_score(model,x_train,y_train,cv=cv,scoring='f1_weighted',n_jobs=1)
        scores[name]={'mean_cv_f1':round(float(folds.mean()),4),'std_cv_f1':round(float(folds.std()),4), 'elapsed_seconds':round(time.perf_counter()-start,1)}
        print(f'{name}: training CV F1 {scores[name]["mean_cv_f1"]} ({scores[name]["elapsed_seconds"]}s)', flush=True)
    best_name=max(scores,key=lambda name:scores[name]['mean_cv_f1'])
    finalist=candidates()[best_name]
    finalist.fit(x_train,y_train)
    pred=finalist.predict(x_test)
    result={'experiment':'Candidate models compared using training-set 5-fold weighted F1; original holdout reported once at the end',
            'python':platform.python_version(),'dataset_rows':len(df),'train_rows':len(x_train),'test_rows':len(x_test),
            'n_categories':len(df[label_column].unique()),'random_seed':42,
            'cv_models':scores,'selected_by_cv':best_name,
            'historic_test_set_accuracy':round(float(accuracy_score(y_test,pred)),4),
            'historic_test_set_weighted_f1':round(float(f1_score(y_test,pred,average='weighted')),4),
            'caution':'Original test set was previously examined in the baseline project. An independent external dataset is necessary for a fresh final validation. This classifies occupational category, not hiring suitability.'}
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--csv',required=True)
    parser.add_argument('--text-column',default='Resume_str')
    parser.add_argument('--label-column',default='Category')
    parser.add_argument('--output',default='ml/experimental_cv_results.json')
    args=parser.parse_args()
    result=study(args.csv,args.text_column,args.label_column)
    Path(args.output).write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
