# DataMind — AI Data Analyst

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-6-646CFF?style=for-the-badge&logo=vite&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-2.2-150458?style=for-the-badge&logo=pandas&logoColor=white)

**A full-stack AI-powered data analyst. Upload any CSV or Excel file and instantly get insights, charts, anomaly detection, and a natural language Q&A interface — 100% free, no API key needed.**

</div>

---

## What it does

| Feature | Description |
|---|---|
| 📂 **File Upload** | Drag-and-drop CSV or Excel files |
| 🧹 **Auto Cleaning** | Removes duplicates, fills nulls, parses dates, standardises column names |
| 🧠 **AI Insights** | Detects non-obvious patterns — correlations, skew, top performers, gaps |
| ⚠️ **Anomaly Detection** | IQR-based outlier detection, missing data warnings |
| 📊 **Auto Charts** | Generates bar, line, scatter, and pie charts automatically |
| 💬 **Natural Language Q&A** | Ask questions like "Which region has highest revenue?" |
| ⬇️ **Download** | Export the cleaned dataset as CSV |
| 🦙 **Local LLM** | Optional Ollama integration (Llama 3.2 / Mistral) for smarter answers |

---

## Tech Stack

```
Backend          Frontend         AI Engine
────────         ────────         ─────────
FastAPI          React 18         Ollama (optional)
pandas           Vite             Rule-based fallback
scikit-learn     Recharts
uvicorn          Chart.js
python-dotenv    Inter / DM Mono
```

---

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 20+ (LTS)
- Git

### 1. Clone the repo
```bash
git clone https://github.com/Bhavesh-Barde/AI_Data_Analyst.git
cd AI_Data_Analyst
```

### 2. Backend setup
```bash
cd backend

# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python -m venv venv
source venv/bin/activate

pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

Backend runs at: **http://localhost:8000**
Swagger API docs: **http://localhost:8000/docs**

### 3. Frontend setup
```bash
cd frontend
npm install
npm run dev
```

Frontend runs at: **http://localhost:5173**

### 4. Test immediately
Upload the included sample dataset:
```
backend/test_data.csv
```
50 rows of realistic sales data — products, regions, sales reps, revenue, discounts, and customer satisfaction scores.

---

## Project Structure

```
AI_Data_Analyst/
│
├── backend/
│   ├── main.py                 ← FastAPI app entry point
│   ├── requirements.txt        ← Python dependencies
│   ├── test_data.csv           ← Sample dataset
│   │
│   ├── routes/
│   │   ├── upload.py           ← POST /api/upload
│   │   └── analyze.py          ← POST /api/analyze, /api/download-clean
│   │
│   └── agents/
│       ├── insight.py          ← AI insight engine (Ollama + rule-based)
│       ├── cleaner.py          ← Data cleaning pipeline
│       └── viz.py              ← Chart data generator
│
└── frontend/
    ├── index.html
    ├── vite.config.js
    ├── package.json
    │
    └── src/
        ├── main.jsx            ← React entry point
        ├── App.jsx             ← Root component
        ├── api.js              ← Backend API calls
        │
        └── components/
            ├── Uploader.jsx    ← Drag-drop upload + preview
            ├── Dashboard.jsx   ← Tabbed results dashboard
            ├── ChartCard.jsx   ← Chart renderer
            └── QAPanel.jsx     ← Natural language Q&A
```

---

## How it works

```
User uploads CSV/Excel
        │
        ▼
  FastAPI Backend
        │
        ├── cleaner.py   → strips whitespace, fills nulls, drops dupes,
        │                  parses dates, standardises column names
        │
        ├── insight.py   → tries Ollama LLM → falls back to rule-based:
        │                  correlations, skew, top performers, IQR outliers
        │
        └── viz.py       → auto-generates bar/line/scatter/pie chart data
        │
        ▼
  React Frontend
        │
        ├── Insights tab  → insight cards + anomaly warnings + clean log
        ├── Charts tab    → interactive Recharts visualizations
        ├── Data tab      → cleaned data preview table
        └── Ask tab       → natural language Q&A chat
```

---

## Optional: Ollama (free local LLM)

The app works fully offline with rule-based analysis by default.
To enable smarter LLM-powered answers:

```bash
# Install from https://ollama.com then:
ollama pull llama3.2     # recommended (~2GB)
ollama pull mistral      # alternative
ollama pull phi3         # lightweight
```

The backend auto-detects Ollama at `localhost:11434` — no config changes needed.

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check |
| `POST` | `/api/upload` | Upload file, get preview + column info |
| `POST` | `/api/analyze` | Full analysis — insights, charts, answer |
| `POST` | `/api/download-clean` | Download cleaned CSV |

Interactive docs at **http://localhost:8000/docs**

---

## Roadmap

- [x] CSV / Excel upload
- [x] Auto data cleaning
- [x] Statistical insight engine
- [x] Anomaly detection
- [x] Auto chart generation
- [x] Natural language Q&A
- [x] Ollama LLM integration
- [ ] Predictive modeling (regression, forecasting)
- [ ] Multi-file comparison
- [ ] Chart export as PNG

---

## Author

**Bhavesh Barde**
[GitHub](https://github.com/Bhavesh-Barde)

---

<div align="center">
Built with FastAPI + React · Zero cost · Fully local
</div>
