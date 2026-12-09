import json
import os
from pathlib import Path

import chromadb
from groq import Groq
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer


# ==========================================
# PATH CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

CHROMA_DIR = BASE_DIR / "Rag" / "chromadb"

COLLECTION_NAME = "verifihire_knowledge"


# ==========================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv(BASE_DIR / ".env")

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env file")


# ==========================================
# INITIALIZE GROQ
# ==========================================

groq_client = Groq(api_key=api_key)

GROQ_MODEL = "openai/gpt-oss-20b"


# ==========================================
# LOAD EMBEDDING MODEL
# ==========================================

print("Loading RAG embedding model...")

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")


# ==========================================
# CONNECT TO CHROMADB
# ==========================================

chroma_client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

collection = chroma_client.get_collection(
    name=COLLECTION_NAME
)


# ==========================================
# RETRIEVE RELEVANT KNOWLEDGE
# ==========================================

def retrieve_knowledge(query, top_k=3):

    query_embedding = embedding_model.encode(
        [query]
    ).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(top_k, collection.count())
    )

    retrieved_chunks = []

    if not results["documents"]:
        return retrieved_chunks

    for document, metadata, distance in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):

        retrieved_chunks.append({
            "content": document,
            "source": metadata.get("source", "Unknown"),
            "distance": round(distance, 4)
        })

    return retrieved_chunks


# ==========================================
# GENERATE EXPLANATION USING GROQ
# ==========================================


