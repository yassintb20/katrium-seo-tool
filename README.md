# Katrium SEO Intelligence

Streamlit dashboard for an AI-powered SEO audit and content-recommendation tool, built during my AI Engineer internship at **Katrium** (Apr to Aug 2026, remote).

The app is the front end of a Python analysis backend (run in Google Colab and exposed through ngrok). A non-technical marketing team uses it to upload Google Search Console data, launch the analysis and read prioritised recommendations, with zero recurring cost.

## What the full system does

- **Semantic analysis** of about 1,000 search queries and 948 pages from Google Search Console, using multilingual Sentence-BERT embeddings and K-Means clustering (website in EN / FI / SV).
- **Search-intent scoring**: a zero-shot classifier based on semantic anchors (BERT centroids) gives each query a commercial-intent score from 0 to 1.
- **Priority score** for each query: intent score x log(impressions) x 1/position, on a 0 to 100 scale, grouped into four priority levels.
- **Competitor and semantic gap analysis** with SerpApi and TF-IDF: 50 missing terms and 24 content gaps found.
- **RAG content briefs**: a retrieval-augmented pipeline with Llama 3.3 70B (Groq API) produced 28 ready-to-use content briefs.

## This repository: the Streamlit front end

`app.py` lets the user:

- connect to the backend (health check) and enter the Groq and SerpApi keys (never stored in the code);
- upload the Search Console exports (queries and pages CSV files) and start the analysis;
- follow progress live;
- explore results in 7 tabs: Opportunities, Dead pages, Redirects, LSI terms, Content briefs, Competitors and Export.

## Tech stack

Python · Streamlit · Pandas · Requests (REST API calls to the backend) · Sentence-Transformers · scikit-learn · Llama 3.3 via Groq · SerpApi · Google Search Console data

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then paste the backend URL (ngrok) and your API keys in the sidebar.

## Author

**Taibi Mohamed Yassine** · [LinkedIn](https://www.linkedin.com/in/mohammed-yassin-taibi) · [GitHub](https://github.com/yassintb20)
