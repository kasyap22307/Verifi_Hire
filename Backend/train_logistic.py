
import os
import joblib
import numpy as np

from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report,
    precision_recall_curve
)

MODEL_DIR = r"E:\VerifiHire\Models"

# Load train-test data
X_train = joblib.load(os.path.join(MODEL_DIR, "X_train.pkl"))
X_test = joblib.load(os.path.join(MODEL_DIR, "X_test.pkl"))
y_train = joblib.load(os.path.join(MODEL_DIR, "y_train.pkl"))
y_test = joblib.load(os.path.join(MODEL_DIR, "y_test.pkl"))

print("Training data:", X_train.shape)
print("Testing data:", X_test.shape)

# Split training data for threshold selection
X_subtrain, X_val, y_subtrain, y_val = train_test_split(
    X_train,
    y_train,
    test_size=0.20,
    random_state=42,
    stratify=y_train
)

# Train temporary Logistic Regression model
temp_model = LogisticRegression(
    max_iter=1000,
    class_weight="balanced",
    random_state=42
)

print("\nTraining temporary Logistic Regression...")
temp_model.fit(X_subtrain, y_subtrain)

# Select threshold using validation data
val_probabilities = temp_model.predict_proba(X_val)[:, 1]

precision, recall, thresholds = precision_recall_curve(
    y_val, val_probabilities
)

valid_indices = np.where(precision[:-1] >= 0.70)[0]

if len(valid_indices) > 0:
    best_index = valid_indices[
        np.argmax(recall[valid_indices])
    ]
    best_threshold = thresholds[best_index]
else:
    best_threshold = 0.50

print("\nSelected threshold:", round(float(best_threshold), 4))

# Train final model on all training data
final_model = LogisticRegression(
    max_iter=1000,
    class_weight="balanced",
    random_state=42
)

print("\nTraining final Logistic Regression...")
final_model.fit(X_train, y_train)

# Evaluate on unseen test data
test_probabilities = final_model.predict_proba(X_test)[:, 1]
y_pred = (test_probabilities >= best_threshold).astype(int)

print("\n========== LOGISTIC REGRESSION EVALUATION ==========")
print("Threshold :", round(float(best_threshold), 4))
print("Accuracy  :", round(accuracy_score(y_test, y_pred), 4))
print("Precision :", round(precision_score(y_test, y_pred, zero_division=0), 4))
print("Recall    :", round(recall_score(y_test, y_pred, zero_division=0), 4))
print("F1 Score  :", round(f1_score(y_test, y_pred, zero_division=0), 4))
print("ROC-AUC   :", round(roc_auc_score(y_test, test_probabilities), 4))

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

# Save model and threshold separately
joblib.dump(
    final_model,
    os.path.join(MODEL_DIR, "logistic_regression.pkl")
)

joblib.dump(
    float(best_threshold),
    os.path.join(MODEL_DIR, "logistic_threshold.pkl")
)

print("\nLogistic Regression model and threshold saved successfully!")
