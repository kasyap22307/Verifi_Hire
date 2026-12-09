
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

def analyze_job(job_description, source_url=None):

    if not job_description:
        return {
            "success": False,
            "message": "Please enter a valid job description."
        }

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
    # RULE ENGINE
    # =========================================================

    print("Running Rule Engine...")

    rule_result = rule_engine.analyze(job_description)

    # =========================================================
    # EMAIL ANALYSIS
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

    url_result = {
        "module": "URL Analyzer",
        "score": 0,
        "status": "Not Provided",
        "reasons": []
    }

    if source_url:

        result = url_analyzer.analyze(source_url)

        url_result["score"] += result.get("score", 0)
        url_result["reasons"].extend(result.get("reasons", []))

        if url_result["score"] > 0:
            url_result["status"] = "Risk"
        else:
            url_result["status"] = "Safe"

    else:

        urls = extract_urls(job_description)

        if urls:

            for url in urls:

                result = url_analyzer.analyze(url)

                url_result["score"] += result.get("score", 0)
                url_result["reasons"].extend(result.get("reasons", []))

            if url_result["score"] > 0:
                url_result["status"] = "Risk"
            else:
                url_result["status"] = "Safe"
        
    # =========================================================
    # FINAL RISK SCORING
    # =========================================================

    print("Calculating Final Risk Score...")

    final_result = risk_scorer.calculate(

        ml_probability=fake_probability,

        rule_result=rule_result,

        email_result=email_result,

        url_result=url_result

    )

    # =========================================================
    # DISPLAY RESULTS
    # =========================================================

    positive_indicators = []
    warning_indicators = []

    if ml_prediction == "GENUINE JOB":
        positive_indicators.append(
            f"ML model predicts the posting is genuine (Fraud Probability: {fake_probability*100:.2f}%)."
        )
    else:
        warning_indicators.append(
            f"ML model predicts the posting is fraudulent (Fraud Probability: {fake_probability*100:.2f}%)."
        )

    if rule_result["score"] == 0:
        positive_indicators.append("No suspicious scam keywords or patterns detected.")
    else:
        for r in rule_result["reasons"]:
            warning_indicators.append(f"{r['category']} - {r['reason']}")

    if email_result["status"] == "Safe":
        positive_indicators.append(
            "No suspicious email characteristics were detected."
        )

    elif email_result["status"] == "Risk":

        for r in email_result["reasons"]:
             warning_indicators.append(
                 r["message"]
                )

    if url_result["status"] == "Safe":
        positive_indicators.append("✓ No suspicious URL characteristics were detected.")
    elif url_result["status"] == "Risk":
        for r in url_result["reasons"]:
            warning_indicators.append(r["message"])

    if final_result["risk_level"].lower() == "low":
        positive_indicators.append("Overall heuristic risk score indicates low risk.")
    else:
        warning_indicators.append(
            f"Overall heuristic risk score indicates {final_result['risk_level']} risk."
        )

    print("\n" + "="*60)
    print("              VERIFIHIRE ANALYSIS REPORT")
    print("="*60)

    print("\n1. MACHINE LEARNING")
    print("-"*60)
    print(f"Prediction         : {ml_prediction}")
    print(f"Fraud Probability  : {fake_probability*100:.2f}%")
    print(f"Decision Threshold : {threshold*100:.2f}%")

    print("\n2. MODULE SUMMARY")
    print("-"*60)
    print(f"Rule Engine    : {rule_result['status']}")
    print(f"Email Analyzer : {email_result['status']}")
    print(f"URL Analyzer   : {url_result['status']}")

    print("\n3. EVIDENCE SUPPORTING THE DECISION")
    print("-"*60)
    if positive_indicators:
        for p in positive_indicators:
            print("✓", p)
    else:
        print("No positive indicators.")

    print("\n4. WARNING INDICATORS")
    print("-"*60)
    if warning_indicators:
        for w in warning_indicators:
            print("⚠", w)
    else:
        print("No warning indicators detected.")

    print("\n5. OVERALL HEURISTIC RISK SCORE")
    print("-"*60)
    print(f"Risk Score : {final_result['risk_score']} / 100")
    print(f"Risk Level : {final_result['risk_level']}")
    print("This score combines ML + Rule Engine + Email + URL analysis.")
    print("It is NOT the machine learning fraud probability.")

    print("\n6. FINAL VERDICT")
    print("-" * 60)

    risk_level = final_result["risk_level"].lower()

    needs_verification = False

    # Important warning indicators
    for reason in url_result["reasons"]:

        category = reason.get("category", "").lower()

        if category in [
            "reserved domain",
            "reserved tld",
            "private ip",
            "shortened url"
        ]:
            needs_verification = True
            break


    for reason in email_result["reasons"]:

        category = reason.get("category", "").lower()

        if category in [
            "reserved domain",
            "reserved tld"
        ]:
            needs_verification = True
            break


    if risk_level == "high":

        print("🔴 HIGH RISK JOB")

        print("\nRecommendation:")
        print("Avoid making payments or sharing sensitive information.")
        print("Verify the employer through official channels before proceeding.")

    elif needs_verification:

        print("🟡 NEEDS VERIFICATION")

        print("\nRecommendation:")
        print("Some information could not be fully trusted or verified.")
        print("Verify the company website and recruiter before continuing.")

    else:

        print("🟢 LIKELY GENUINE JOB")

        print("\nRecommendation:")
        print("Proceed with normal caution.")
        print("Verify recruiter identity before sharing sensitive information.")


    # =========================================================
    # RAG EXPLANATION
    # =========================================================

    ai_result = None

    print("\n" + "=" * 60)
    print("          GENERATING AI EXPLANATION")
    print("=" * 60)

    try:

        ai_result = explain_job_risk(

            job_description=job_description,

            source_url=source_url,

            ml_prediction=ml_prediction,

            risk_result=final_result,

            final_verdict=(
                "NEEDS VERIFICATION"
                if needs_verification
                else final_result["risk_level"]
            ),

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

    print("\n" + "=" * 60)
    print("              ANALYSIS COMPLETED")
    print("=" * 60)

    return {
        "success": True,
        "job_description": job_description,
        "ml_prediction": ml_prediction,
        "fake_probability": fake_probability,
        "rule_result": rule_result,
        "email_result": email_result,
        "url_result": url_result,
        "final_result": final_result,
        "ai_result": ai_result
    }

if __name__ == "__main__":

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

    analyze_job(job_description)