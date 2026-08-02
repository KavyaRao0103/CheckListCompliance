import os
import tempfile

import streamlit as st
import pandas as pd

from backend.pdf_reader import extract_pdf_pages
from backend.chunker import chunk_pages
from backend.embedding import (
    load_embedding_model,
    generate_embeddings
)
from backend.vector_db import (
    build_faiss_index,
    search_faiss
)
from backend.checklist import (
    load_checklist
)
from backend.verifier import (
    verify_requirement
)
from backend.report import (
    create_report
)


# -----------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------

st.set_page_config(
    page_title="Checklist Compliance",
    page_icon="✅",
    layout="wide"
)


# -----------------------------------------
# TITLE
# -----------------------------------------

st.title(
    "✅ Checklist Compliance Verification System"
)

st.write(
    """
Upload a product manual PDF and a compliance checklist.
The system will analyze the manual and determine whether
each checklist requirement is satisfied.
"""
)


# -----------------------------------------
# SIDEBAR
# -----------------------------------------

st.sidebar.header(
    "Configuration"
)

model_name = st.sidebar.text_input(
    "Ollama Model",
    value="llama3.2"
)

top_k = st.sidebar.slider(
    "Number of relevant sections",
    min_value=1,
    max_value=10,
    value=5
)


# -----------------------------------------
# FILE UPLOAD
# -----------------------------------------

pdf_file = st.file_uploader(
    "Upload Product Manual PDF",
    type=["pdf"]
)

checklist_file = st.file_uploader(
    "Upload Checklist",
    type=["csv", "xlsx", "xls"]
)


# -----------------------------------------
# PROCESS BUTTON
# -----------------------------------------

