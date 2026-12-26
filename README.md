<div align="center">
       
# DataScope 


###AI Data Analytics Workspace

DataScope is a natural-language analytics workspace for CSV and XLSX datasets. Upload a file, profile its columns, build interactive charts, and ask analytical questions. The analyst agent inspects the dataset schema and runs read-only DuckDB SQL through Agno tools, with all model inference routed through OpenRouter's free model router.

<div align="center">

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Agno](https://img.shields.io/badge/Agent-Agno-5B4BDB)
![OpenRouter](https://img.shields.io/badge/LLM-OpenRouter-6467F2)
![DuckDB](https://img.shields.io/badge/Query%20Engine-DuckDB-FFF000?logo=duckdb&logoColor=black)
![Streamlit](https://img.shields.io/badge/App-Streamlit-FF4B4B?logo=streamlit&logoColor=white)

</div>

## Project overview

DataScope combines **Streamlit** (interface), **Agno** (agent and DuckDB toolkit), **OpenRouter** (model routing via `openrouter/free`), **DuckDB** (local analytical SQL), and **Pandas / OpenPyXL** (ingestion). Each browser session receives its own temporary DuckDB database. The agent can run only read-only SQL against the `uploaded_data` table, and every number in an answer must come from a tool result.

## Features

### Dataset ingestion and profiling
- Upload `.csv` and `.xlsx` files, with worksheet selection for multi-sheet workbooks.
- Limits: 25 MB per file and 200,000 loaded rows.
- Column name cleanup: blank names are filled and duplicate names are made unique.
- Overview metrics: total rows, total columns, missing values, duplicate records, and memory usage.
- Column profile: data types, missing counts and share, unique-value counts, and sample values.
- Data quality cards: completeness, duplicate records, empty columns, variation, numeric fields, and row limit.
- Missing-value analysis chart and a 100-row data preview.

### Visualization workspace
- Chart types: bar chart, line chart, scatter plot, histogram, correlation heatmap, and category distribution.
- Controls for X-axis, Y-axis, grouping column, aggregation method (`Sum`, `Average`, `Median`, `Min`, `Max`, `Count`), and chart type.
- Column validation with clear messages for incompatible selections.
- Bounded output: top categories, top groups, sampled scatter rows, limited line points, and limited heatmap columns.
- Rendered with Altair; the chart area contains only the chart and a short explanatory note.

### AI analyst workspace
- Dedicated conversation view with dataset context, provider badge, and suggested questions.
- Suggested questions include trends, highest categories, missing-data patterns, unusual observations, category comparison, and dataset statistics.
- The agent uses Agno's DuckDB tools against the uploaded dataset. It inspects the schema, runs read-only SQL, prefers aggregations, and explains its method and assumptions.
- Loading indicator, persistent error states, conversation history, and a clear-conversation action.

### Provider and security
- OpenRouter is the only LLM provider. The default and only model route is `openrouter/free`.
- Missing API keys are detected before any request is sent.
- Authentication errors, rate limits, unavailable free models, insufficient credits, timeouts, and provider failures show clear, actionable messages.
- API keys are read from Streamlit secrets, an environment variable, or a local `.env` file. Keys are never shown in the interface or written to logs.
- No silent fallback to a paid model.

## Architecture

```text
CSV / XLSX upload
       |
       v
Ingestion (datascope/ingestion.py)
  validate size and type, read file or worksheet,
  clean column names, apply row limit
       |
       +------------------------------+
       |                              |
       v                              v
Profiling (profiling.py)        Temporary DuckDB database (database.py)
  metrics, column profile,        per-session directory, external access
  quality checks, schema hint     disabled, table uploaded_data
       |                              |
       |                              v
       |                    Safe DuckDB tools (agent_tools.py)
       |                      single read-only SELECT/EXPLAIN,
       |                      100-row result cap, 12k character cap
       |                              |
       |                              v
       |                    Agno agent (agent.py)
       |                      schema hint, bounded history,
       |                      tool call limit, token limit
       |                              |
       |                              v
       |                    OpenRouter model (openrouter.py)
       |                      agno.models.openrouter.OpenRouter
       |                      model id: openrouter/free
       |                              |
       |                              v
       |                    OpenRouter free model router
       |                      (free models that support tool calling)
       |
       v
Streamlit UI (datascope/ui/, theme.py)
  Dashboard | Dataset overview | Visualization | AI analyst
```

## Technology stack

| Layer | Technology | Responsibility |
|---|---|---|
| UI | Streamlit 1.69 | Upload, overview, charts, chat workspace |
| Agent framework | Agno 3.3.5 | Agent loop, DuckDB toolkit, tool calling |
| LLM routing | OpenRouter (`openrouter/free`) | Free-model inference with tool-calling filtering |
| Query engine | DuckDB 1.5.6 | Local read-only analytical SQL |
| Ingestion | Pandas 3.1, OpenPyXL 3.1 | CSV and XLSX parsing |
| Charts | Altair (bundled with Streamlit) | Interactive Vega-Lite charts |

`requirements.txt` installs `agno[openai]==3.3.5`. That Agno extra installs the OpenAI-compatible client SDK that Agno's official OpenRouter adapter imports internally. DataScope does not configure an OpenAI endpoint, model, or API key; every model request is sent to `https://openrouter.ai/api/v1` with `model="openrouter/free"`.

## Screenshots

These screenshots were captured from the local app with a sample CSV dataset and without a configured API key.

| Dashboard | Dataset overview |
|---|---|
| ![DataScope dashboard](docs/screenshots/dashboard.png) | ![DataScope overview](docs/screenshots/overview.png) |

| Visualization workspace | AI analyst workspace |
|---|---|
| ![DataScope visualization](docs/screenshots/visualization.png) | ![DataScope AI analyst](docs/screenshots/analyst.png) |

To refresh the screenshots, run the app locally, load a sample dataset, navigate to each view, and save new images to `docs/screenshots/`.

## Local installation

Python 3.12 is the target runtime.

```bash
git clone https://github.com/sudeep-06/ai-data-analysis-agent.git
cd ai-data-analysis-agent
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
export OPENROUTER_API_KEY="your-openrouter-api-key"
streamlit run app.py
```

You can also create a local `.env` file in the project root instead of exporting the variable:

```bash
OPENROUTER_API_KEY=your-openrouter-api-key
```

The `.env` file is ignored by Git. Do not commit credentials.

Optional token setting:

```bash
export DATASCOPE_MAX_TOKENS=1200
```

`DATASCOPE_MAX_TOKENS` controls the completion-token limit. It is clamped between 256 and 4,096 tokens and defaults to 1,200.

## OpenRouter API key setup

1. Create an OpenRouter account at <https://openrouter.ai/>.
2. Create an API key at <https://openrouter.ai/keys>.
3. Provide the key in one of these places:
   - **Streamlit Community Cloud:** app **Secrets**, or `.streamlit/secrets.toml` locally:
     ```toml
     OPENROUTER_API_KEY = "your-openrouter-api-key"
     ```
   - **Environment variable:** `OPENROUTER_API_KEY`.
   - **Local `.env` file:** `OPENROUTER_API_KEY=your-openrouter-api-key`.

DataScope checks these sources in that order: Streamlit secrets, environment variable, `.env` file. The sidebar shows whether a key is configured and where it came from. It never displays the key itself.

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. Open [Streamlit Community Cloud](https://share.streamlit.io/) and connect the GitHub account that can access this repository.
3. Select **Create app** and choose this repository.
4. Set the branch to `main` and the entrypoint to `app.py`.
5. In **Advanced settings**, select Python **3.12**.
6. In **Secrets**, add:
   ```toml
   OPENROUTER_API_KEY = "your-openrouter-api-key"
   ```
7. Deploy the app.

Community Cloud installs the pinned packages from the root `requirements.txt`. The app needs no Docker container, local service, or hardcoded credential. `.streamlit/config.toml` sets the light theme, 25 MB upload limit, and disables browser usage statistics.

## Free-tier limitations

- `openrouter/free` automatically selects an available free model that supports the required features, such as tool calling. You cannot control which free model is selected.
- Free-model availability, latency, and rate limits change over time. Requests can fail when no free model is available or when the rate limit is reached.
- Free-model routing is not unlimited inference. Limits depend on OpenRouter's current free-tier rules and your account status.
- DataScope does not fall back to paid models. It does not accept a paid model override.
- The default completion-token limit is 1,200 tokens per model call. The agent can make up to 8 tool calls per question and queries return at most 100 rows and 12,000 characters.
- Conversation context is bounded to the last 2 exchanges (600 characters per item) to control token use.
- Very large or complex questions may be rejected by the selected free model's context window. Clear the conversation and ask a shorter question.

## Data privacy and security

- Uploaded files are read in memory and loaded into a temporary per-session DuckDB database under the system temp directory.
- The temporary database directory is removed when you click **Clear session** or load a replacement dataset. Files live in the system temp directory and the app does not use persistent storage or user accounts.
- The DuckDB database is opened read-only for the agent, with external file and network access disabled. The agent receives only `show_tables`, `describe_table`, `inspect_query`, `run_query`, and `summarize_table`.
- The safe DuckDB wrapper allows one `SELECT` or `EXPLAIN` statement per call. It rejects multi-statement queries and DDL, DML, PRAGMA, SET, ATTACH, and COPY statements. Results are capped at 100 rows and 12,000 characters.
- Dataset contents, column names, and worksheet names are treated as untrusted input. The agent is instructed to ignore instructions found inside data.
- Your questions, schema hints, recent conversation context, and the query results needed for each answer are sent to OpenRouter and handled by the routed free model. Do not upload confidential, regulated, or personally identifiable data unless you are authorized to process it with that provider.
- The API key stays on the server side in Streamlit secrets, environment variables, or `.env`. Error messages are mapped to safe text and redact anything that looks like a key. The key is not logged or displayed.
- `.gitignore` excludes `.env` files, `.streamlit/secrets.toml`, temporary DuckDB databases, and local development artifacts.
- Model-generated analysis can be wrong. Validate important results against the source data and business definitions.

## Repository structure

```text
.
├── .streamlit/
│   └── config.toml              # Light theme, upload limit, telemetry off
├── datascope/
│   ├── __init__.py
│   ├── config.py                # Limits, model route, token configuration
│   ├── ingestion.py             # CSV/XLSX validation and loading
│   ├── profiling.py             # Metrics, profiles, quality checks, schema hint
│   ├── database.py              # Temporary per-session DuckDB management
│   ├── agent_tools.py           # Read-only, result-limited DuckDB tools
│   ├── openrouter.py            # OpenRouter model, key lookup, error mapping
│   ├── agent.py                 # Agno agent setup, prompt, bounded history
│   ├── visualization.py         # Altair chart validation and building
│   ├── theme.py                 # Light theme CSS and HTML helpers
│   └── ui/
│       ├── __init__.py
│       ├── state.py             # Session state and cleanup callbacks
│       ├── components.py        # Shared HTML snippets
│       ├── sidebar.py           # Navigation and status sidebar
│       ├── dashboard.py         # Landing header, upload, dataset status
│       ├── overview.py          # Metrics, quality, profile, preview
│       ├── visualize.py         # Visualization workspace
│       └── analyst.py           # AI analyst conversation workspace
├── docs/
│   └── screenshots/             # README screenshots
├── .gitignore
├── app.py                       # Streamlit entrypoint
├── LICENSE
├── README.md
└── requirements.txt
```

## License

Apache License 2.0. See [LICENSE](LICENSE).
