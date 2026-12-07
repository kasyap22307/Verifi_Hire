import re

FREE_EMAIL_PROVIDERS = {
    "gmail.com",
    "yahoo.com",
    "outlook.com",
    "hotmail.com",
    "icloud.com",
    "aol.com",
    "proton.me",
    "protonmail.com",
    "zoho.com",
    "rediffmail.com"
}


class EmailAnalyzer:

    def analyze(self, email):

        result = {
            "module": "Email Analyzer",
            "score": 0,
            "status": "Safe",
            "reasons": []
        }

        email = email.strip().lower()

        # Validate email format
        pattern = r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'

        if not re.match(pattern, email):

            result["score"] += 40
            result["status"] = "Risk"

            result["reasons"].append({
                "category": "Invalid Email",
                "message": "Invalid email format.",
                "matched": email
            })

            return result

        domain = email.split("@")[1]

        # Free email provider
        if domain in FREE_EMAIL_PROVIDERS:

            result["score"] += 20
            result["status"] = "Risk"

            result["reasons"].append({
                "category": "Free Email",
                "message": "Free email provider used.",
                "matched": domain
            })

        return result


if __name__ == "__main__":

    analyzer = EmailAnalyzer()

    emails = [
        "careers@microsoft.com",
        "microsoftjobs@gmail.com",
        "hr@yahoo.com",
        "invalid-email"
    ]

    for email in emails:

        print("=" * 50)

        print("Email :", email)

        result = analyzer.analyze(email)

        print("=" * 60)
        print("Email :", email)
        print(f"Score  : {result['score']}")
        print(f"Status : {result['status']}")

        print("\nReasons:")

        if result["reasons"]:
            for item in result["reasons"]:
                print(f"\nCategory : {item['category']}")
                print(f"Reason   : {item['message']}")
                print(f"Matched  : {item['matched']}")
        else:
            print("No issues detected.")