def explain_job_risk(
    job_description,
    source_url,
    ml_prediction,
    risk_result,
    rule_result,
    email_result,
    url_result,
    ml_probability,
    ml_threshold,
    final_verdict
):

    # --------------------------------------
    # RETRIEVE RELEVANT KNOWLEDGE
    # --------------------------------------

    retrieved_chunks = retrieve_knowledge(
        job_description,
        top_k=3
    )

    knowledge_context = ""

    for index, chunk in enumerate(retrieved_chunks, start=1):

        knowledge_context += (
            f"\nKnowledge {index}\n"
            f"Source: {chunk['source']}\n"
            f"Content: {chunk['content']}\n"
        )

    if not knowledge_context:
        knowledge_context = (
            "No relevant reference information was retrieved."
        )

    # --------------------------------------
    # FORMAT ACTUAL MODULE RESULTS
    # --------------------------------------

    email_evidence = {
    "analysis": email_result
    }

    url_evidence = {
        "analysis": url_result
    }

    module_results = {
        "ml_prediction": ml_prediction,
        "risk_assessment": risk_result,
        "rule_engine": rule_result,
        "email_analysis": email_evidence,
        "url_analysis": url_evidence
    }

    formatted_results = json.dumps(
        module_results,
        indent=2,
        ensure_ascii=False,
        default=str
    )

    # --------------------------------------
    # BUILD EVIDENCE-BASED PROMPT
    # --------------------------------------

    prompt = f"""
You are VerifiHire, an assistant that explains job posting risk assessments.

Your task is to explain the supplied detection results accurately.
The supplied module results are the only evidence for this specific job assessment.

JOB DESCRIPTION:
{job_description[:5000]}

SOURCE URL:
{source_url if source_url else "Not Provided"}

MACHINE LEARNING RESULT:
Prediction: {ml_prediction}
Fake probability: {ml_probability}
Classification threshold: {ml_threshold}

FINAL RISK ASSESSMENT:
{risk_result}

FINAL VERDICT:
{final_verdict}

RULE ENGINE RESULT:
{rule_result}

EMAIL ANALYSIS:
{email_result}

URL ANALYSIS:
{url_result}

RETRIEVED KNOWLEDGE:
{knowledge_context}

STRICT EVIDENCE RULES:

1. Use the supplied module results as the source of truth for detected warning signs.
2. Never invent a detected warning sign, matched phrase, score, or finding.
3. Clearly distinguish:
   - ML fake probability
   - ML classification threshold
   - Final heuristic risk score
   These are different measurements.
4. The final risk score is NOT a probability of fraud.
5. A warning sign is not definitive proof of fraud.
6. Handle URL analysis consistently.

   • If SOURCE URL is "Not Provided" and URL Analysis status is
     "Not Provided", state that URL analysis could not be performed.

   • If a SOURCE URL is provided and URL Analysis status is
     "Safe", explain that the submitted URL appears legitimate
     based on VerifiHire's URL Analyzer.

   • If a SOURCE URL is provided and URL Analysis status is
     "Risk", explain the detected URL risks.

   • Never state that "No URL was provided" when a SOURCE URL
     is available.
7. If no email was found, say that email analysis could not be performed.
8. A free email provider is a caution signal, not proof of fraud.
9. HTTP, uncommon domain extensions, and messaging apps are not
   independently conclusive evidence of fraud.

STRICT REFERENCE RULES:

10. Retrieved knowledge is the ONLY material that can support
    statements attributed to retrieved documents.
11. Before attributing a claim to a source, verify that the exact
    information is explicitly present in the retrieved content.
12. Do not infer that a document supports a claim merely because
    the subject is related to cybersecurity or job fraud.
13. Never invent statements attributed to CERT-In, I4C, NCS,
    government agencies, or any other authority.
14. Never invent page numbers, handbook sections, quotations,
    helpline numbers, email addresses, statistics, or URLs.
15. If the retrieved content does not explicitly support a warning
    sign, write:
    "This warning sign was detected by VerifiHire's own detection
    modules. The retrieved references do not directly confirm it."
16. If no relevant reference information is available, say so.
17. Clearly distinguish retrieved reference information from
    general safety advice.

RECOMMENDATIONS:

18. Tailor recommendations according to the final risk level.

19. If the final risk level is LOW:
    - Recommend proceeding with normal caution.
    - Suggest verifying the recruiter through the official company website.
    - Advise against sharing sensitive personal or financial information until an offer is verified.
    - Do NOT recommend reporting the posting to authorities.

20. If the final risk level is MEDIUM:
    - Recommend independently verifying the company, recruiter, email address, and website.
    - Advise not to pay any registration or processing fees.
    - Suggest confirming interview details before proceeding.

21. If the final risk level is HIGH:
    - Recommend avoiding payments or sharing sensitive information.
    - Suggest reporting the posting to the platform if multiple fraud indicators are present.
    - Recommend applying only through official company websites.

22. Never recommend reporting a posting solely because of one weak warning indicator.

23. Never claim that the company, recruiter, email, or website has been independently verified.

24. The ML model provides a classification and fraud probability only.

25. Attribute individual warning signs only to the module that detected them.

26. Rule Engine findings must come only from rule_result.

27. Email findings must come only from email_result.

28. URL findings must come only from url_result.

29. Never claim that retrieved references confirm all detected warning signs.

30. If retrieved references do not explicitly support a finding, clearly state that it was detected by VerifiHire's own analysis modules.

31. If the URL or email analyzer detects a reserved domain
    (.example, .invalid, .test, localhost), do not suggest that
    the domain may belong to a legitimate company.

32. Clearly state that reserved/testing domains cannot be used
    to verify a real organization identity.
    
OUTPUT REQUIREMENTS:

Use these headings:

1. Overall Assessment
2. Detected Warning Signs
3. Explanation Based on Retrieved References
4. Recommended Safety Actions
5. Important Note

At the end, list the retrieved reference filenames.

Keep the explanation concise and understandable.
Preferably stay below 700 words.
Never invent missing information.
If evidence is insufficient, explicitly acknowledge the limitation.
"""


    # --------------------------------------
    # GENERATE AI EXPLANATION
    # --------------------------------------

    response = groq_client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an evidence-based job-risk explanation "
                    "assistant. Follow the supplied data strictly. "
                    "Never invent findings or verification claims. "
                    "Never treat a warning sign as proof of fraud."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
        max_completion_tokens=2500
    )

    explanation = response.choices[0].message.content

    return {
        "explanation": explanation,
        "retrieved_sources": [
            chunk["source"] for chunk in retrieved_chunks
        ]
    }



# ==========================================
# MODULE TEST
# ==========================================

if __name__ == "__main__":

    sample_result = explain_job_risk(
        job_description=(
            "ABC Technologies is hiring freshers. "
            "Pay a registration fee before joining. "
            "Contact the recruiter through WhatsApp."
        ),
        ml_prediction="FAKE JOB",
        risk_result={
            "risk_score": 78,
            "risk_level": "High"
        },
        rule_result={
            "score": 30,
            "status": "Risk",
            "reasons": [
                "Registration fee",
                "WhatsApp contact"
            ]
        },
        email_result={
            "score": 0,
            "status": "Safe",
            "reasons": []
        },
        url_result={
            "score": 0,
            "status": "Safe",
            "reasons": []
        }
    )

    print("\n========== VERIFIHIRE AI EXPLANATION ==========")

    print(sample_result["explanation"])

    print("\nRetrieved Sources:")

    for source in sample_result["retrieved_sources"]:
        print("-", source)
