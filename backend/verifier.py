import json
import re
import ollama


def build_prompt(
    requirement,
    retrieved_chunks
):
    """
    Build a compliance verification prompt.
    """

    manual_content = ""

    for i, chunk in enumerate(
        retrieved_chunks,
        start=1
    ):

        manual_content += (
            f"\n--- Evidence Section {i} "
            f"(Page {chunk['page']}) ---\n"
        )

        manual_content += chunk["text"]

    prompt = f"""
You are a strict product compliance auditor.

Your task is to determine whether a checklist requirement
is satisfied by the provided product manual evidence.

IMPORTANT RULES:

1. Use ONLY the provided manual evidence.
2. Do not use outside knowledge.
3. PASS only if the manual clearly and explicitly supports
   the requirement.
4. FAIL if the requirement is not supported.
5. If the evidence is ambiguous or insufficient, return FAIL.
6. Do not assume that missing information means compliance.
7. Return ONLY valid JSON.
8. Keep the evidence short and quote the relevant sentence
   from the manual.
9. If no supporting evidence exists, evidence should be
   "Not found in the provided manual evidence."

CHECKLIST REQUIREMENT:
{requirement}

PRODUCT MANUAL EVIDENCE:
{manual_content}

Return exactly this JSON format:

{{
    "status": "PASS" or "FAIL",
    "confidence": 0,
    "evidence": "Short supporting quote or Not found",
    "reason": "Short explanation",
    "page": "Page number or Not found"
}}
"""

    return prompt


def clean_json_response(response_text):
    """
    Clean possible Markdown code fences
    from the LLM response.
    """

    response_text = response_text.strip()

    response_text = re.sub(
        r"```json",
        "",
        response_text,
        flags=re.IGNORECASE
    )

    response_text = re.sub(
        r"```",
        "",
        response_text
    )

    return response_text.strip()


def verify_requirement(
    requirement,
    retrieved_chunks,
    model_name="llama3.2"
):
    """
    Verify a single checklist requirement
    using the Ollama local LLM.
    """

    prompt = build_prompt(
        requirement,
        retrieved_chunks
    )

    try:

        response = ollama.chat(
            model=model_name,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        response_text = response["message"]["content"]

        response_text = clean_json_response(
            response_text
        )

        result = json.loads(
            response_text
        )

        status = str(
            result.get(
                "status",
                "FAIL"
            )
        ).upper()

        if status not in [
            "PASS",
            "FAIL"
        ]:

            status = "FAIL"

        return {
            "status": status,
            "confidence": result.get(
                "confidence",
                0
            ),
            "evidence": result.get(
                "evidence",
                "Not found"
            ),
            "reason": result.get(
                "reason",
                "Unable to determine compliance."
            ),
            "page": result.get(
                "page",
                "Not found"
            )
        }

    except Exception as e:

        return {
            "status": "FAIL",
            "confidence": 0,
            "evidence": "Not found",
            "reason": f"Verification error: {str(e)}",
            "page": "Not found"
        }