if st.button(
    "🚀 Run Compliance Check",
    type="primary"
):

    if pdf_file is None:

        st.error(
            "Please upload a product manual PDF."
        )

        st.stop()

    if checklist_file is None:

        st.error(
            "Please upload a checklist."
        )

        st.stop()


    # -------------------------------------
    # CREATE TEMPORARY FILES
    # -------------------------------------

    with tempfile.TemporaryDirectory() as temp_dir:

        pdf_path = os.path.join(
            temp_dir,
            pdf_file.name
        )

        checklist_path = os.path.join(
            temp_dir,
            checklist_file.name
        )

        with open(
            pdf_path,
            "wb"
        ) as f:

            f.write(
                pdf_file.getbuffer()
            )

        with open(
            checklist_path,
            "wb"
        ) as f:

            f.write(
                checklist_file.getbuffer()
            )


        # ---------------------------------
        # STEP 1: EXTRACT PDF
        # ---------------------------------

        with st.spinner(
            "Reading product manual..."
        ):

            pages = extract_pdf_pages(
                pdf_path
            )

        if not pages:

            st.error(
                "No text could be extracted from the PDF. "
                "The PDF may be scanned or image-based."
            )

            st.stop()

        st.success(
            f"Extracted text from "
            f"{len(pages)} pages."
        )


        # ---------------------------------
        # STEP 2: CHUNK PDF
        # ---------------------------------

        with st.spinner(
            "Splitting manual into sections..."
        ):

            chunks = chunk_pages(
                pages
            )

        st.info(
            f"Created {len(chunks)} searchable sections."
        )


        # ---------------------------------
        # STEP 3: LOAD EMBEDDING MODEL
        # ---------------------------------

        with st.spinner(
            "Loading AI embedding model..."
        ):

            embedding_model = (
                load_embedding_model()
            )


        # ---------------------------------
        # STEP 4: GENERATE EMBEDDINGS
        # ---------------------------------

        with st.spinner(
            "Creating semantic search index..."
        ):

            chunk_texts = [
                chunk["text"]
                for chunk in chunks
            ]

            embeddings = (
                generate_embeddings(
                    embedding_model,
                    chunk_texts
                )
            )

            index = (
                build_faiss_index(
                    embeddings
                )
            )


        # ---------------------------------
        # STEP 5: READ CHECKLIST
        # ---------------------------------

        try:

            requirements = (
                load_checklist(
                    checklist_path
                )
            )

        except Exception as e:

            st.error(
                str(e)
            )

            st.stop()


        if not requirements:

            st.error(
                "No requirements found in checklist."
            )

            st.stop()


        st.info(
            f"Found {len(requirements)} "
            f"checklist requirements."
        )


        # ---------------------------------
        # STEP 6: VERIFY REQUIREMENTS
        # ---------------------------------

        results = []

        progress_bar = st.progress(
            0
        )

        status_text = st.empty()

        for i, item in enumerate(
            requirements
        ):

            requirement = item[
                "requirement"
            ]

            status_text.write(
                f"Checking requirement "
                f"{i + 1} of "
                f"{len(requirements)}: "
                f"{requirement}"
            )


            # Generate query embedding

            query_embedding = (
                generate_embeddings(
                    embedding_model,
                    [requirement]
                )
            )


            # Search manual

            retrieved_chunks = (
                search_faiss(
                    index,
                    query_embedding,
                    chunks,
                    top_k=top_k
                )
            )


            # LLM verification

            verification = (
                verify_requirement(
                    requirement,
                    retrieved_chunks,
                    model_name
                )
            )


            # Find best similarity score

            best_score = 0

            if retrieved_chunks:

                best_score = (
                    retrieved_chunks[0]
                    .get(
                        "similarity_score",
                        0
                    )
                )


            # Get the page number from the most relevant
            # retrieved manual section

            best_page = "Not found"

            if retrieved_chunks:

                best_page = retrieved_chunks[0].get(
                    "page",
                    "Not found"
                )


            result = {

                "id": item["id"],

                "requirement":
                    requirement,

                "status":
                    verification["status"],

                "confidence":
                    verification["confidence"],

                "evidence":
                    verification["evidence"],

                "reason":
                    verification["reason"],

                "page":
                    best_page,

                "similarity_score":
                    round(
                        best_score,
                        4
                    )
            }


            results.append(
                result
            )


            progress_bar.progress(
                (i + 1) /
                len(requirements)
            )


        status_text.success(
            "Compliance verification completed!"
        )


        # ---------------------------------
        # STEP 7: DISPLAY RESULTS
        # ---------------------------------

        st.header(
            "📊 Compliance Results"
        )


        results_df = pd.DataFrame(
            results
        )


        # Summary

        total = len(
            results
        )

        passed = sum(
            1 for r in results
            if r["status"] == "PASS"
        )

        failed = total - passed


        col1, col2, col3 = st.columns(3)


        with col1:

            st.metric(
                "Total Requirements",
                total
            )


        with col2:

            st.metric(
                "PASS",
                passed
            )


        with col3:

            st.metric(
                "FAIL",
                failed
            )


        # Results table

        st.dataframe(
            results_df,
            use_container_width=True,
            hide_index=True
        )


        # ---------------------------------
        # STEP 8: DETAILED RESULTS
        # ---------------------------------

        st.header(
            "🔎 Detailed Evidence"
        )


        for result in results:

            if result["status"] == "PASS":

                title = (
                    f"✅ {result['requirement']}"
                )

            else:

                title = (
                    f"❌ {result['requirement']}"
                )


            with st.expander(
                title
            ):

                st.write(
                    f"**Status:** "
                    f"{result['status']}"
                )

                st.write(
                    f"**Confidence:** "
                    f"{result['confidence']}"
                )

                st.write(
                    f"**Page:** "
                    f"{result['page']}"
                )

                st.write(
                    f"**Evidence:** "
                    f"{result['evidence']}"
                )

                st.write(
                    f"**Reason:** "
                    f"{result['reason']}"
                )


        # ---------------------------------
        # STEP 9: GENERATE REPORT
        # ---------------------------------

        os.makedirs(
            "reports",
            exist_ok=True
        )

        report_path = os.path.join(
            "reports",
            "compliance_report.xlsx"
        )


        create_report(
            results,
            report_path
        )


        # ---------------------------------
        # STEP 10: DOWNLOAD REPORT
        # ---------------------------------

        st.header(
            "📥 Download Report"
        )


        with open(
            report_path,
            "rb"
        ) as file:

            st.download_button(
                label=(
                    "Download Excel Compliance Report"
                ),

                data=file,

                file_name=(
                    "compliance_report.xlsx"
                ),

                mime=(
                    "application/"
                    "vnd.openxmlformats-officedocument"
                    ".spreadsheetml.sheet"
                )
            )