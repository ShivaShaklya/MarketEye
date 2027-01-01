# MarketEye

MarketEye is an AI-powered market research assistant for validating product ideas. It guides users through idea clarification and constraint collection, then produces a structured customer persona and market overview from the conversation.

## Features

- Interactive product-idea chat in a Flask web interface
- Idea preprocessing and ideation-stage classification
- User confirmation and correction of the extracted idea
- Guided collection of budget, location, segment, usage, distribution, and feature constraints
- Customer persona and market overview generation with Google Gemini
- Persistent local chat sessions and conversation history
- RAG components for Amazon reviews, YouTube reviews, and product specifications
- Optional market report generation for competitor analysis and market gaps

## System Architecture

```mermaid
flowchart LR
    User[User] --> UI[Web UI]
    UI -->|User query| Controller[Pipeline Controller]
    Controller -->|Save project| ChatDB[(User Project / Chat Database)]
    ChatDB -->|Retrieve existing project| Controller

    Controller --> Preprocess[Query Preprocessing]
    Preprocess --> Ideation[Ideation Agent]

    subgraph IdeationAgent[Ideation Agent]
        Ideation --> Stage[Ideation Stage Detection]
        Stage --> Understanding[Idea Understanding]
        Understanding -->|Confirm / Edit| Understanding
        Understanding --> Constraint[Constraint Analysis]
        Constraint --> Questions[Idea Analysis and Question Generation]
    end

    Constraint --> Similar[Similar Product Retrieval]
    Constraint --> Overview[Market Overview and<br/>Customer Persona Generation]

    subgraph MarketResearch[Market Research Agent]
        Similar --> Gap[Market Gap and Customer<br/>Pain Point Extraction]
        Similar --> Competitors[Detailed Competitor Analysis]
        Gap --> External[External Agentic Input]
        Competitors --> External
    end

    External --> Report[Report Generation]
    Overview --> Report
    Report --> User

    Collection[Data Collection and Scraping] --> Processing[Data Processing]
    Processing --> Reviews[(Product Reviews Database)]
    Reviews --> Similar
    Reviews --> Overview
```

The architecture separates the conversation and idea-understanding workflow from market research and report generation:

1. **Web UI:** Captures the user's idea and follow-up answers.
2. **Pipeline Controller:** Creates chat sessions, routes conversation state, and saves project data.
3. **Ideation Agent:** Cleans and preprocesses the query, extracts the idea structure, collects constraints, and asks for confirmation or clarification.
4. **Market Research Agent:** Retrieves similar products and analyzes competitor strengths, weaknesses, market gaps, and customer pain points.
5. **Data Layer:** Stores chat JSON locally and review/specification data in Chroma vector databases.
6. **Report Generation:** Combines idea, persona, market overview, and competitor findings into a structured report.

## Technology Stack

- Python
- Flask
- Google Gemini APIs
- LangChain
- ChromaDB
- Hugging Face embeddings (`intfloat/e5-base-v2`)
- spaCy
- NumPy
- HTML, CSS, and JavaScript

## Project Structure

```text
MarketEye/
├── app.py                         # Flask routes and application entry point
├── rag_pipeline.py                # Product retrieval, ranking, and RAG report generation
├── Backend/
│   ├── chat_orchestration.py      # Conversation state and report orchestration
│   ├── chat_store.py              # Local JSON chat persistence
│   ├── constraint_handling.py     # Constraint prompts and clarification rules
│   ├── gemini_client_setup.py     # Gemini API client and JSON response handling
│   ├── query_processing.py        # Query preprocessing and idea analysis
│   └── report.py                  # Customer persona and market overview generation
├── Frontend/
│   ├── templates/index.html       # Web chat interface
│   └── static/                    # CSS and JavaScript
├── Review_collection/
│   ├── data/                      # Collected and processed product data
│   └── *.py                       # Scraping, preprocessing, and embedding scripts
├── Rag_validation/                # RAG evaluation and visualization scripts
└── requirements.txt
```

## Prerequisites

- Python 3.10 or newer
- A Google Gemini API key
- Optional: approximately 1-2 GB of free disk space for Python packages and embedding models

## Installation

```bash
git clone <repository-url>
cd MarketEye

python -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

On Windows PowerShell, activate the virtual environment with:

```powershell
.venv\Scripts\Activate.ps1
```

## Configuration

Create a `.env` file in the project root:

```env
API-KEY=your_google_gemini_api_key
```

The application reads this value in `Backend/gemini_client_setup.py` and `rag_pipeline.py`.

## Running the Application

```bash
python app.py
```

Open <http://127.0.0.1:5000> in a browser.

Start by describing a product idea, for example:

> I am building a low-cost smartphone with a 36-hour battery life and solar charging for rural markets.

MarketEye will extract the idea, ask for confirmation, collect missing constraints, and generate a market persona and overview.

## API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/` | Serves the web chat interface |
| `POST` | `/api/chat/start` | Starts a chat with an initial product idea |
| `POST` | `/api/chat/message` | Sends a follow-up message in an active chat |
| `POST` | `/api/chat/reset` | Resets the client-facing chat state |

Example start request:

```bash
curl -X POST http://127.0.0.1:5000/api/chat/start \
  -H "Content-Type: application/json" \
  -d '{"message":"A low-cost rugged smartphone with solar charging for rural markets"}'
```

## Data and Storage

- Active and completed chats are stored as JSON files in `chats/`.
- RAG indexes are expected under `chroma_db/`.
- Processed Amazon and YouTube reviews are stored under `Review_collection/data/`.
- Product specifications are stored under `Review_collection/data/product_specifications/`.
- RAG reports can be saved by `rag_pipeline.py` in `reports/`.

The chat directory is ignored by Git. Do not commit API keys or chat data containing user inputs.

## RAG and Data Collection

The collection scripts process product reviews and specifications into structured JSON and vector embeddings:

- Amazon review collection and processing
- YouTube review processing
- Product specification preprocessing
- Embedding generation for ChromaDB
- Retrieval and ranked product analysis

Before running the RAG pipeline, verify that the Chroma collections and the local chat JSON used by `rag_pipeline.py` exist. The pipeline retrieves laptop and smartphone products, ranks profiles, and uses Gemini to generate an analytical JSON report.

## Development Notes

- Flask debug mode is enabled when `app.py` is run directly.
- Chat state is maintained locally rather than in an external database.
- The root RAG module contains a top-level driver and is currently intended for script execution.
- The main web flow currently generates customer persona and market overview sections through `Backend/report.py`.
