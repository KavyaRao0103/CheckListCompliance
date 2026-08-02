import pandas as pd
from datetime import datetime


def create_report(
    results,
    output_path
):
    """
    Create an Excel compliance report.
    """

    rows = []

    for result in results:

        rows.append({
            "Checklist ID": result.get(
                "id",
                ""
            ),

            "Requirement": result.get(
                "requirement",
                ""
            ),

            "Status": result.get(
                "status",
                ""
            ),

            "Confidence": result.get(
                "confidence",
                ""
            ),

            "Evidence": result.get(
                "evidence",
                ""
            ),

            "Reason": result.get(
                "reason",
                ""
            ),

            "Page": result.get(
                "page",
                ""
            ),

            "Similarity Score": result.get(
                "similarity_score",
                ""
            )
        })

    df = pd.DataFrame(rows)

    summary = pd.DataFrame([
        {
            "Report Generated": datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ),

            "Total Requirements": len(results),

            "Passed": sum(
                1 for r in results
                if r["status"] == "PASS"
            ),

            "Failed": sum(
                1 for r in results
                if r["status"] == "FAIL"
            )
        }
    ])

    with pd.ExcelWriter(
        output_path,
        engine="openpyxl"
    ) as writer:

        summary.to_excel(
            writer,
            sheet_name="Summary",
            index=False
        )

        df.to_excel(
            writer,
            sheet_name="Compliance Results",
            index=False
        )

    return output_path