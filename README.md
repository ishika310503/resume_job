# JDMatch: AI resume-to-job matcher

JDMatch compares resumes against a job description and tells you how well each one fits. For every resume it returns:

- a **match score out of 10**
- a short summary of how well it aligns with the role
- **missing skills**, experience or qualifications
- specific suggestions for improving the resume

It then ranks all resumes and explains why the top one stands out.

It's built as a retrieval-augmented generation (RAG) pipeline in [Langflow](https://www.langflow.org/), with a small Python client that calls the deployed flow.

## How it works

```
Resumes (PDF/DOCX) ─► Text splitter ─► Cloudflare embeddings ─► Astra DB (vector store)
                                                                      │
User question ──────────────────────────────────────► similarity search (top 4)
                                                                      │
Job posting URL ─► URL loader ───────────────┐                        ▼
                                             ├──► Prompt ─► Llama 3.1 8B ─► Scored, ranked report
Retrieved resume chunks ─► Parser ───────────┘
```

1. **Ingest:** resumes are loaded, split into 5,000-character chunks (200 overlap), embedded with `@cf/baai/bge-large-en-v1.5` on Cloudflare Workers AI, and stored in an Astra DB collection.
2. **Retrieve:** the user's question is used to pull the 4 most relevant resume chunks.
3. **Fetch the job:** the job description is scraped from a job-posting URL.
4. **Evaluate:** a reviewer prompt combines the job description and the resumes, and `@cf/meta/llama-3.1-8b-instruct` produces the scored, ranked report. The prompt restricts the model to the resumes provided, to prevent hallucinated candidates.

## Tech stack

| Layer | Tool |
|---|---|
| Orchestration | Langflow |
| Embeddings | Cloudflare Workers AI, `bge-large-en-v1.5` |
| Vector database | DataStax Astra DB |
| LLM | Llama 3.1 8B Instruct (Cloudflare Workers AI) |
| Client | Python, `requests` |

## Repository contents

| File | What it is |
|---|---|
| `jdmatch_flow.json` | The Langflow flow export: import it into Langflow |
| `app.py` | Command-line client that calls the deployed flow |
| `.env.example` | The environment variables the client needs |

## Running it

### 1. Set up the flow in Langflow

1. In Langflow, choose **Import** and select `jdmatch_flow.json`.
2. Add these global variables in Langflow (**Settings → Global Variables**):
   - `CLOUDFLARE_TOKEN`: a Cloudflare Workers AI API token
   - `ASTRADB_TOKEN`: an Astra DB application token
3. In the **CFOpenAI** component, enter your Cloudflare API key, and point the **Astra DB** component at your database.
4. Upload resumes in the **File** component and set the job-posting link in the **URL** component.
5. Test it in the Playground, then copy the flow's API run URL.

### 2. Call it from Python

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then fill in your key and flow URL
python app.py
python app.py "Which resume is the best fit for a backend role, and what is it missing?"
```

## Possible next steps

- A web UI for uploading resumes and pasting a job description
- Structured JSON output, so scores can be sorted and charted
- Support for larger models, to get more detailed feedback
