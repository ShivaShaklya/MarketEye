# MarketEye

MarketEye is an AI-powered market research assistant for validating product ideas. It guides users through idea clarification and constraint collection, then produces a structured customer persona and market overview from the conversation.

## Features
### User-oriented Features
- Interactive product-idea chat in a Flask web interface
- Structured generated Market report including target customer persona, competitor analysis, market gaps analysis and product feasibility analysis

### System Features
- Idea preprocessing and ideation-stage classification
- User confirmation and correction of the extracted idea
- Guided collection of budget, location, segment, usage, distribution, and feature constraints
- Customer persona and market overview generation with Google Gemini
- Persistent local chat sessions and conversation history
- RAG components for Amazon reviews, YouTube reviews, and product specifications

## System Architecture

<img width="2479" height="1559" alt="Report" src="https://github.com/user-attachments/assets/f2de4837-68ea-46b0-bc9d-441a3916ffeb" />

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
## Running the Application
```bash
python app.py
```

Open <http://127.0.0.1:5000> in a browser.

Start by describing a product idea, for example:

> I am building a low-cost smartphone with a 36-hour battery life and solar charging for rural markets.

MarketEye will extract the idea, specifications and requirements, confirm its internal model of the user idea, collect missing constraints, and generate a structured market research report.

## Data and Storage

- Active and completed chats are stored as JSON files in `chats/`.
- RAG indexes are expected under `chroma_db/`.
- Processed Amazon and YouTube reviews are stored under `Review_collection/data/`.
- Product specifications are stored under `Review_collection/data/product_specifications/`.
- RAG reports can be saved by `rag_pipeline.py` in `reports/`.

The chat directory is ignored by Git. This is to ensure no chat data containing user inputs is committed.

## RAG and Data Collection

The collection scripts process product reviews and specifications into structured JSON and vector embeddings:

- Amazon review collection and processing
- YouTube review processing
- Product specification preprocessing
- Embedding generation for ChromaDB
- Retrieval and ranked product analysis

The pipeline retrieves laptop and smartphone products, ranks profiles, and generates analytical JSON reports.
