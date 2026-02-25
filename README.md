# Text-to-SQL

Text-to-SQL is a Streamlit application that converts natural language questions into SQL, executes them on SQLite, and returns concise answers.

## Overview

The project uses:

- `app.py` as the web chat interface (Streamlit)
- `main.py` as the core workflow (classification, SQL generation, execution, retry, formatting)

## Features

- Natural-language to SQL query generation
- Database-question gatekeeping (non-database prompts are politely rejected)
- Safe execution flow with confirmation for destructive SQL commands
- Automatic SQL correction and retry on execution errors (up to 2 retries)
- Clean, user-friendly final response formatting

## Requirements

- Python 3.10 or newer
- `pip`
- API keys for:
  - Groq
  - Hugging Face

## Quick Start

### 1) Install dependencies

```bash
pip install -r requirements.txt
```

### 2) Set environment variables

PowerShell (Windows):

```powershell
$env:groq_key="YOUR_GROQ_API_KEY"
$env:huggingface_api_key="YOUR_HUGGINGFACE_API_KEY"
```

macOS/Linux (bash/zsh):

```bash
export groq_key="YOUR_GROQ_API_KEY"
export huggingface_api_key="YOUR_HUGGINGFACE_API_KEY"
```

### 3) Run the application

```bash
streamlit run app.py
```

Open the local URL shown in your terminal (typically `http://localhost:8501`).

## Database

- Active database URI: `sqlite:///project_test.db`
- Database connection is configured in `main.py`

To initialize or reseed the project database manually, use:

- `project_schema.sql`
- `project_seed.sql`

## Usage

Ask database-related questions in plain English, for example:

- “Show top 5 tenants by total rent paid.”
- “Count active leases per property.”
- “List tenants who have not paid this month.”

If a generated query is potentially destructive (`INSERT`, `UPDATE`, `DELETE`, etc.), the app asks for explicit confirmation before execution.

## Troubleshooting

- If the app fails at startup, confirm dependencies are installed from `requirements.txt`.
- If model calls fail, verify `groq_key` and `huggingface_api_key` are set in your current shell session.
- If SQL execution fails repeatedly, inspect schema/data consistency in `project_test.db`.

