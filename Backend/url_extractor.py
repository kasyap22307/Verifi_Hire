import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse


# ==========================================
# CONFIGURATION
# ==========================================

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

TIMEOUT = 15
MIN_CONTENT_LENGTH = 100


BLOCKED_INDICATORS = [
    "cookies are disabled",
    "enable cookies",
    "please wait",
    "access denied",
    "verify you are human",
    "captcha",
    "checking your browser",
    "robot verification",
    "enable javascript to continue",
    "unusual traffic detected"
]


# ==========================================
# FAILURE RESPONSE
# ==========================================

def extraction_failed(url, message):

    return {
        "success": False,
        "job_description": None,
        "source_url": url,
        "message": message
    }


# ==========================================
# URL VALIDATION
# ==========================================

def validate_url(url):

    if not isinstance(url, str) or not url.strip():
        return False

    parsed = urlparse(url.strip())

    if parsed.scheme not in ("http", "https"):
        return False

    if not parsed.hostname:
        return False

    if parsed.username or parsed.password:
        return False

    return True


# ==========================================
# EXTRACT TEXT
# ==========================================

def extract_page_text(html):

    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    for element in soup([
        "script",
        "style",
        "nav",
        "footer",
        "header",
        "noscript",
        "svg",
        "iframe"
    ]):
        element.decompose()


    main_content = (
        soup.find("main")
        or soup.find("article")
        or soup.body
        or soup
    )


    text = main_content.get_text(
        separator="\n",
        strip=True
    )


    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]


    return "\n".join(lines)



# ==========================================
# BLOCK CHECK
# ==========================================

def is_blocked_page(text):

    text = text.lower()

    for item in BLOCKED_INDICATORS:

        if item in text:
            return True

    return False



# ==========================================
# MAIN EXTRACTOR
# ==========================================

def extract_job_content(url):

    try:

        print("\n[1] Validating URL...")


        if not validate_url(url):

            return extraction_failed(
                url,
                "Invalid URL."
            )


        print("[2] Fetching webpage...")


        response = requests.get(
            url,
            headers=HEADERS,
            timeout=TIMEOUT,
            allow_redirects=True
        )


        response.raise_for_status()


        print("[3] Webpage received successfully")


        print("[4] Extracting text...")


        job_description = extract_page_text(
            response.text
        )


        print(
            "[5] Extracted characters:",
            len(job_description)
        )


        if is_blocked_page(job_description):

            return extraction_failed(
                response.url,
                "Website blocked automated access."
            )


        if len(job_description) < MIN_CONTENT_LENGTH:

            return extraction_failed(
                response.url,
                (
                    "Insufficient content extracted. "
                    "Website may use JavaScript rendering."
                )
            )


        print("[6] Extraction completed successfully")


        return {

            "success": True,

            "job_description": job_description,

            "source_url": response.url,

            "message": "Content extracted successfully."

        }



    except requests.exceptions.Timeout:

        return extraction_failed(
            url,
            "Website request timed out."
        )


    except requests.exceptions.RequestException as error:

        return extraction_failed(
            url,
            f"Request failed: {error}"
        )


    except Exception as error:

        return extraction_failed(
            url,
            f"Unexpected error: {error}"
        )



# ==========================================
# TEST
# ==========================================

if __name__ == "__main__":

    test_url = (
        "https://unstop.com/jobs/"
        "business-intelligence-engineer-phonepe-1834165"
    )


    result = extract_job_content(test_url)


    print("\nRESULT")
    print("="*50)

    print("Success:", result["success"])

    print("Message:", result["message"])


    if result["success"]:

        print(
            "\nPreview:"
        )

        print(
            result["job_description"][:1000]
        )