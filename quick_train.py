"""
quick_train.py - Lightweight training với scikit-learn (nhanh hơn)
"""
import os
import sys
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import pickle
import json

print("""
╔════════════════════════════════════════════════════════════╗
║        QUICK TRAINING WITH SCIKIT-LEARN                    ║
║        (TF-IDF + Naive Bayes - Fast & Efficient)           ║
╚════════════════════════════════════════════════════════════╝
""")

# ==============================
# 1. LOAD DATA
# ==============================
print("\n[1/4] Loading dataset...\n")

PYTHON_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(PYTHON_DIR, "python", "dataset.csv")

try:
    df = pd.read_csv(DATASET_PATH)
    print(f"✓ Loaded {len(df)} samples")
    print(f"  Real: {(df['label']==0).sum()}")
    print(f"  Fake: {(df['label']==1).sum()}")
except Exception as e:
    print(f"✗ Error: {e}")
    sys.exit(1)

X = df['text'].values
y = df['label'].values

# ==============================
# 2. SPLIT DATA
# ==============================
print("\n[2/4] Splitting data...\n")

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"✓ Training: {len(X_train)} samples")
print(f"✓ Testing: {len(X_test)} samples")

# ==============================
# 3. FEATURE EXTRACTION & TRAINING
# ==============================
print("\n[3/4] Training model (TF-IDF + Naive Bayes)...\n")

# TF-IDF Vectorizer
vectorizer = TfidfVectorizer(max_features=1000, ngram_range=(1, 2))
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

print(f"✓ TF-IDF Features: {X_train_vec.shape[1]}")

# Naive Bayes Model
model = MultinomialNB()
model.fit(X_train_vec, y_train)

print("✓ Model trained!")

# ==============================
# 4. EVALUATION
# ==============================
print("\n[4/4] Evaluating model...\n")

y_pred = model.predict(X_test_vec)
accuracy = accuracy_score(y_test, y_pred)

print(f"Accuracy: {accuracy:.2%}")
print(f"\nDetailed Report:")
print(classification_report(y_test, y_pred, target_names=['Real', 'Fake']))

print("\nConfusion Matrix:")
cm = confusion_matrix(y_test, y_pred)
print(f"  TN: {cm[0,0]} | FP: {cm[0,1]}")
print(f"  FN: {cm[1,0]} | TP: {cm[1,1]}")

# ==============================
# 5. SAVE MODEL
# ==============================
print("\n[5/5] Saving model...\n")

MODEL_DIR = os.path.join(PYTHON_DIR, "model")
os.makedirs(MODEL_DIR, exist_ok=True)

# Save vectorizer
with open(os.path.join(MODEL_DIR, "vectorizer.pkl"), "wb") as f:
    pickle.dump(vectorizer, f)
print("✓ Saved vectorizer")

# Save model
with open(os.path.join(MODEL_DIR, "model.pkl"), "wb") as f:
    pickle.dump(model, f)
print("✓ Saved model")

# Save vocab as JSON for web
vocab = {str(k): int(v) for k, v in vectorizer.vocabulary_.items()}  # Convert to JSON-serializable types
with open(os.path.join(MODEL_DIR, "vocab.json"), "w", encoding="utf-8") as f:
    json.dump(vocab, f, ensure_ascii=False, indent=2)
print("✓ Saved vocab.json")

# ==============================
# 6. SUMMARY
# ==============================
print(f"""
╔════════════════════════════════════════════════════════════╗
║              ✓ TRAINING COMPLETE!                          ║
╠════════════════════════════════════════════════════════════╣
║  Model Accuracy: {accuracy:.1%}                              ║
║  Training samples: {len(X_train)}                              ║
║  Testing samples: {len(X_test)}                               ║
║                                                              ║
║  Files saved in: {MODEL_DIR}                   ║
║    - model.pkl (trained model)                             ║
║    - vectorizer.pkl (TF-IDF vectorizer)                    ║
║    - vocab.json (vocabulary for web)                       ║
╚════════════════════════════════════════════════════════════╝

Ready to use in Web Application!
""")
