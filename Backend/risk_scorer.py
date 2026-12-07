class RiskScorer:

    def calculate(
        self,
        ml_probability,
        rule_result,
        email_result,
        url_result
    ):

        # -------------------------
        # ML Score (0 - 40)
        # -------------------------

        ml_score = ml_probability * 40

        # -------------------------
        # Rule Engine (0 - 30)
        # -------------------------

        rule_score = min(rule_result["score"], 30)

        # -------------------------
        # Email (0 - 15)
        # -------------------------

        email_score = min(email_result["score"], 15)

        # -------------------------
        # URL (0 - 15)
        # -------------------------

        url_score = min(url_result["score"], 15)

        # -------------------------
        # Final Score
        # -------------------------

        final_score = ml_score + rule_score + email_score + url_score

        final_score = round(min(final_score, 100), 2)

        # -------------------------
        # Risk Level
        # -------------------------

        if final_score >= 75:
            level = "High"

        elif final_score >= 50:
            level = "Medium"

        else:
            level = "Low"

        # -------------------------
        # Merge Reasons
        # -------------------------

        reasons = []

        reasons.extend(rule_result["reasons"])
        reasons.extend(email_result["reasons"])
        reasons.extend(url_result["reasons"])

        return {

            "risk_score": final_score,

            "risk_level": level,

            "ml_probability": round(
                ml_probability * 100,
                2
            ),

            "reasons": reasons

        }


if __name__ == "__main__":

    scorer = RiskScorer()

    rule_result = {

        "score": 35,

        "reasons": [

            {
                "category": "Payment Scam",
                "message": "Registration fee requested.",
                "matched": "registration fee"
            }

        ]

    }

    email_result = {

        "score": 20,

        "reasons": [

            {
                "category": "Email",
                "message": "Free email provider.",
                "matched": "gmail.com"
            }

        ]

    }

    url_result = {

        "score": 15,

        "reasons": [

            {
                "category": "URL",
                "message": "Website is not using HTTPS.",
                "matched": "http"
            }

        ]

    }

    result = scorer.calculate(

        ml_probability=0.92,

        rule_result=rule_result,

        email_result=email_result,

        url_result=url_result

    )

    print("=" * 60)

    print("FINAL RISK RESULT")

    print("=" * 60)

    print("Risk Score :", result["risk_score"])

    print("Risk Level :", result["risk_level"])

    print("ML Confidence :", result["ml_probability"], "%")

    print("\nReasons:\n")

    for item in result["reasons"]:

        print(f"Category : {item['category']}")
        print(f"Reason   : {item['message']}")
        print(f"Matched  : {item['matched']}")
        print()