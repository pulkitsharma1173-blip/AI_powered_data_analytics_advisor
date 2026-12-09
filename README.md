
# AI-Powered Data Analytics Advisor

A Streamlit application that profiles uploaded CSV/Excel datasets and uses the Gemini API to generate dataset-specific analytical and machine-learning recommendations.

## Features
- CSV, XLSX and XLS upload
- Automatic row/column and data-type inspection
- Missing-value, uniqueness and duplicate-row profiling
- Numeric descriptive statistics
- User-supplied business context
- Gemini-generated analytical objectives, target/input variable suggestions, ranked methods, justifications, validation approaches, business applications and limitations
- Downloadable recommendation report

## Run locally
1. Install Python 3.10 or later.
2. Open a terminal in this project folder.
3. Create and activate a virtual environment (recommended).
4. Install dependencies:
   `pip install -r requirements.txt`
5. Create a Gemini API key at https://aistudio.google.com/app/apikey
6. Run:
   `streamlit run app.py`
7. Paste your API key in the sidebar. Optionally set `GEMINI_API_KEY` as an environment variable instead.

## Deploy (Streamlit Community Cloud)
1. Create a GitHub repository and upload `app.py`, `requirements.txt`, and this README.
2. Sign in at https://share.streamlit.io/ and deploy the repository.
3. In the app's deployment settings, add a secret:
   `GEMINI_API_KEY = "your-key"`
4. Deploy and copy the public application URL for submission.

Never commit your API key to GitHub or share it in screenshots.

## Dataset suggestions for testing
Use independently downloaded, non-confidential datasets. Suitable options include:
- UCI Machine Learning Repository: https://archive.ics.uci.edu/
- Kaggle Datasets: https://www.kaggle.com/datasets
- data.gov.in: https://www.data.gov.in/

For an agribusiness-oriented demonstration, search those repositories for crop yield, agricultural production, rainfall, soil, market prices, or farm survey datasets. Keep the source URL and dataset license/attribution with your submission.

## Important limitations
- The app profiles the uploaded data locally, then sends a compact column profile and up to eight sample rows to Gemini. Do not upload confidential, personal, or commercially sensitive data.
- Gemini recommendations are advisory. They are not proof that an algorithm will perform well.
- The application does not train models. The assignment says actual model training is not mandatory.
- Model availability and API pricing/quotas depend on the Google AI Studio account and current Gemini API terms.


## Final submission checklist
1. Run `pip install -r requirements.txt`.
2. Run `streamlit run app.py`.
3. Create a Gemini API key at https://aistudio.google.com/app/apikey.
4. Test the included synthetic agriculture CSV.
5. Test at least one independently sourced public dataset and record its source/attribution.
6. Deploy this GitHub repository on https://share.streamlit.io/.
7. Add `GEMINI_API_KEY` in the deployment Secrets settings.
8. Test the public URL and submit that URL with the project description.
