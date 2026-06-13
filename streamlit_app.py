import streamlit as st
import pandas as pd
import tempfile
from optimizer import remove_duplicate_poles

st.set_page_config(
    page_title="Pole Coordinate Optimizer",
    page_icon="📍"
)

st.title("📍 Pole Coordinate Optimizer")

uploaded_file = st.file_uploader(
    "Upload CSV or Excel File",
    type=["csv", "xlsx"]
)

distance_threshold = st.slider(
    "Duplicate Distance Threshold (meters)",
    min_value=1,
    max_value=100,
    value=30
)

if uploaded_file is not None:

    try:

        # Read uploaded file
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)

        st.success("File loaded successfully")

        st.write("Preview")

        st.dataframe(df.head())

        # Save temp file
        temp_input = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".csv"
        )

        df.to_csv(temp_input.name, index=False)

        output_file = "cleaned_poles.csv"

        success, report = remove_duplicate_poles(
            temp_input.name,
            output_file,
            distance_threshold
        )

        if success:

            st.success("Duplicates removed successfully")

            st.json(report)

            cleaned_df = pd.read_csv(output_file)

            st.dataframe(cleaned_df)

            with open(output_file, "rb") as f:
                st.download_button(
                    "📥 Download Cleaned CSV",
                    f,
                    file_name="cleaned_poles.csv",
                    mime="text/csv"
                )

        else:
            st.error("Duplicate removal failed")

    except Exception as e:
        st.error(str(e))