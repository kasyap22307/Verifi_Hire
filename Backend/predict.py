
import joblib
import re
import sys
from pathlib import Path


# =========================================================
# PROJECT PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

# Allow importing the Rag package from project root
sys.path.insert(0, str(BASE_DIR))

MODEL_PATH = BASE_DIR / "Models" / "logistic_regression.pkl"
VECTORIZER_PATH = BASE_DIR / "Models" / "tfidf_vectorizer.pkl"
THRESHOLD_PATH = BASE_DIR / "Models" / "logistic_threshold.pkl"
RULE_FILE = BASE_DIR / "Rules" / "fraud_rules.json"


# =========================================================
# IMPORT BACKEND MODULES
# =========================================================

from rule_engine import RuleEngine
from url_analyzer import URLAnalyzer
from email_analyzer import EmailAnalyzer
from risk_scorer import RiskScorer

from Rag.groq_rag import explain_job_risk


# =========================================================
# LOAD ALL MODULES
# =========================================================

print("Loading VerifiHire modules...")

model = joblib.load(MODEL_PATH)
vectorizer = joblib.load(VECTORIZER_PATH)
threshold = joblib.load(THRESHOLD_PATH)

rule_engine = RuleEngine(str(RULE_FILE))
url_analyzer = URLAnalyzer()
email_analyzer = EmailAnalyzer()
risk_scorer = RiskScorer()

print("All modules loaded successfully.")


# =========================================================
# TEXT PREPROCESSING
# =========================================================

def clean_text(text):

    if not text:
        return ""

    text = str(text).lower()

    text = re.sub(r"<.*?>", " ", text)
    text = re.sub(r"http\S+|www\S+", " ", text)
    text = re.sub(r'\S+@\S+', " ", text)
    text = re.sub(r'\d+', " ", text)
    text = re.sub(r'[^a-zA-Z\s]', " ", text)
    text = re.sub(r'\s+', " ", text).strip()

    return text


# =========================================================
# EMAIL EXTRACTION
# =========================================================

def extract_emails(text):

    # Common words accidentally attached to email addresses
    # are handled through the lookahead.
    trailing_words = (
        "apply|immediately|limited|contact|selected|today|"
        "available|register|join|now"
    )

    pattern = (
        r'[A-Za-z0-9._%+-]+@'
        r'[A-Za-z0-9.-]+\.[A-Za-z]{2,}?'
        r'(?=$|[\s,;:!?)\]}>"]|(?:'
        + trailing_words +
        r')\b)'
    )

    matches = re.findall(
        pattern,
        text,
        flags=re.IGNORECASE
    )

    return sorted(set(matches))


# =========================================================
# URL EXTRACTION
# =========================================================

def extract_urls(text):

    pattern = r'https?://[^\s<>"\']+|www\.[^\s<>"\']+'

    urls = re.findall(
        pattern,
        text,
        flags=re.IGNORECASE
    )

    cleaned_urls = []

    for url in urls:

        # Remove trailing punctuation
        url = url.rstrip(".,;:!?)\"]}")

        # Convert www links into HTTPS format
        if url.lower().startswith("www."):
            url = "https://" + url

        if url:
            cleaned_urls.append(url)

    return sorted(set(cleaned_urls))


# =========================================================
# GET JOB DESCRIPTION
# =========================================================

print("\n========== VERIFIHIRE ==========")
print("Paste the complete job description.")
print("Press Enter twice to finish.\n")

lines = []

while True:

    try:
        line = input()

    except EOFError:
        break

    if line == "":
        if lines and lines[-1] == "":
            break

    lines.append(line)


job_description = "\n".join(lines).strip()

if not job_description:

    print("Please enter a valid job description.")
    raise SystemExit


# =========================================================
# 1. LOGISTIC REGRESSION PREDICTION
# =========================================================

print("\nRunning Machine Learning analysis...")

cleaned_description = clean_text(job_description)

job_vector = vectorizer.transform([cleaned_description])

probabilities = model.predict_proba(job_vector)[0]

fake_index = list(model.classes_).index(1)

fake_probability = float(probabilities[fake_index])

