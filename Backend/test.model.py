import pandas as pd
import joblib
from sklearn.metrics import classification_report, confusion_matrix

# =====================================================
# TODO: Add your model path here
MODEL_PATH = r"E:\VerifiHire\Models\random_forest.pkl"

# TODO: Add your vectorizer path here
VECTORIZER_PATH =r"E:\VerifiHire\Models\tfidf_vectorizer.pkl"

# TODO: Add your cleaned_train.csv path here
DATASET_PATH = r"E:\VerifiHire\Data\Preprocessed\cleaned_train.csv"
# =====================================================

model = joblib.load(MODEL_PATH)
vectorizer = joblib.load(VECTORIZER_PATH)

df = pd.read_csv(DATASET_PATH)

X = vectorizer.transform(df["combined_text"])
y = df["fraudulent"]

predictions = model.predict(X)

print("=" * 60)
print("CLASSIFICATION REPORT")
print("=" * 60)

print(classification_report(y, predictions))

print("=" * 60)
print("CONFUSION MATRIX")
print("=" * 60)

print(confusion_matrix(y, predictions))