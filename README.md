# 🌱 HMPI AI Analysis Platform

![Status](https://img.shields.io/badge/Status-Active_Development-brightgreen)
![Python](https://img.shields.io/badge/Python-3.8+-blue)
![AI](https://img.shields.io/badge/AI-Gemini%20Pro-orange)
![Database](https://img.shields.io/badge/Database-MongoDB%20%7C%20ChromaDB%20%7C%20Pinecone-blue)

An advanced, intelligent platform for Heavy Metal Pollution Index (HMPI) analysis in groundwater. This system combines traditional environmental science calculations with modern Generative AI (Google Gemini) and RAG (Retrieval-Augmented Generation) to assess water quality, predict hazards, and provide actionable insights.

---

## 🌟 Key Features

1. **🤖 AI-Powered Chatbot**: Interactive RAG-based assistant utilizing Gemini Pro and ChromaDB to answer complex queries about heavy metal pollution, standards, and health effects.
2. **🧮 HMPI Calculator**: Automated calculation of the Heavy Metal Pollution Index (HMPI), Heavy Metal Evaluation Index (HEI), and Contamination Degree (CD) based on WHO/BIS standards.
3. **📊 Data Analytics & Reporting**: Generate comprehensive, AI-driven reports for specific cities/regions summarizing pollution levels and health implications.
4. **🔄 Automated Data Pipeline**: A robust pipeline architecture to seamlessly ingest, validate, process, and vectorize research papers, API data, and raw datasets.
5. **🗄️ Multi-Database Architecture**:
   * **MongoDB**: Structured storage for regional data and generated reports.
   * **ChromaDB / Pinecone**: Vector databases for semantic search and RAG context.

---

## 🏗️ System Architecture

The project is structured with a modern tech stack encompassing web routing, AI integration, and robust data management.

### Technology Stack
* **Backend Framework**: Flask / FastAPI
* **LLM Engine**: Google Gemini Pro (`google-generativeai`)
* **Vector Stores**: ChromaDB, Pinecone
* **Document Database**: MongoDB
* **Data Processing**: Pandas, NumPy, PyPDF2
* **Frontend**: HTML, vanilla CSS (`style.css`), JavaScript

*See [`PROJECT_ARCHITECTURE.md`](PROJECT_ARCHITECTURE.md) and [`DATA_PIPELINE_ARCHITECTURE.md`](DATA_PIPELINE_ARCHITECTURE.md) for detailed structural diagrams.*

---

## 🚀 Quick Start Guide

### Prerequisites
* Python 3.8+
* MongoDB server running locally (`mongodb://localhost:27017/`)
* Gemini API Key

### Installation

**1. Clone the repository**
*(If using Git)*
```bash
git clone <repository-url>
cd hmpibot
```

**2. Create and activate a Virtual Environment**
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

**3. Install Dependencies**
```bash
pip install -r requirements.txt
```

**4. Set up Environment Variables**
Copy the example environment file and fill in your keys:
```bash
cp .env.example .env
```
Ensure you set your `GEMINI_API_KEY` and database URIs in the `.env` file.

### Running the Application

To start the main Flask application:
```bash
python app.py
```
The application will be accessible at `http://localhost:5000/`.

---

## 📂 Project Structure

```text
hmpibot/
├── app.py                      # Main Flask application entry point
├── app_enhanced.py             # Enhanced app version (if applicable)
├── data_pipeline.py            # Data pipeline orchestrator for ingestion
├── requirements.txt            # Python dependencies
├── backend/                    # Modularized backend architecture
│   ├── api/                    # API routes and endpoints
│   ├── core/                   # Core business logic / HMPI calculators
│   ├── database/               # MongoDB, Pinecone, and ChromaDB integrations
│   └── ai/                     # Langchain/Gemini agent tools
├── data/                       # Raw and structured data (PDFs, CSVs)
├── templates/                  # Frontend HTML views
├── static/                     # Static assets (CSS, JS)
└── docs/                       # (Various markdown files)
    ├── SETUP_GUIDE.md
    ├── DATASET_REQUIREMENTS.md
    ├── DATA_PIPELINE_ARCHITECTURE.md
    └── IMPLEMENTATION_SUMMARY.md
```

---

## 📊 API Reference

The application exposes several core endpoints for interaction:

* `GET /api/cities`: Retrieve a list of available cities with data.
* `GET /api/city-data/<city>`: Get historical heavy metal data for a specific area.
* `POST /api/chat`: Send a query to the Gemini RAG chatbot.
* `POST /api/calculate-hmpi`: Submit heavy metal concentrations to calculate the HMPI score.
* `POST /api/generate-report`: Generate an AI-formulated summary report for a specific city.
* `POST /api/add-knowledge`: Append new documents manually to the ChromaDB vector store.

---

## 🧪 Data Pipeline & Knowledge Base

This project features a scalable Data Pipeline designed to constantly ingest new literature on water quality. To understand how to format data, process PDFs, and fine-tune models, refer to:
* [`DATASET_REQUIREMENTS.md`](DATASET_REQUIREMENTS.md)
* [`DATA_PIPELINE_ARCHITECTURE.md`](DATA_PIPELINE_ARCHITECTURE.md)

To run the automated data ingestion pipeline:
```bash
python data_pipeline.py --source all --mode full
```

---

## 📜 License

This project is licensed under the [MIT License](LICENSE).
