# Drug Interaction Safety Checker (药物相互作用智能检查器)

A RAG-based AI agent system for checking drug interactions and providing medication safety advice.

## Features

- 🔍 **Hybrid Search**: Combines dense and sparse vector retrieval for accurate information retrieval
- 🤖 **AI Agent**: Multi-stage reasoning with planning, execution, and reflection
- 🌐 **Web Search Integration**: Supplements local knowledge with real-time web information
- 💊 **Drug Database**: Local pharmaceutical documentation database
- 🚀 **FastAPI Backend**: RESTful API with streaming support
- ⚛️ **React Frontend**: Modern, responsive user interface

## Architecture

```
┌─────────────────┐
│  React Frontend │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  FastAPI Server │
└────────┬────────┘
         │
    ┌────┴─────┬──────────┬───────────┐
    ▼          ▼          ▼           ▼
┌────────┐ ┌────────┐ ┌────────┐ ┌──────────┐
│ Agent  │ │Milvus  │ │OpenAI  │ │Web Search│
│ System │ │Database│ │  API   │ │  (Serper)│
└────────┘ └────────┘ └────────┘ └──────────┘
```

## Installation

### Prerequisites

- Python 3.8+
- Node.js 14+
- Milvus 2.3+ (vector database)

### Backend Setup

1. Clone the repository:
```bash
git clone <your-repo-url>
cd Agent
```

2. Install Python dependencies:
```bash
pip install -r requirement.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your API keys
```

4. Start Milvus database (using Docker):
```bash
docker run -d --name milvus -p 19530:19530 milvusdb/milvus:latest
```

5. Configure the system:
```bash
cp config.example.yaml config.yaml
# Edit config.yaml as needed
```

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

## Usage

### Starting the Backend

```bash
python api_server.py
```

The API server will start on `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

### Starting the Frontend

```bash
cd frontend
npm start
```

The frontend will start on `http://localhost:3000`

## API Endpoints

- `GET /health` - Health check
- `POST /api/query` - Query drug interactions (regular response)
- `POST /api/query_stream` - Query drug interactions (streaming response)
- `POST /api/upload` - Upload documents to knowledge base
- `GET /api/examples` - Get example queries
- `GET /api/config` - Get system configuration

## Configuration

Edit `config.yaml` to customize:

- OpenAI API settings (models, temperature)
- Milvus connection details
- Agent behavior (reflection, debug mode)
- Business settings (product name, disclaimers)

## Project Structure

```
Agent/
├── agent/              # AI agent logic (planning, execution, reflection)
├── answer/             # Answer formatting and generation
├── api_server.py       # FastAPI application
├── chunking/           # Text chunking utilities
├── config.yaml         # Main configuration file
├── data/               # Local knowledge base documents
├── database/           # Database setup and ingestion
├── frontend/           # React frontend application
├── hybridsearch/       # Hybrid vector search
├── parsing/            # Document parsing (PDF, DOCX)
├── retrieval/          # RAG pipeline
├── websearch/          # Web search integration
└── websearchflow/      # Web search workflow
```

## Environment Variables

Create a `.env` file with the following variables:

```env
OPENAI_API_KEY=your_openai_api_key
LLAMAPARSE_API_KEY=your_llamaparse_api_key  # Optional, for PDF parsing
SERPER_API_KEY=your_serper_api_key          # Optional, for web search
```

**⚠️ IMPORTANT**: Never commit `.env` file to version control!

## Adding Documents to Knowledge Base

### Via API

```bash
curl -X POST "http://localhost:8000/api/upload" \
  -F "files=@document.pdf" \
  -F "reset=false"
```

### Programmatically

```python
from database.ingest import ingest_documents

documents = [("filename.txt", "content here")]
ingest_documents(
    documents,
    collection_name="medicine_docs",
    chunk_size=300
)
```

## Technologies Used

- **Backend**: FastAPI, Python 3.8+
- **AI/ML**: OpenAI GPT-4, LangChain, LlamaIndex
- **Vector DB**: Milvus
- **Embedding**: BGE-M3 (multilingual)
- **Frontend**: React, Ant Design
- **Web Search**: Serper API, BeautifulSoup

## License

[Add your license here]

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Disclaimer

This system is for medical professionals' reference only. Always consult with qualified healthcare providers for medication decisions.

## Contact

[Add your contact information or GitHub profile]
