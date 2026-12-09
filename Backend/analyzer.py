from predict import analyze_job
from url_extractor import extract_job_content


def analyze(input_data, input_type="text"):
    """
    Main backend pipeline.

    Parameters
    ----------
    input_data : str
        Either a job description or a job URL.

    input_type : str
        "text" -> input_data is already a job description.
        "url"  -> input_data is a job posting URL.
    """

    if not input_data:
        return {
            "success": False,
            "message": "No input provided."
        }

    # ----------------------------------------
    # TEXT INPUT
    # ----------------------------------------

    if input_type.lower() == "text":

        return analyze_job(input_data)

    # ----------------------------------------
    # URL INPUT
    # ----------------------------------------

    elif input_type.lower() == "url":

        extraction = extract_job_content(input_data)

        if not extraction["success"]:
            print("\nURL Extraction Failed")
            print("Reason:", extraction["message"])
            print("\nPlease paste the job description manually "
                    "for analysis.")
            return extraction

        result = analyze_job(
        extraction["job_description"],
        source_url=extraction["source_url"]
        )

        result["source_url"] = extraction["source_url"]

        result["extracted_text"] = extraction["job_description"]

        return result

    # ----------------------------------------
    # INVALID INPUT TYPE
    # ----------------------------------------

    return {
        "success": False,
        "message": "Invalid input type."
    }


if __name__ == "__main__":

    print("=" * 60)
    print("VERIFIHIRE ANALYZER")
    print("=" * 60)

    print("\nChoose Input Type")
    print("1. Job Description")
    print("2. Job URL")

    choice = input("\nEnter choice (1/2): ").strip()

    if choice == "1":

        print("\nPaste Job Description")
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

        text = "\n".join(lines).strip()

        analyze(text, "text")

    elif choice == "2":

        url = input("\nEnter Job URL:\n").strip()

        analyze(url, "url")

    else:

        print("Invalid Choice.")