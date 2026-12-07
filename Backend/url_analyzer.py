from urllib.parse import urlparse
import ipaddress

SUSPICIOUS_TLDS = {
    "xyz",
    "top",
    "click",
    "work",
    "buzz",
    "gq",
    "tk",
    "ml",
    "cf"
}

SHORTENERS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "goo.gl",
    "is.gd",
    "cutt.ly",
    "rebrand.ly"
}


class URLAnalyzer:

    def analyze(self, url):

        result = {
            "module": "URL Analyzer",
            "score": 0,
            "status": "Safe",
            "reasons": []
        }

        try:

            parsed = urlparse(url)

            # HTTPS Check
            if parsed.scheme != "https":
                result["score"] += 15
                result["status"] = "Risk"

                result["reasons"].append({
                    "category": "Security",
                    "message": "Website is not using HTTPS.",
                    "matched": parsed.scheme
                })

            domain = parsed.netloc.lower()

            if domain.startswith("www."):
                domain = domain[4:]

            # URL Shortener
            if domain in SHORTENERS:

                result["score"] += 20
                result["status"] = "Risk"

                result["reasons"].append({
                    "category": "Shortened URL",
                    "message": "Shortened URL detected.",
                    "matched": domain
                })

            # IP Address
            try:

                ipaddress.ip_address(domain)

                result["score"] += 25
                result["status"] = "Risk"

                result["reasons"].append({
                    "category": "IP Address",
                    "message": "IP address used instead of domain.",
                    "matched": domain
                })

            except ValueError:
                pass

            # Suspicious TLD
            if "." in domain:

                tld = domain.split(".")[-1]

                if tld in SUSPICIOUS_TLDS:

                    result["score"] += 20
                    result["status"] = "Risk"

                    result["reasons"].append({
                        "category": "Suspicious TLD",
                        "message": f"Suspicious top-level domain (.{tld}).",
                        "matched": tld
                    })

        except Exception:

            result["score"] += 30
            result["status"] = "Risk"

            result["reasons"].append({
                "category": "Invalid URL",
                "message": "Invalid URL format.",
                "matched": url
            })

        return result


if __name__ == "__main__":

        analyzer = URLAnalyzer()

        urls = [
            "https://careers.microsoft.com",
            "http://fake-job.xyz",
            "https://bit.ly/joboffer",
            "https://192.168.1.1/login"
        ]

        for url in urls:

            print("=" * 60)
            print("URL:", url)
            result = analyzer.analyze(url)

            print("=" * 60)
            print("URL    :", url)
            print("Score  :", result["score"])
            print("Status :", result["status"])
            
            print("\nReasons:")
            
            if result["reasons"]:
            
                for item in result["reasons"]:
                
                    print(f"\nCategory : {item['category']}")
                    print(f"Reason   : {item['message']}")
                    print(f"Matched  : {item['matched']}")
            
            else:
            
                print("No issues detected.")