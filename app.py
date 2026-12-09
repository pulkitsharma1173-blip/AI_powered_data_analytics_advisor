
import os, io, json, re
import pandas as pd
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="AI-Powered Data Analytics Advisor", page_icon="📊", layout="wide")

st.title("📊 AI-Powered Data Analytics Advisor")
st.caption("Upload a CSV or Excel dataset. The application profiles the data and uses Gemini to recommend suitable analytical methods and machine-learning approaches.")

with st.sidebar:
    st.header("Gemini API")
    api_key = st.text_input("Google AI Studio API key", type="password",
                            value=os.getenv("GEMINI_API_KEY", ""))
    model_name = st.text_input("Gemini model", value=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"))
    st.markdown("Get an API key from [Google AI Studio](https://aistudio.google.com/app/apikey).")
    st.divider()
    st.markdown("**Privacy note:** The uploaded dataset is processed in this app. A compact profile and a limited sample of rows are sent to Gemini for recommendations. Avoid uploading confidential or personally identifiable data.")

uploaded = st.file_uploader("Upload dataset", type=["csv", "xlsx", "xls"])

def load_data(file):
    name = file.name.lower()
    if name.endswith(".csv"):
        return pd.read_csv(file)
    if name.endswith(".xlsx"):
        return pd.read_excel(file, engine="openpyxl")
    return pd.read_excel(file)

def json_safe(value):
    if pd.isna(value):
        return None
    if hasattr(value, "item"):
        value = value.item()
    return value if isinstance(value, (str, int, float, bool)) else str(value)

def profile_data(df):
    rows = []
    for col in df.columns:
        s = df[col]
        examples = [json_safe(x) for x in s.dropna().head(5).tolist()]
        rows.append({
            "column": str(col),
            "dtype": str(s.dtype),
            "missing_count": int(s.isna().sum()),
            "missing_percent": round(float(s.isna().mean() * 100), 2),
            "unique_values": int(s.nunique(dropna=True)),
            "example_values": examples
        })
    numeric = df.select_dtypes(include="number")
    numeric_summary = {}
    if not numeric.empty:
        summary = numeric.describe().round(3)
        numeric_summary = {
            str(col): {str(stat): (None if pd.isna(value) else float(value))
                       for stat, value in summary[col].items()}
            for col in summary.columns
        }
    duplicates = int(df.duplicated().sum())
    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "duplicate_rows": duplicates,
        "columns_profile": rows,
        "numeric_summary": numeric_summary,
        "sample_rows": df.head(8).astype(object).where(pd.notna(df.head(8)), None).to_dict(orient="records")
    }

def gemini_advice(profile, business_context, api_key, model):
    client = genai.Client(api_key=api_key)
    prompt = f"""
You are a senior data scientist and business analytics consultant.
Analyze the supplied dataset profile and sample. Do not assume that the dataset is agricultural.
Generate recommendations specifically for THIS dataset. Do not restrict yourself to a predefined algorithm list:
select any relevant methods from statistics, machine learning, forecasting, optimization, segmentation,
anomaly detection, causal analysis, or other suitable analytical families. Do not force a model when
the data does not support one.

BUSINESS CONTEXT (may be blank): {business_context or "Not supplied"}

DATASET PROFILE:
{json.dumps(profile, ensure_ascii=False, default=str)}

Return a clear report with these sections:
1. Dataset understanding (what the rows/columns appear to represent; distinguish facts from assumptions).
2. Data quality findings and preprocessing actions, prioritized by importance.
3. Possible analytical objectives (at least 3 when justified), with target variable and input variables
   where applicable. If no defensible target exists, say so.
4. For each objective, rank suitable methods/algorithms. Explain why each fits the data, assumptions,
   strengths, weaknesses, and what evidence would make it unsuitable. Avoid generic lists.
5. Best recommended method for each objective and a practical validation/evaluation approach.
6. Useful descriptive and inferential statistical techniques.
7. Business applications and expected outcomes.
8. Limitations, risks, and additional data that would improve the analysis.

Be precise. Never claim to have trained or tested a model. Do not infer causation from correlation.
Use headings and concise tables where useful.
"""
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.25)
    )
    return response.text or "Gemini returned an empty response."

if uploaded:
    try:
        df = load_data(uploaded)
        if df.empty:
            st.error("The uploaded file contains no data rows.")
            st.stop()
        st.success(f"Loaded {uploaded.name} — {df.shape[0]:,} rows × {df.shape[1]:,} columns")
        tab1, tab2, tab3 = st.tabs(["Dataset preview", "Automatic profiling", "AI recommendations"])
        with tab1:
            st.dataframe(df.head(100), use_container_width=True)
            st.caption(f"Showing up to 100 of {len(df):,} rows.")
        profile = profile_data(df)
        with tab2:
            c1, c2, c3 = st.columns(3)
            c1.metric("Rows", f"{profile['rows']:,}")
            c2.metric("Columns", profile["columns"])
            c3.metric("Duplicate rows", profile["duplicate_rows"])
            p_df = pd.DataFrame(profile["columns_profile"])
            st.subheader("Column-level profile")
            st.dataframe(p_df, use_container_width=True, hide_index=True)
            st.subheader("Missing values")
            missing = p_df[p_df["missing_count"] > 0][["column", "missing_count", "missing_percent"]]
            if missing.empty:
                st.info("No missing values detected.")
            else:
                st.dataframe(missing, use_container_width=True, hide_index=True)
            st.subheader("Numeric summary")
            if profile["numeric_summary"]:
                st.dataframe(pd.DataFrame(profile["numeric_summary"]), use_container_width=True)
            else:
                st.info("No numeric columns were detected.")
        with tab3:
            context = st.text_area("Optional business question or context",
                placeholder="Example: Identify factors associated with crop yield and estimate yield for planning.")
            if st.button("Generate dataset-specific recommendations", type="primary"):
                if not api_key:
                    st.error("Enter your Gemini API key in the sidebar first.")
                else:
                    with st.spinner("Gemini is analysing the dataset profile..."):
                        try:
                            advice = gemini_advice(profile, context, api_key, model_name)
                            st.session_state["advice"] = advice
                        except Exception as e:
                            st.error(f"Gemini request failed: {e}")
            if st.session_state.get("advice"):
                st.markdown(st.session_state["advice"])
                st.download_button("Download recommendations (.txt)",
                    st.session_state["advice"], file_name="analytics_recommendations.txt")
    except Exception as e:
        st.error(f"Could not read this file: {e}")
        st.info("Check that the CSV/Excel file is valid and that the first row contains column headers.")
else:
    st.info("Upload a CSV or Excel file to begin.")
    st.markdown("""
    **Workflow**
    1. Upload a dataset.
    2. Review its structure, column types, missing values and duplicates.
    3. Add an optional business question.
    4. Generate dataset-specific recommendations with Gemini.
    5. Download the recommendation report.
    """)
