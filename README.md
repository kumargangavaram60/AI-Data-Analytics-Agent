# AI Data Analyst Agent

A web application for exploring CSV and Excel datasets. Upload a file to view
summary statistics, missing values, charts, automated insights, and (when
suitable date and numeric columns are present) a 30-period time-series
forecast. You can also ask questions about the uploaded data in natural
language.

## Features

- Upload `.csv` and `.xlsx` files.
- View row counts, column summaries, missing-value counts, and a searchable
  preview of up to 100 rows.
- Create line, bar, and area charts from dataset columns.
- Generate insights, anomaly notes, and recommendations with the Groq API.
- Automatically forecast a numeric series against a detected date/time column
  using Prophet.
- Ask common data questions such as totals, averages, minimums, maximums, row
  counts, missing-value counts, and top/bottom records. These supported
  calculations run against the full uploaded dataset, not just the preview.
- Use Groq-powered conversational answers for questions outside the supported
  deterministic calculations.

## Technology

- **Frontend:** React, Vite, Tailwind CSS, Recharts, Axios
- **Backend:** FastAPI, Pandas, scikit-learn, Prophet
- **AI:** Groq API
- **Conversation memory:** SentenceTransformers and FAISS

## Requirements

- Python 3.10 or later (Python 3.13 is supported by the current dependency
  install on Windows).
- Node.js and npm.
- A Groq API key for AI-generated insights and conversational answers.

Without a Groq key, dataset uploads and supported deterministic calculations
can still work; AI-generated conversational answers require the key.

## Run on Windows

Open PowerShell in the repository directory.

### 1. Install backend dependencies

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Set the Groq key for the current PowerShell session if you want AI-generated
insights and chat:

```powershell
$env:GROQ_API_KEY = "your_groq_api_key"
```

Start the backend:

```powershell
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

### 2. Run the frontend

In a second PowerShell window, from the repository directory:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL printed in the terminal (usually
`http://localhost:5173`). The frontend's development API requests go to
`http://127.0.0.1:8000`.

### Build and serve the frontend from FastAPI

From `frontend`, build the production assets:

```powershell
npm run build
```

Then start the backend from `backend` as above and open
`http://localhost:8000`. FastAPI serves the built frontend when
`frontend/dist` exists.

## API

- `POST /api/v1/analyze` — upload a CSV or Excel file for analysis.
- `POST /api/v1/chat` — ask a question about an uploaded dataset.
- `GET /docs` — interactive API documentation.

## Dataset handling notes

- The explorer preview contains up to 100 rows, but supported calculations
  operate on the complete dataframe retained by the running backend.
- Uploaded data is stored in memory and is lost when the backend process
  restarts. It is not a persistent database.
- Forecasting is attempted only when the dataset has a recognizable date/time
  column and a numeric column.
- Supported upload formats are CSV and Excel `.xlsx`; other formats are not
  accepted.
- The chat assistant is not an unrestricted SQL or Python query engine.

## Tests

From the repository root, activate the backend virtual environment and run:

```powershell
.\backend\venv\Scripts\python.exe -m pytest tests -q
```