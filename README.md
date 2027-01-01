# MarketEye

MarketEye is an AI-powered guided ideation and market research assistant. It is aimed at assisting early-stage entrepreneurs and independent inventors in exploring, defining and validating their product ideas rapidly and effectively. 

It guides users through idea clarification, constraint collection, and produces a comprehensive market research report with data-backed in-depth competitor analysis, market gaps, product feasibility analysis and much more.

## Features
### User-oriented Features
- An interactive user and ideation-agent chat interface as a Flask web app.
- A Comprehensive Market Report including target customer personas, competitor analysis, market gaps analysis and product feasibility analysis etc.

### System Features
- Idea preprocessing and ideation-stage classification
- User confirmation and correction of the extracted idea
- Guided collection of budget, location, segment, usage, distribution, and feature constraints
- Customer persona and market overview generation
- Persistent local chat sessions and conversation history
- RAG components for Amazon reviews, YouTube reviews, and product specifications

## System Architecture

<img width="2479" height="1559" alt="Report" src="https://github.com/user-attachments/assets/f2de4837-68ea-46b0-bc9d-441a3916ffeb" />

The architecture separates the conversation and idea-understanding workflow from market research and report generation:

1. **Web UI:** Captures the user's idea and follow-up answers.
2. **Pipeline Controller:** Creates chat sessions, routes conversation state, and saves project data.
3. **Ideation Agent:** Cleans and preprocesses the query, extracts the idea structure, collects constraints, and asks for confirmation or clarification.
4. **Market Research Agent:** Retrieves similar products and analyzes competitor strengths, weaknesses, market gaps, and customer pain points.
5. **Data Layer:** Stores chat data locally and customer reviews and product specifications data in Chroma vector databases.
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
### Running the Application
Start by describing a product idea, for example:

> I am building a low-cost smartphone with a 36-hour battery life and solar charging for rural markets.

MarketEye will extract the idea requirements and specifications, develop and confirm its internal model of the idea, collect missing constraints, and generate a structured market research report.

## RAG and Data Collection

The collection scripts process product reviews and specifications into structured JSON and vector embeddings:

- Amazon review collection and processing
- YouTube review processing
- Product specification preprocessing
- Embedding generation for ChromaDB
- Retrieval and ranked product analysis

The pipeline retrieves laptop and smartphone products, ranks profiles, and generates comprehensive analytical reports.

## Feature-Oriented RAG Vector Store
The RAG pipeline uses a ChromaDB vector store to find product evidence relevant to an idea’s features. It indexes feature-level review summaries separately from product specifications:
| Collection | Indexed content |
| --- | --- |
| `feature_rag_amazon` | Amazon review summaries, one document per product feature |
| `feature_rag_youtube` | YouTube review summaries, one document per product feature |
| `rag_product_specifications` | Product specifications, summarized as product-level documents |

- Review summaries include feature sentiment, mention counts, score, and example evidence; product and category are retained as metadata. Indexing and query embeddings use `intfloat/e5-base-v2` huggingface embeddings model.
- At query time, `rag_pipeline.py` searches each collection for up to 15 category-matched results (falling back to unfiltered search), then groups the evidence by product. It ranks products against requested features, weighting Amazon reviews **0.40**, YouTube reviews **0.35**, and specifications **0.25**. The LLM uses the top results to generate a structured market report.
- Collection scripts in `Review_collection/` prepare the data and embeddings.
