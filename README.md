# Knowlix AI

**One Platform. Every Document. Infinite Knowledge.**

Knowlix AI is a multimodal document intelligence platform designed to help users upload, process, and understand information from multiple document formats.

The project provides a foundation for document ingestion, validation, metadata management, and multi-format content extraction, with Retrieval-Augmented Generation (RAG) and AI-powered question answering planned for future development.

## Project Status

**Current development:** Backend foundation, document upload, validation, database integration, and document parsing.

### Implemented Features

- Multi-format document upload through FastAPI.
- File type and content validation.
- Maximum upload size of 100 MB.
- UUID-based stored filenames.
- PostgreSQL document metadata management.
- File cleanup when upload or database operations fail.
- Common document parser interface and parser registry.
- Text extraction from supported document formats.
- Legacy Microsoft Office conversion using LibreOffice.
- Automated backend tests.

### Supported Document Formats

| Format | Parser |
|---|---|
| PDF | PyMuPDF |
| DOCX | python-docx |
| DOC | LibreOffice conversion |
| PPTX | python-pptx |
| PPT | LibreOffice conversion |
| XLSX | openpyxl |
| XLS | xlrd |
| TXT | Python |
| MD | Python |
| CSV | Python CSV |
| HTML / HTM | Beautiful Soup |
| JSON | Python JSON |

**Note:** Advanced OCR, image and chart understanding, and preservation of complex document layouts are not yet implemented.

## Technology Stack

### Frontend
- React
- Vite
- JavaScript

### Backend
- Python
- FastAPI
- Pydantic
- SQLAlchemy

### Database
- PostgreSQL
- Psycopg

### Document Processing
- PyMuPDF
- python-docx
- python-pptx
- openpyxl
- xlrd
- Beautiful Soup
- LibreOffice

## Project Architecture

```text
knowlix-ai/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── parsers/
│   │   ├── schemas/
│   │   └── services/
│   │
│   ├── tests/
│   │   └── fixtures/
│   │
│   ├── .env.example
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
│
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

Install the following:

- Python 3.14 or a compatible Python version.
- Node.js and npm.
- PostgreSQL.
- Git.
- LibreOffice (required for legacy DOC and PPT conversion).

### 1. Clone the Repository

```bash
git clone https://github.com/kanchanirajlakshmi/knowlix-ai.git
cd knowlix-ai
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

### 3. Database Configuration

Make sure PostgreSQL is running and create a database and user for the application.

Copy the example environment file:

```bash
cp .env.example .env
```

Update `backend/.env` with your PostgreSQL connection string:

```env
PROJECT_NAME=Knowlix AI
PROJECT_VERSION=1.0.0
API_V1_PREFIX=/api/v1

DATABASE_URL=postgresql+psycopg://YOUR_USER:YOUR_PASSWORD@localhost:5432/knowlix_db

OPENAI_API_KEY=

ENVIRONMENT=development
```

Replace the database credentials with your own values.

**Security:** Never commit `.env` or publish API keys and database passwords.

### 4. Run the Backend

From the `backend` directory:

```bash
python -m uvicorn app.main:app --reload
```

Backend API:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Frontend Setup

Open another terminal and navigate to the project directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

The Vite development server will display the local frontend URL.

### 6. Run Tests

From the `backend` directory, activate the virtual environment and run:

```bash
python -m tests.test_document_validation
python -m tests.test_document_upload
python -m tests.test_upload_failure
python -m tests.test_database
python -m tests.test_document_api
python -m tests.test_parsers
```

Check Python dependencies:

```bash
python -m pip check
```

Check frontend dependencies:

```bash
cd ../frontend
npm install
npm audit
npm run build
```

## Planned Features

The following capabilities are part of the project roadmap and should not be considered implemented yet:

- Background document processing using Celery and Redis.
- OCR for scanned documents.
- Extraction of tables, images, charts, and diagrams.
- Advanced document structure and layout preservation.
- Intelligent document chunking.
- Text embeddings and vector search.
- ChromaDB integration.
- Retrieval-Augmented Generation (RAG).
- OpenAI-powered question answering.
- Context-aware responses with document citations.
- Multimodal document understanding.
- Cloud document storage using AWS S3.

## Development Principles

- Modular and extensible architecture.
- Reusable document parser interfaces.
- Input validation and error handling.
- Secure document storage practices.
- Database transaction management.
- Automated testing.
- Incremental development and verification.

## License

License information will be added when the project license is finalized.

---

**Knowlix AI — One Platform. Every Document. Infinite Knowledge.**
