
import os
import joblib
import numpy as np

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    precision_recall_curve,
    accuracy_score
)

MODEL_DIR = r"E:\VerifiHire\Models"

# Load data
X_train = joblib.load(os.path.join(MODEL_DIR, "X_train.pkl"))
X_test = joblib.load(os.path.join(MODEL_DIR, "X_test.pkl"))
y_train = joblib.load(os.path.join(MODEL_DIR, "y_train.pkl"))
y_test = joblib.load(os.path.join(MODEL_DIR, "y_test.pkl"))

# Split training data into training and validation
X_subtrain, X_val, y_subtrain, y_val = train_test_split(
    X_train,
    y_train,
    test_size=0.20,
    random_state=42,
    stratify=y_train
)

# Train temporary model
temp_model = RandomForestClassifier(
    n_estimators=200,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)

print("Training temporary model...")
temp_model.fit(X_subtrain, y_subtrain)

# Get validation probabilities
val_probabilities = temp_model.predict_proba(X_val)[:, 1]

# Find a threshold using validation data
precision, recall, thresholds = precision_recall_curve(
    y_val, val_probabilities
)

# Require at least 70% precision for fake predictions
valid_indices = np.where(precision[:-1] >= 0.70)[0]

if len(valid_indices) > 0:
    best_index = valid_indices[
        np.argmax(recall[valid_indices])
    ]
    best_threshold = thresholds[best_index]
else:
    best_threshold = 0.50

print("\nSelected threshold:", round(best_threshold, 3))

# Train final model on all training data
final_model = RandomForestClassifier(
    n_estimators=200,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)

print("\nTraining final model...")
final_model.fit(X_train, y_train)

# Evaluate on test data
test_probabilities = final_model.predict_proba(X_test)[:, 1]

y_pred = (test_probabilities >= best_threshold).astype(int)

print("\n========== FINAL EVALUATION ==========")
print("Accuracy:", accuracy_score(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(
    y_test,
    y_pred,
    labels=[0, 1],
    target_names=["Genuine", "Fake"],
    zero_division=0
))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred, labels=[0, 1]))

# Save final model and threshold
joblib.dump(
    final_model,
    os.path.join(MODEL_DIR, "random_forest.pkl")
)

joblib.dump(
    best_threshold,
    os.path.join(MODEL_DIR, "prediction_threshold.pkl")
)

print("\nFinal model and threshold saved successfully!")
