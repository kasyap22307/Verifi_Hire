
import re
from urllib.parse import urlparse


def process_input(input_type, value):
    """
    Validate and prepare user input for VerifiHire.

    Supported input types:
    1. text - pasted job description
    2. url  - public job posting URL
    """

    if not isinstance(value, str) or not value.strip():
        raise ValueError("Input cannot be empty.")

    input_type = input_type.strip().lower()

    # --------------------------------
    # OPTION 1: PASTED JOB DESCRIPTION
    # --------------------------------

    if input_type == "text":

        job_description = value.strip()

        # Normalize unnecessary spaces while preserving line breaks
        job_description = re.sub(
            r"[ \t]+",
            " ",
            job_description
        )

        job_description = re.sub(
            r"\n{3,}",
            "\n\n",
            job_description
        )

        if len(job_description) < 20:
            raise ValueError(
                "Please provide a more complete job description."
            )

        return {
            "input_type": "text",
            "job_description": job_description,
            "source_url": None
        }

    # --------------------------------
    # OPTION 2: JOB POSTING URL
    # --------------------------------

    elif input_type == "url":

        posting_url = value.strip()

        try:
            parsed_url = urlparse(posting_url)

            if parsed_url.scheme not in ("http", "https"):
                raise ValueError("Only HTTP and HTTPS URLs are supported.")

            if not parsed_url.hostname:
                raise ValueError("Invalid job posting URL.")

            if parsed_url.username or parsed_url.password:
                raise ValueError("URLs containing login credentials are not allowed.")

        except ValueError:
            raise
        except Exception:
            raise ValueError("Invalid URL format.")

        return {
            "input_type": "url",
            "job_description": None,
            "source_url": posting_url
        }

    else:
        raise ValueError(
            "Invalid input type. Choose 'text' or 'url'."
        )
