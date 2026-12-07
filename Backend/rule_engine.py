
import json


class RuleEngine:

    def __init__(self, rule_file):

        with open(rule_file, "r", encoding="utf-8") as file:
            self.rules = json.load(file)

    def analyze(self, text):

        text = text.lower()

        total_score = 0
        reasons = []

        for rule in self.rules:

            for keyword in rule["keywords"]:

                if keyword.lower() in text:

                    total_score += rule["score"]

                    reasons.append({
                        "category": rule["category"],
                        "message": rule["reason"],
                        "matched": keyword
                    })

                    # Count each category only once
                    break

        status = "Safe"

        if total_score > 0:
            status = "Risk"

        return {
            "module": "Rule Engine",
            "score": total_score,
            "status": status,
            "reasons": reasons
        }


if __name__ == "__main__":

    RULE_FILE = r"E:\VerifiHire\Rules\fraud_rules.json"

    engine = RuleEngine(RULE_FILE)

    sample_text = """
    Microsoft Internship

    Registration fee is Rs.500.

    Contact HR through WhatsApp.

    Immediate joining.

    No interview required.
    """

    result = engine.analyze(sample_text)

    print("=" * 50)
    print("RULE ENGINE RESULT")
    print("=" * 50)

    print(f"Risk Score : {result['score']}")
    print(f"Status     : {result['status']}")

    print("\nReasons:")

    for item in result["reasons"]:

        print(f"\nCategory : {item['category']}")
        print(f"Reason   : {item['message']}")
        print(f"Matched  : {item['matched']}")

    print("\n" + "=" * 50)
