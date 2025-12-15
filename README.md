# 🔬 HMPI Analysis Platform - SIH 2024 Solution

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green.svg)](https://fastapi.tiangolo.com/)
[![LangChain](https://img.shields.io/badge/LangChain-0.1-orange.svg)](https://langchain.com/)
[![MongoDB](https://img.shields.io/badge/MongoDB-Latest-green.svg)](https://www.mongodb.com/)
[![Pinecone](https://img.shields.io/badge/Pinecone-Vector_DB-purple.svg)](https://www.pinecone.io/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Smart India Hackathon 2024** - Automated Heavy Metal Pollution Index (HMPI) Analysis Platform with AI-Powered Chatbot

An advanced, production-ready platform for automated HMPI calculation, groundwater quality assessment, and AI-powered decision support. Features LangChain-based chatbot with RAG, real-time data processing, interactive maps, and comprehensive analytics.

---

## 🎯 SIH Problem Statement Solution

**Problem**: Develop an automated, user-friendly application that can compute Heavy Metal Pollution Indices (HMPI) in groundwater using standard formulas with minimal manual intervention.

**Our Solution**: 
- ✅ **Fully Automated** HMPI calculation from uploaded datasets
- ✅ **AI-Powered Chatbot** using LangChain + Pinecone for intelligent Q&A
- ✅ **Location-Based Analysis** with geo-coordinates and map visualization
- ✅ **Real-Time Processing** with instant categorization (Safe/Moderate/Unsafe/Critical)
- ✅ **Researcher Platform** for data upload, analysis, and reporting
- ✅ **Policy Tracker Dashboard** with interactive visualizations

---

## 📋 Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Installation & Setup](#installation--setup)
- [Usage](#usage)
- [Workflow](#workflow)
- [API Endpoints](#api-endpoints)
- [Calculation Methods](#calculation-methods)
- [Work Completed](#work-completed)
- [Future Enhancements](#future-enhancements)
- [Contributing](#contributing)
- [License](#license)

---

## 🎯 Overview

The **HMPI Bot** is a comprehensive web-based application designed to assist researchers, environmental scientists, and public health officials in analyzing heavy metal contamination in groundwater. The system provides:

- **AI-Powered Chatbot**: Intelligent assistant using RAG (Retrieval-Augmented Generation) with ChromaDB and Google Gemini
- **HMPI Calculator**: Automated calculation of Heavy Metal Pollution Index, HEI, and CD
- **Data Management**: MongoDB-based storage for heavy metal concentration data
- **Decision Support**: AI-generated analytical reports for pollution assessment
- **Interactive Interface**: User-friendly web interface for data visualization and analysis

---

## 🎯 Project Objectives

### Primary Goals

1. **Automated HMPI Calculation**: Provide accurate and standardized calculation of Heavy Metal Pollution Index based on WHO and BIS standards
2. **Knowledge Accessibility**: Make expert knowledge on heavy metal contamination accessible through an AI chatbot
3. **Data-Driven Insights**: Enable data-driven decision-making for water quality management
4. **Risk Assessment**: Facilitate health risk assessment and pollution level classification
5. **Research Support**: Assist researchers with comprehensive information on heavy metal analysis

### Target Users

- Environmental Scientists and Researchers
- Public Health Officials
- Water Quality Monitoring Agencies
- Government Pollution Control Boards
- Academic Institutions
- NGOs working on water quality

---

## ✨ Features

### 🤖 AI Research Assistant
- **RAG-based Chatbot**: Retrieval-Augmented Generation using ChromaDB vector database
- **Expert Knowledge Base**: Pre-loaded with comprehensive information on:
  - HMPI calculation methods and standards
  - Heavy metal health effects (Arsenic, Cadmium, Lead, Chromium, Mercury, etc.)
  - WHO and BIS water quality guidelines
  - Treatment and remediation methods
  - Indian groundwater contamination context
  - Risk assessment methodologies
- **Context-Aware Responses**: Provides accurate, citation-backed answers
- **Natural Language Processing**: Understands complex queries about heavy metal pollution

### 📊 HMPI Calculator
- **Multiple Indices Calculation**:
  - Heavy Metal Pollution Index (HMPI)
  - Heavy Metal Evaluation Index (HEI)
  - Contamination Degree (CD)
- **Customizable Weights**: Support for weighted HMPI calculations
- **Real-time Results**: Instant calculation with classification
- **Standards Compliance**: Based on WHO and BIS standards

### 🗄️ Data Management
- **MongoDB Integration**: Efficient storage and retrieval of heavy metal data
- **Multi-City Support**: Manage data for multiple cities and locations
- **Sample Tracking**: Track sampling dates, locations, depths, and sources
- **Historical Data**: Maintain time-series data for trend analysis

### 📈 AI-Generated Reports
- **Statistical Analysis**: Automated calculation of mean, max, min, and standard deviation
- **Pollution Assessment**: AI-generated comprehensive pollution reports
- **Risk Identification**: Identify metals of concern and high-risk areas
- **Actionable Recommendations**: Evidence-based intervention strategies

### 🌐 Web Interface
- **Responsive Design**: Works on desktop, tablet, and mobile devices
- **Interactive Tabs**: Separate sections for chat, calculator, and reports
- **Real-time Updates**: Dynamic content loading without page refresh
- **Accessibility**: ARIA labels and semantic HTML for screen readers

---

## 🛠️ Technology Stack

### Backend
- **Python 3.8+**: Core programming language
- **Flask 3.0.0**: Web framework for API and routing
- **Flask-CORS**: Cross-Origin Resource Sharing support
- **PyMongo 4.6.1**: MongoDB driver for Python

### AI & Machine Learning
- **Google Generative AI (Gemini Pro)**: Large Language Model for chat responses
- **ChromaDB 0.4.22**: Vector database for RAG implementation
- **Google Generative AI Embeddings**: Semantic search capabilities

### Database
- **MongoDB**: NoSQL database for heavy metal data storage
- **ChromaDB**: Vector database for knowledge base

### Data Processing
- **NumPy 1.26.3**: Numerical computations
- **Pandas 2.1.4**: Data manipulation and analysis
- **PyPDF2 3.0.1**: PDF document processing

### Frontend
- **HTML5**: Semantic markup
- **CSS3**: Styling and responsive design
- **JavaScript (Vanilla)**: Client-side interactivity

### Environment & Configuration
- **python-dotenv 1.0.0**: Environment variable management

---

## 📁 Project Structure

```
hmpibot/
│
├── app.py                          # Main Flask application
├── app_enhanced.py                 # Enhanced version with additional features
├── setup_knowledge.py              # ChromaDB knowledge base setup
├── populate_data.py                # MongoDB data population script
├── pdf_knowledge.py                # PDF processing for knowledge extraction
├── diagnose.py                     # System diagnostics and testing
├── requirements.txt                # Python dependencies
├── .env                            # Environment variables (not in repo)
├── .gitignore                      # Git ignore rules
├── README.md                       # This file
│
├── data/                           # Data directory
│   ├── Heavy Metal Pollution Index.pdf
│   ├── ground water.pdf
│   ├── Indian_water_data.csv
│   └── labeled_water_potability.csv
│
├── templates/                      # HTML templates
│   └── index.html                  # Main web interface
│
├── static/                         # Static files
│   └── style.css                   # CSS styling
│
├── chroma_db/                      # ChromaDB vector database
│   └── chroma.sqlite3              # Vector embeddings storage
│
├── logs/                           # Application logs
│   └── app.log                     # Runtime logs
│
└── venv/                           # Virtual environment (not in repo)
```

---

## 🚀 Installation & Setup

### Prerequisites

- **Python 3.8 or higher**
- **MongoDB** (local or cloud instance)
- **Google Gemini API Key** ([Get it here](https://makersuite.google.com/app/apikey))
- **Git** (for cloning the repository)

### Step 1: Clone the Repository

```bash
git clone https://github.com/bhawsarathrva/Heavy-Metal-pollution-index.git
cd hmpibot
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Set Up Environment Variables

Create a `.env` file in the root directory:

```env
# Google Gemini API Configuration
GEMINI_API_KEY=your_gemini_api_key_here

# MongoDB Configuration
MONGODB_URI=mongodb://localhost:27017/

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
```

### Step 5: Start MongoDB

```bash
# Windows (if MongoDB is installed as service)
net start MongoDB

# Linux/Mac
sudo systemctl start mongod
```

### Step 6: Initialize Knowledge Base

```bash
python setup_knowledge.py
```

This will:
- Create ChromaDB vector database
- Load expert knowledge on HMPI
- Create embeddings for semantic search

### Step 7: Populate Sample Data (Optional)

```bash
python populate_data.py
```

This will:
- Generate 50 sample heavy metal records
- Populate MongoDB with data for 10 Indian cities
- Create database indexes for optimization

### Step 8: Run the Application

```bash
python app.py
```

The application will be available at: **http://localhost:5000**

---

## 💡 Usage

### 1. AI Research Assistant

**Ask questions about heavy metal pollution:**
- "What is HMPI and how is it calculated?"
- "What are the health effects of arsenic in drinking water?"
- "What is the WHO standard for lead in water?"
- "How to treat chromium contaminated water?"
- "What are the symptoms of cadmium poisoning?"

### 2. HMPI Calculator

**Calculate pollution indices:**
1. Navigate to the **HMPI Calculator** tab
2. Enter metal concentrations in µg/L:
   - Arsenic, Cadmium, Chromium, Copper
   - Lead, Mercury, Nickel, Zinc
   - Iron, Manganese
3. Click **Calculate Indices**
4. View results:
   - HMPI value and classification
   - HEI (Heavy Metal Evaluation Index)
   - CD (Contamination Degree)
   - Individual metal indices

### 3. City Data Analysis

**Analyze city-specific data:**
1. Select a city from the dropdown
2. View all sampling locations and concentrations
3. See pollution levels and classifications
4. Export data for further analysis

### 4. AI-Generated Reports

**Generate comprehensive reports:**
1. Navigate to the **AI Report** tab
2. Select a city
3. Click **Generate Report**
4. Receive:
   - Statistical summary (mean, max, min, std)
   - Average HMPI for the city
   - Key metals of concern
   - Health risk implications
   - Recommended interventions

---

## 🔄 Workflow

### System Architecture

```
┌─────────────────┐
│   User Input    │
│  (Web Browser)  │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────┐
│         Flask Application           │
│  ┌──────────────────────────────┐  │
│  │  Route Handlers              │  │
│  │  - /api/chat                 │  │
│  │  - /api/calculate-hmpi       │  │
│  │  - /api/generate-report      │  │
│  │  - /api/city-data/<city>     │  │
│  └──────────────────────────────┘  │
└─────────┬───────────────────┬───────┘
          │                   │
          ▼                   ▼
┌──────────────────┐   ┌──────────────────┐
│    ChromaDB      │   │     MongoDB      │
│  Vector Database │   │  Heavy Metal DB  │
│                  │   │                  │
│  - Embeddings    │   │  - Sample Data   │
│  - Knowledge     │   │  - Reports       │
│  - RAG Context   │   │  - Statistics    │
└──────────────────┘   └──────────────────┘
          │
          ▼
┌──────────────────────────────────────┐
│      Google Gemini AI (Gemini Pro)   │
│  - Natural Language Understanding    │
│  - Response Generation               │
│  - Report Synthesis                  │
└──────────────────────────────────────┘
          │
          ▼
┌─────────────────┐
│   AI Response   │
│  (JSON/HTML)    │
└─────────────────┘
```

### Data Flow

1. **User Query** → Web Interface
2. **Query Processing** → Flask Backend
3. **Vector Search** → ChromaDB retrieves relevant context
4. **AI Generation** → Gemini Pro generates response with context
5. **Response Delivery** → JSON sent to frontend
6. **Display** → User sees formatted response

### HMPI Calculation Flow

1. **Input**: Metal concentrations (µg/L)
2. **Validation**: Check against WHO/BIS standards
3. **Calculation**:
   - Qi = (Ci / Si) × 100 (Sub-index)
   - Hi = Wi × Qi (Weighted index)
   - HMPI = Σ(Hi) / ΣWi (Final index)
4. **Classification**:
   - < 100: Low pollution
   - 100-200: Medium pollution
   - 200-300: High pollution
   - > 300: Very high pollution
5. **Output**: HMPI, HEI, CD values with recommendations

---

## 🔌 API Endpoints

### 1. Chat Endpoint
```http
POST /api/chat
Content-Type: application/json

{
  "message": "What is HMPI?"
}
```

**Response:**
```json
{
  "success": true,
  "response": "Heavy Metal Pollution Index (HMPI) is...",
  "has_context": true
}
```

### 2. Calculate HMPI
```http
POST /api/calculate-hmpi
Content-Type: application/json

{
  "concentrations": {
    "arsenic": 15.5,
    "cadmium": 2.3,
    "lead": 12.0,
    "chromium": 45.0
  },
  "weights": {
    "arsenic": 1,
    "cadmium": 1,
    "lead": 1,
    "chromium": 1
  }
}
```

**Response:**
```json
{
  "success": true,
  "hmpi": {
    "hmpi_value": 125.67,
    "classification": "Medium pollution",
    "individual_indices": {
      "arsenic": 155.0,
      "cadmium": 76.67,
      "lead": 120.0,
      "chromium": 90.0
    }
  },
  "hei": 4.42,
  "cd": 3.42
}
```

### 3. Get Cities
```http
GET /api/cities
```

**Response:**
```json
{
  "success": true,
  "cities": ["Mumbai", "Delhi", "Bangalore", "Chennai", ...]
}
```

### 4. Get City Data
```http
GET /api/city-data/Mumbai
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "sample_id": "HMPI-001",
      "city": "Mumbai",
      "arsenic": 12.5,
      "cadmium": 2.1,
      ...
    }
  ],
  "count": 5
}
```

### 5. Generate Report
```http
POST /api/generate-report
Content-Type: application/json

{
  "city": "Mumbai"
}
```

**Response:**
```json
{
  "success": true,
  "report": {
    "city": "Mumbai",
    "statistics": {...},
    "average_hmpi": 145.23,
    "sample_count": 5,
    "summary": "AI-generated comprehensive analysis..."
  }
}
```

---

## 🧮 Calculation Methods

### Heavy Metal Pollution Index (HMPI)

**Formula:**
```
HMPI = Σ(Wi × Qi) / ΣWi

Where:
- Wi = Weight of ith parameter (default = 1)
- Qi = Sub-index = (Ci / Si) × 100
- Ci = Concentration of ith metal (µg/L)
- Si = Standard permissible limit (µg/L)
```

**WHO/BIS Standards (µg/L):**
- Arsenic: 10
- Cadmium: 3
- Chromium: 50
- Copper: 2000
- Lead: 10
- Mercury: 6
- Nickel: 70
- Zinc: 3000
- Iron: 300
- Manganese: 400

**Classification:**
- **< 100**: Low pollution (Safe for drinking)
- **100-200**: Medium pollution (Treatment required)
- **200-300**: High pollution (Unsuitable for drinking)
- **> 300**: Very high pollution (Comprehensive treatment needed)

### Heavy Metal Evaluation Index (HEI)

**Formula:**
```
HEI = Σ(Ci / Si)

Where:
- Ci = Measured concentration
- Si = Standard limit
```

**Classification:**
- **< 10**: Low pollution
- **10-20**: Medium pollution
- **> 20**: High pollution

### Contamination Degree (CD)

**Formula:**
```
CD = Σ(Ci / Si - 1)

Where:
- Ci = Measured concentration
- Si = Standard limit
```

**Interpretation:**
- **< 1**: Low contamination
- **1-3**: Moderate contamination
- **> 3**: High contamination
- **Negative**: Below standard limits

---

## ✅ Work Completed

### Phase 1: Core Infrastructure ✓
- [x] Flask application setup with CORS support
- [x] MongoDB integration for data storage
- [x] Environment configuration with dotenv
- [x] Project structure and file organization
- [x] Git repository initialization

### Phase 2: AI Integration ✓
- [x] Google Gemini AI integration
- [x] ChromaDB vector database setup
- [x] RAG (Retrieval-Augmented Generation) implementation
- [x] Knowledge base creation with 20+ expert documents
- [x] Semantic search functionality
- [x] Context-aware response generation

### Phase 3: Calculation Engine ✓
- [x] HMPI calculation algorithm
- [x] HEI calculation implementation
- [x] CD calculation implementation
- [x] WHO/BIS standards integration
- [x] Pollution classification logic
- [x] Individual metal index calculation

### Phase 4: Data Management ✓
- [x] MongoDB schema design
- [x] Sample data generation script (50 records)
- [x] Multi-city support (10 Indian cities)
- [x] Database indexing for performance
- [x] CRUD operations for heavy metal data
- [x] Historical data tracking

### Phase 5: API Development ✓
- [x] RESTful API endpoints
- [x] Chat endpoint with RAG
- [x] HMPI calculation endpoint
- [x] City data retrieval endpoint
- [x] Report generation endpoint
- [x] Knowledge base update endpoint
- [x] Error handling and validation

### Phase 6: Frontend Development ✓
- [x] Responsive web interface
- [x] Interactive chat interface
- [x] HMPI calculator UI
- [x] City data visualization
- [x] Report display interface
- [x] Tab-based navigation
- [x] Loading states and animations
- [x] Accessibility features (ARIA labels)

### Phase 7: Knowledge Base ✓
- [x] HMPI methodology documentation
- [x] Heavy metal health effects
- [x] WHO/BIS standards reference
- [x] Treatment methods information
- [x] Indian context and regulations
- [x] Risk assessment methodologies
- [x] Sampling and testing protocols
- [x] Quality control procedures

### Phase 8: Testing & Documentation ✓
- [x] Diagnostic script for system testing
- [x] PDF knowledge extraction
- [x] Logging implementation
- [x] README documentation
- [x] Code comments and docstrings
- [x] API documentation

---

## 🚧 Future Enhancements

### Planned Features

#### 1. Advanced Analytics
- [ ] **Time-series Analysis**: Track pollution trends over time
- [ ] **Spatial Mapping**: GIS integration for contamination hotspot mapping
- [ ] **Predictive Modeling**: ML models for pollution forecasting
- [ ] **Correlation Analysis**: Identify relationships between metals
- [ ] **Statistical Dashboards**: Interactive charts and graphs

#### 2. Enhanced AI Capabilities
- [ ] **Multi-language Support**: Hindi, Tamil, Telugu, Bengali support
- [ ] **Voice Interface**: Speech-to-text and text-to-speech
- [ ] **Image Analysis**: Upload and analyze water sample images
- [ ] **Comparative Analysis**: Compare multiple cities/regions
- [ ] **Automated Alerts**: Real-time notifications for high pollution

#### 3. Data Management
- [ ] **CSV/Excel Import**: Bulk data upload functionality
- [ ] **Data Export**: Download reports in PDF/Excel format
- [ ] **Data Validation**: Automated quality checks
- [ ] **Version Control**: Track data changes and updates
- [ ] **Cloud Storage**: Integration with AWS S3 or Google Cloud

#### 4. User Management
- [ ] **Authentication**: User login and registration
- [ ] **Role-based Access**: Admin, researcher, viewer roles
- [ ] **User Dashboards**: Personalized analytics
- [ ] **Collaboration**: Share reports and findings
- [ ] **Audit Logs**: Track user activities

#### 5. Mobile Application
- [ ] **React Native App**: iOS and Android support
- [ ] **Offline Mode**: Work without internet
- [ ] **GPS Integration**: Location-based sampling
- [ ] **Camera Integration**: Photo documentation
- [ ] **Push Notifications**: Alert system

#### 6. Integration & Automation
- [ ] **API Gateway**: Public API for third-party integration
- [ ] **Webhook Support**: Real-time data synchronization
- [ ] **Email Notifications**: Automated report delivery
- [ ] **Scheduled Reports**: Daily/weekly/monthly reports
- [ ] **IoT Sensor Integration**: Real-time monitoring

#### 7. Advanced Reporting
- [ ] **Custom Report Templates**: User-defined formats
- [ ] **Regulatory Compliance Reports**: BIS/CPCB formats
- [ ] **Health Risk Assessment**: Detailed risk calculations
- [ ] **Remediation Recommendations**: AI-powered solutions
- [ ] **Cost-Benefit Analysis**: Treatment cost estimation

#### 8. Performance & Scalability
- [ ] **Caching Layer**: Redis integration
- [ ] **Load Balancing**: Handle high traffic
- [ ] **Database Optimization**: Query performance tuning
- [ ] **CDN Integration**: Faster content delivery
- [ ] **Microservices Architecture**: Modular design

#### 9. Quality Assurance
- [ ] **Unit Tests**: Comprehensive test coverage
- [ ] **Integration Tests**: API endpoint testing
- [ ] **Performance Tests**: Load and stress testing
- [ ] **Security Audit**: Vulnerability assessment
- [ ] **Code Quality**: Linting and formatting

#### 10. Documentation & Training
- [ ] **Video Tutorials**: User guides and demos
- [ ] **API Documentation**: Swagger/OpenAPI
- [ ] **Developer Guide**: Contribution guidelines
- [ ] **User Manual**: Comprehensive handbook
- [ ] **Training Materials**: Workshops and webinars

---

## 🤝 Contributing

We welcome contributions from the community! Here's how you can help:

### How to Contribute

1. **Fork the Repository**
   ```bash
   git clone https://github.com/bhawsarathrva/Heavy-Metal-pollution-index.git
   ```

2. **Create a Feature Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make Your Changes**
   - Write clean, documented code
   - Follow PEP 8 style guidelines
   - Add comments and docstrings

4. **Test Your Changes**
   ```bash
   python diagnose.py
   ```

5. **Commit Your Changes**
   ```bash
   git add .
   git commit -m "Add: Your feature description"
   ```

6. **Push to Your Fork**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Create a Pull Request**
   - Describe your changes
   - Reference any related issues
   - Wait for review

### Contribution Guidelines

- **Code Style**: Follow PEP 8 for Python code
- **Documentation**: Update README and docstrings
- **Testing**: Add tests for new features
- **Commits**: Use clear, descriptive commit messages
- **Issues**: Report bugs and suggest features via GitHub Issues

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

---

## 👥 Authors & Acknowledgments

### Development Team
- **Atharva Bhawsar** - Lead Developer
- Repository: [bhawsarathrva/Heavy-Metal-pollution-index](https://github.com/bhawsarathrva/Heavy-Metal-pollution-index)

### Acknowledgments
- **Google Gemini AI**: For providing the LLM capabilities
- **ChromaDB**: For vector database functionality
- **MongoDB**: For robust data storage
- **WHO & BIS**: For water quality standards
- **Open Source Community**: For various libraries and tools

---

## 📞 Support & Contact

### Getting Help
- **GitHub Issues**: [Report bugs or request features](https://github.com/bhawsarathrva/Heavy-Metal-pollution-index/issues)
- **Documentation**: Check this README and code comments
- **Discussions**: Join GitHub Discussions for Q&A

### Reporting Issues
When reporting issues, please include:
- Python version
- Operating system
- Error messages and logs
- Steps to reproduce
- Expected vs actual behavior

---

## 📊 Project Statistics

- **Lines of Code**: ~2,000+
- **API Endpoints**: 6
- **Knowledge Base Documents**: 20+
- **Supported Heavy Metals**: 10
- **Sample Cities**: 10 (Indian cities)
- **Database Collections**: 2 (heavy_metals_data, analysis_reports)

---

## 🌟 Key Highlights

✅ **AI-Powered**: Leverages Google Gemini Pro for intelligent responses  
✅ **RAG Implementation**: Context-aware answers using vector search  
✅ **Comprehensive**: Covers HMPI, HEI, CD calculations  
✅ **Standards-Compliant**: Based on WHO and BIS guidelines  
✅ **User-Friendly**: Intuitive web interface  
✅ **Scalable**: MongoDB for efficient data management  
✅ **Open Source**: MIT licensed for community use  
✅ **Well-Documented**: Extensive documentation and comments  

---

## 🔗 Useful Links

- **WHO Water Quality Guidelines**: [WHO Website](https://www.who.int/water_sanitation_health/publications/drinking-water-quality-guidelines)
- **BIS Standards**: [Bureau of Indian Standards](https://www.bis.gov.in/)
- **CPCB**: [Central Pollution Control Board](https://cpcb.nic.in/)
- **Google Gemini**: [Google AI](https://ai.google.dev/)
- **ChromaDB**: [ChromaDB Docs](https://docs.trychroma.com/)
- **Flask**: [Flask Documentation](https://flask.palletsprojects.com/)

---

## 📝 Changelog

### Version 1.0.0 (Current)
- Initial release
- Core HMPI calculation functionality
- AI chatbot with RAG
- MongoDB integration
- Web interface
- API endpoints
- Knowledge base setup
- Sample data generation

---

## ⚠️ Disclaimer

This software is provided for **research and educational purposes only**. While the calculations are based on WHO and BIS standards, always consult with certified laboratories and environmental experts for official water quality assessments. The AI-generated responses should be verified with authoritative sources before making critical decisions.

---

## 🙏 Thank You

Thank you for using HMPI Bot! We hope this tool helps in your efforts to monitor and improve groundwater quality. Together, we can work towards cleaner, safer water for all.

**Star ⭐ this repository if you find it helpful!**

---

*Last Updated: December 2025*
