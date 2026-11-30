# Agentic AI Shopping Assistant

Production-style LangChain shopping assistant for the mock e-commerce API.

## Stack

- Python 3.12+
- Groq OpenAI-compatible chat model
- LangChain LCEL, Pydantic output parsers, LangChain tools
- FastAPI
- Streamlit
- LangSmith tracing

## Setup

```powershell
cd d:\ItsMe\FDE_Course\pythonprograms\AgenticAI\ecommerce_langchain
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r Agentapp\requirements.txt

Copy-Item Agentapp\.env.example Agentapp\.env
# Set GROQ_API_KEY in Agentapp\.env

cd ecomm_stub
python utils\data_generator.py
uvicorn app:app --host 127.0.0.1 --port 8001
```

Start the assistant in separate terminals:

```powershell
cd d:\ItsMe\FDE_Course\pythonprograms\AgenticAI\ecommerce_langchain\Agentapp
uvicorn api:app --reload --port 8000
streamlit run streamlit_app.py --server.port 8501
```

Open `http://127.0.0.1:8501`.

The Streamlit page's **Execution console — LLM and tool calls** panel shows each
LLM chain and tool call's input, output, status, duration, and errors. The same
events are written to the FastAPI process log.

## Product screening flow

The workflow uses a deterministic staged plan: search products, fetch pricing
and inventory in parallel, reject out-of-stock or out-of-budget candidates,
then fetch details and reviews in parallel only for candidates that pass.
Only successfully enriched eligible products are sent to recommendation.
Screening decisions and rejection reasons appear in the execution trace.

## CLI

```powershell
cd Agentapp
python main.py
```

## API

```http
POST /recommend
Content-Type: application/json

{"query":"I need a laptop for programming with at least 16GB RAM and good reviews"}
```

## Tests

```powershell
pytest -q
```

## Configuration

The Groq credentials and mock API URL are read from environment variables or `Agentapp/.env`.
Set `LANGCHAIN_TRACING_V2=true` and `LANGCHAIN_API_KEY` to enable LangSmith tracing.