if fake_probability >= threshold:

    ml_prediction = "FAKE JOB"

else:

    ml_prediction = "GENUINE JOB"


# =========================================================
# 2. RULE ENGINE
# =========================================================

print("Running Rule Engine...")

rule_result = rule_engine.analyze(job_description)


# =========================================================
# 3. EMAIL ANALYSIS
# =========================================================

print("Running Email Analysis...")

emails = extract_emails(job_description)

email_result = {
    "module": "Email Analyzer",
    "score": 0,
    "status": "Not Provided",
    "reasons": []
}

if emails:

    for email in emails:

        result = email_analyzer.analyze(email)

        email_result["score"] += result.get("score", 0)

        email_result["reasons"].extend(
            result.get("reasons", [])
        )

    if email_result["score"] > 0:

        email_result["status"] = "Risk"

    else:

        email_result["status"] = "Safe"


# =========================================================
# 4. URL ANALYSIS
# =========================================================

print("Running URL Analysis...")

urls = extract_urls(job_description)

url_result = {
    "module": "URL Analyzer",
    "score": 0,
    "status": "Not Provided",
    "reasons": []
}

if urls:

    for url in urls:

        result = url_analyzer.analyze(url)

        url_result["score"] += result.get("score", 0)

        url_result["reasons"].extend(
            result.get("reasons", [])
        )

    if url_result["score"] > 0:

        url_result["status"] = "Risk"

    else:

        url_result["status"] = "Safe"


# =========================================================
# 5. FINAL RISK SCORING
# =========================================================

print("Calculating Final Risk Score...")

final_result = risk_scorer.calculate(

    ml_probability=fake_probability,

    rule_result=rule_result,

    email_result=email_result,

    url_result=url_result

)


# =========================================================
# 6. DISPLAY TECHNICAL ANALYSIS
# =========================================================

print("\n" + "=" * 60)
print("                  VERIFIHIRE REPORT")
print("=" * 60)


print("\n[1] LOGISTIC REGRESSION")

print(f"Fake Probability : {fake_probability * 100:.2f}%")
print(f"Threshold        : {threshold * 100:.2f}%")
print(f"ML Prediction    : {ml_prediction}")


print("\n[2] RULE ENGINE")

print(f"Score  : {rule_result['score']}")
print(f"Status : {rule_result['status']}")


print("\n[3] EMAIL ANALYZER")

print(f"Emails Found : {emails}")
print(f"Score        : {email_result['score']}")
print(f"Status       : {email_result['status']}")


print("\n[4] URL ANALYZER")

print(f"URLs Found : {urls}")
print(f"Score      : {url_result['score']}")
print(f"Status     : {url_result['status']}")


print("\n[5] FINAL RISK ASSESSMENT")

print(f"Risk Score : {final_result['risk_score']} / 100")
print(f"Risk Level : {final_result['risk_level']}")


print("\nDetected Reasons:")

if final_result["reasons"]:

    for item in final_result["reasons"]:

        print(f"\nCategory : {item['category']}")
        print(f"Reason   : {item['message']}")
        print(f"Matched  : {item['matched']}")

else:

    print("No suspicious indicators detected.")


# =========================================================
# 7. RAG + GROQ EXPLANATION
# =========================================================

print("\n" + "=" * 60)
print("          GENERATING AI EXPLANATION")
print("=" * 60)

try:

    ai_result = explain_job_risk(

        job_description=job_description,

        ml_prediction=ml_prediction,

        risk_result=final_result,

        rule_result=rule_result,

        email_result=email_result,

        url_result=url_result,

        ml_probability=fake_probability,

        ml_threshold=threshold

    )

    print("\n[6] VERIFIHIRE AI EXPLANATION\n")

    print(ai_result["explanation"])

    print("\nRetrieved Knowledge Sources:")

    for source in sorted(set(ai_result["retrieved_sources"])):

        print("-", source)


except Exception as error:

    print("\nAI explanation could not be generated.")
    print("Error:", error)

    print("Technical risk assessment is still available.")


# =========================================================
# COMPLETION
# =========================================================

print("\n" + "=" * 60)
print("              ANALYSIS COMPLETED")
print("=" * 60)
