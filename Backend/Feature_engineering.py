
import os
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer

# Paths
INPUT_FILE = r"E:\VerifiHire\Data\Preprocessed\cleaned_train.csv"
MODEL_FOLDER = r"E:\VerifiHire\Models"

os.makedirs(MODEL_FOLDER, exist_ok=True)

# Load dataset
df = pd.read_csv(INPUT_FILE)

print("Dataset Loaded:", df.shape)

# Prepare text and labels
X_text = df["combined_text"].fillna("")
y = df["fraudulent"].astype(int)

# Split BEFORE fitting TF-IDF
X_train_text, X_test_text, y_train, y_test = train_test_split(
    X_text,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining records:", len(X_train_text))
print("Testing records:", len(X_test_text))

# Create TF-IDF vectorizer
vectorizer = TfidfVectorizer(
    max_features=5000,
    stop_words="english"
)

# Fit only on training text
X_train = vectorizer.fit_transform(X_train_text)

# Transform test text using the same vocabulary
X_test = vectorizer.transform(X_test_text)

print("\nTraining feature shape:", X_train.shape)
print("Testing feature shape:", X_test.shape)

# Save files
joblib.dump(vectorizer, os.path.join(MODEL_FOLDER, "tfidf_vectorizer.pkl"))

joblib.dump(X_train, os.path.join(MODEL_FOLDER, "X_train.pkl"))
joblib.dump(X_test, os.path.join(MODEL_FOLDER, "X_test.pkl"))

joblib.dump(y_train, os.path.join(MODEL_FOLDER, "y_train.pkl"))
joblib.dump(y_test, os.path.join(MODEL_FOLDER, "y_test.pkl"))

print("\nTF-IDF FEATURE EXTRACTION COMPLETED!")
print("All training and testing files saved successfully.")
