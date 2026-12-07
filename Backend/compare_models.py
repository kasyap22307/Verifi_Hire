
import os
import joblib
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix
)

MODEL_DIR = r"E:\VerifiHire\Models"
OUTPUT_DIR = r"E:\VerifiHire\ml"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load the same test dataset for both models
X_test = joblib.load(os.path.join(MODEL_DIR, "X_test.pkl"))
y_test = joblib.load(os.path.join(MODEL_DIR, "y_test.pkl"))

# Load trained models
models = {
    "Logistic Regression": joblib.load(
        os.path.join(MODEL_DIR, "logistic_regression.pkl")
    ),
    "Random Forest": joblib.load(
        os.path.join(MODEL_DIR, "random_forest.pkl")
    )
}

# Load validation-selected thresholds
thresholds = {
    "Logistic Regression": float(
        joblib.load(os.path.join(MODEL_DIR, "logistic_threshold.pkl"))
    ),
    "Random Forest": float(
        joblib.load(os.path.join(MODEL_DIR, "prediction_threshold.pkl"))
    )
}

results = []

for model_name, model in models.items():

    probabilities = model.predict_proba(X_test)[:, 1]

    # Compare default and validation-selected thresholds
    test_thresholds = {
        "Default": 0.50,
        "Tuned": thresholds[model_name]
    }

    for threshold_type, threshold in test_thresholds.items():

        predictions = (probabilities >= threshold).astype(int)

        accuracy = accuracy_score(y_test, predictions)
        precision = precision_score(
            y_test, predictions, zero_division=0
        )
        recall = recall_score(
            y_test, predictions, zero_division=0
        )
        f1 = f1_score(
            y_test, predictions, zero_division=0
        )
        roc_auc = roc_auc_score(y_test, probabilities)

        cm = confusion_matrix(
            y_test, predictions, labels=[0, 1]
        )

        tn, fp, fn, tp = cm.ravel()

        results.append({
            "Model": model_name,
            "Threshold Type": threshold_type,
            "Threshold": round(threshold, 4),
            "Accuracy": round(accuracy, 4),
            "Precision": round(precision, 4),
            "Recall": round(recall, 4),
            "F1 Score": round(f1, 4),
            "ROC-AUC": round(roc_auc, 4),
            "True Negative": tn,
            "False Positive": fp,
            "False Negative": fn,
            "True Positive": tp
        })

        print("\n" + "=" * 55)
        print(f"{model_name} - {threshold_type}")
        print("=" * 55)
        print("Threshold:", round(threshold, 4))
        print("Accuracy:", round(accuracy, 4))
        print("Precision:", round(precision, 4))
        print("Recall:", round(recall, 4))
        print("F1 Score:", round(f1, 4))
        print("ROC-AUC:", round(roc_auc, 4))
        print("\nConfusion Matrix:")
        print(cm)

# Save comparison report
df = pd.DataFrame(results)

output_file = os.path.join(
    OUTPUT_DIR, "complete_model_comparison.csv"
)

df.to_csv(output_file, index=False)

print("\n\nFINAL MODEL COMPARISON")
print("=" * 90)
print(df.to_string(index=False))

print("\nReport saved at:")
print(output_file)
