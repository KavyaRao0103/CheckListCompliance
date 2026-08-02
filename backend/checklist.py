import pandas as pd


def load_checklist(file_path):
    """
    Load checklist from CSV or Excel file.

    Expected column:
        Requirement
    """

    file_path_lower = file_path.lower()

    try:

        if file_path_lower.endswith(".csv"):

            df = pd.read_csv(file_path)

        elif (
            file_path_lower.endswith(".xlsx")
            or file_path_lower.endswith(".xls")
        ):

            df = pd.read_excel(file_path)

        else:

            raise ValueError(
                "Unsupported checklist format. "
                "Use CSV or Excel."
            )

    except Exception as e:

        raise Exception(
            f"Error reading checklist: {str(e)}"
        )

    if "Requirement" not in df.columns:

        raise ValueError(
            "Checklist must contain a column named "
            "'Requirement'."
        )

    df = df.dropna(
        subset=["Requirement"]
    )

    requirements = []

    for index, row in df.iterrows():

        requirement = str(
            row["Requirement"]
        ).strip()

        if requirement:

            requirement_id = (
                str(row["ID"])
                if "ID" in df.columns
                else str(index + 1)
            )

            requirements.append({
                "id": requirement_id,
                "requirement": requirement
            })

    return requirements