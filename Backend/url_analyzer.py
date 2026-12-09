from urllib.parse import urlparse
import ipaddress


# ==========================================
# URL SHORTENERS
# ==========================================

SHORTENERS = {
    "bit.ly",
    "tinyurl.com",
    "goo.gl",
    "t.co",
    "ow.ly",
    "buff.ly",
    "is.gd",
    "cutt.ly",
    "rb.gy",
    "shorturl.at"
}

# ==========================================
# RESERVED / TEST DOMAINS
# ==========================================

RESERVED_DOMAINS = {
    "example.com",
    "example.org",
    "example.net",
    "localhost"
}

RESERVED_TLDS = {
    "example",
    "invalid",
    "test"
}
# ==========================================
# SUSPICIOUS TLDS
# ==========================================

SUSPICIOUS_TLDS = {
    "xyz",
    "top",
    "click",
    "gq",
    "tk",
    "cf",
    "ml",
    "ga"
}


# ==========================================
# URL ANALYZER
# ==========================================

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

            if (
                parsed.scheme.lower() not in ("http", "https")
                or not parsed.hostname
                or parsed.username
                or parsed.password
            ):
                raise ValueError("Invalid URL")

            domain = parsed.hostname.lower()

            if domain.startswith("www."):
                domain = domain[4:]
            # Reserved domains (documentation/testing)
            if domain in RESERVED_DOMAINS:

                result["score"] += 25

                result["reasons"].append({
                "category": "Reserved Domain",
                "message": "Reserved or testing domain detected. This is not a real company website.",
                "matched": domain
                })
            # HTTPS check
            if parsed.scheme.lower() != "https":

                result["score"] += 15

                result["reasons"].append({
                    "category": "Security",
                    "message": "Website is not using HTTPS.",
                    "matched": parsed.scheme
                })

            # URL Shortener
            if domain in SHORTENERS:

                result["score"] += 20

                result["reasons"].append({
                    "category": "Shortened URL",
                    "message": "Shortened URL detected.",
                    "matched": domain
                })

            # IP Address
            try:

                ip = ipaddress.ip_address(domain)

                if (
                    ip.is_private
                    or ip.is_loopback
                    or ip.is_reserved
                    or ip.is_link_local
                ):

                    result["score"] += 30

                    result["reasons"].append({
                        "category": "Private IP",
                        "message": "Private or local IP address detected. Legitimate public job websites should not use local network addresses.",
                        "matched": domain
                    })

                else:
                
                    result["score"] += 25

                    result["reasons"].append({
                        "category": "IP Address",
                        "message": "Public IP address used instead of a domain name.",
                        "matched": domain
                    })

            except ValueError:
                pass

            # Suspicious TLD
            if "." in domain:

                tld = domain.split(".")[-1]

                if tld in SUSPICIOUS_TLDS:

                    result["score"] += 20

                    result["reasons"].append({
                        "category": "Suspicious TLD",
                        "message": f"Suspicious top-level domain (.{tld}).",
                        "matched": tld
                    })
            # Reserved TLDs
            if "." in domain:

                tld = domain.split(".")[-1]

            if tld in RESERVED_TLDS:

                result["score"] += 25

                result["reasons"].append({
                "category": "Reserved TLD",
                "message": f"The '.{tld}' top-level domain is reserved for documentation/testing and is not used by legitimate organizations.",
                "matched": tld
                })        

            if result["score"] > 0:
                result["status"] = "Risk"

        except Exception as error:

            result["score"] = 30
            result["status"] = "Risk"

            result["reasons"].append({
                "category": "Invalid URL",
                "message": f"Invalid URL: {error}",
                "matched": str(url)
            })

        return result