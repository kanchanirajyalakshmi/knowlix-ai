# Knowlix AI

**One Platform. Every Document. Infinite Knowledge.**

Knowlix AI is a multi-format multimodal document
question-answering assistant.

## Project Overview

The application will allow users to upload documents,
extract their content, and ask questions using AI.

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

### Data and AI
- PostgreSQL
- ChromaDB
- OpenAI API
- Celery
- Redis

### Document Processing
- PyMuPDF
- python-docx
- python-pptx
- openpyxl
- pytesseract
- Pillow

## Supported Document Formats

PDF, DOCX, PPTX, XLSX, TXT, MD, CSV, HTML, JSON,
DOC, PPT, and XLS.

## Development Setup

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python -m uvicorn app.main:app --reload