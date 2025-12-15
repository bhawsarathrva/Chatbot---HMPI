# 🏗️ HMPI Analysis Platform - Complete Architecture

## 📋 Problem Statement (SIH)

Develop an automated, user-friendly application that can compute Heavy Metal Pollution Indices (HMPI) in groundwater using standard formulas with minimal manual intervention.

---

## 🎯 Solution Overview

A comprehensive platform where:
1. **Researchers upload location-based datasets** containing heavy metal concentrations
2. **System automatically calculates HMPI** and categorizes water quality
3. **Interactive dashboard visualizes** pollution data on maps
4. **AI Chatbot answers queries** about heavy metal pollution using LangChain
5. **Policy trackers** can monitor and analyze trends

---

## 🏛️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND LAYER                          │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────┐ │
│  │  Dashboard UI    │  │   Map Interface  │  │   Chatbot    │ │
│  │  - Data Upload   │  │   - Leaflet.js   │  │   - Chat UI  │ │
│  │  - Visualizations│  │   - Heatmaps     │  │   - History  │ │
│  │  - Analytics     │  │   - Markers      │  │   - Context  │ │
│  └──────────────────┘  └──────────────────┘  └──────────────┘ │
│           React.js / Next.js with TypeScript                    │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      API GATEWAY LAYER                          │
│                    FastAPI / Flask Backend                      │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐   │
│  │ Upload API   │  │  HMPI API    │  │   Chatbot API      │   │
│  │ - CSV/Excel  │  │  - Calculate │  │   - LangChain      │   │
│  │ - Validation │  │  - Classify  │  │   - RAG Pipeline   │   │
│  │ - Processing │  │  - Batch     │  │   - Context Mgmt   │   │
│  └──────────────┘  └──────────────┘  └────────────────────┘   │
└────────────────────────┬────────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         ▼               ▼               ▼
┌─────────────────┐ ┌─────────────┐ ┌──────────────────────┐
│  BUSINESS LOGIC │ │   AI/ML     │ │   DATA PROCESSING    │
│                 │ │   LAYER     │ │                      │
│ - HMPI Engine   │ │ LangChain   │ │ - Pandas Pipeline    │
│ - HEI Engine    │ │ - Agents    │ │ - Data Validation    │
│ - CD Engine     │ │ - Chains    │ │ - Geo-processing     │
│ - Classifier    │ │ - Memory    │ │ - Aggregation        │
│ - Risk Assess   │ │ - Tools     │ │ - Transformation     │
└─────────────────┘ └─────────────┘ └──────────────────────┘
         │               │               │
         └───────────────┼───────────────┘
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      STORAGE LAYER                              │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────┐ │
│  │    MongoDB       │  │   Pinecone DB    │  │  File Store  │ │
│  │                  │  │                  │  │              │ │
│  │ - Sample Data    │  │ - Embeddings     │  │ - Uploads    │ │
│  │ - User Data      │  │ - Vector Search  │  │ - Reports    │ │
│  │ - Calculations   │  │ - Knowledge Base │  │ - Exports    │ │
│  │ - Reports        │  │ - Chat History   │  │ - Logs       │ │
│  │ - Locations      │  │ - Semantic Index │  │              │ │
│  └──────────────────┘  └──────────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────────────┘
         │                       │                    │
         └───────────────────────┼────────────────────┘
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                    EXTERNAL SERVICES                            │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐   │
│  │  OpenAI API  │  │  Gemini API  │  │   Map Services     │   │
│  │  - GPT-4     │  │  - Gemini    │  │   - Leaflet        │   │
│  │  - Embeddings│  │  - Embeddings│  │   - OpenStreetMap  │   │
│  └──────────────┘  └──────────────┘  └────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Data Flow Architecture

### 1. Dataset Upload Flow
```
User Upload CSV/Excel
    ↓
Validation (Schema, Data Types, Ranges)
    ↓
Geo-coordinate Verification
    ↓
Parse & Transform Data
    ↓
Store in MongoDB (Raw Data Collection)
    ↓
Trigger HMPI Calculation Pipeline
    ↓
Calculate HMPI, HEI, CD for each sample
    ↓
Classify Water Quality (Safe/Moderate/Unsafe/Critical)
    ↓
Store Results in MongoDB (Processed Data Collection)
    ↓
Update Dashboard & Map Visualization
```

### 2. Chatbot Query Flow
```
User Question
    ↓
LangChain Agent Receives Query
    ↓
Query Understanding & Intent Classification
    ↓
Retrieve Context from Pinecone (Vector Search)
    ↓
Retrieve Relevant Data from MongoDB (if needed)
    ↓
LangChain Chain Execution
    ↓
LLM Generation (OpenAI/Gemini)
    ↓
Response Formatting
    ↓
Return to User with Citations
```

### 3. Location-Based Query Flow
```
User Selects Location on Map / Enters Location
    ↓
Query MongoDB for Location Data
    ↓
Retrieve Historical HMPI Data
    ↓
Aggregate Statistics (Mean, Trend, Risk Level)
    ↓
Classify Current Status
    ↓
Display on Dashboard with:
    - HMPI Value & Classification
    - Individual Metal Concentrations
    - Trend Charts
    - Risk Assessment
    - Recommendations
```

---

## 🗂️ Database Schema

### MongoDB Collections

#### 1. **raw_samples** Collection
```javascript
{
  _id: ObjectId,
  sample_id: String,              // Unique identifier
  location_name: String,          // City/Village name
  latitude: Number,               // Geo-coordinate
  longitude: Number,              // Geo-coordinate
  sample_date: Date,              // Collection date
  depth_meters: Number,           // Well depth
  water_source: String,           // Borewell/Hand Pump/etc
  
  // Heavy Metal Concentrations (µg/L)
  arsenic: Number,
  cadmium: Number,
  chromium: Number,
  copper: Number,
  lead: Number,
  mercury: Number,
  nickel: Number,
  zinc: Number,
  iron: Number,
  manganese: Number,
  
  // Additional Parameters
  ph: Number,
  tds: Number,
  temperature: Number,
  conductivity: Number,
  
  // Metadata
  uploaded_by: String,
  upload_date: Date,
  lab_verified: Boolean,
  remarks: String
}
```

#### 2. **processed_results** Collection
```javascript
{
  _id: ObjectId,
  sample_id: String,              // Reference to raw_samples
  location_name: String,
  latitude: Number,
  longitude: Number,
  
  // Calculated Indices
  hmpi: {
    value: Number,
    classification: String,       // Safe/Moderate/Unsafe/Critical
    individual_indices: Object    // Per-metal indices
  },
  hei: Number,
  cd: Number,
  
  // Risk Assessment
  risk_level: String,             // Low/Medium/High/Critical
  health_risk_score: Number,
  metals_of_concern: Array,       // Metals exceeding limits
  
  // Recommendations
  treatment_required: Boolean,
  recommended_actions: Array,
  
  // Metadata
  calculated_date: Date,
  calculation_version: String
}
```

#### 3. **locations** Collection
```javascript
{
  _id: ObjectId,
  location_name: String,
  latitude: Number,
  longitude: Number,
  
  // Aggregated Statistics
  total_samples: Number,
  latest_sample_date: Date,
  average_hmpi: Number,
  trend: String,                  // Improving/Stable/Worsening
  
  // Historical Data
  hmpi_history: [
    {
      date: Date,
      hmpi: Number,
      classification: String
    }
  ],
  
  // Metadata
  first_sampled: Date,
  last_updated: Date
}
```

#### 4. **chat_history** Collection
```javascript
{
  _id: ObjectId,
  session_id: String,
  user_id: String,
  messages: [
    {
      role: String,               // user/assistant
      content: String,
      timestamp: Date,
      context_used: Array,        // References to documents
      metadata: Object
    }
  ],
  created_at: Date,
  updated_at: Date
}
```

#### 5. **knowledge_base** Collection
```javascript
{
  _id: ObjectId,
  title: String,
  content: String,
  category: String,               // HMPI/Standards/Health/Treatment
  tags: Array,
  source: String,
  created_at: Date,
  updated_at: Date
}
```

### Pinecone Index Structure

```javascript
{
  id: String,                     // Unique document ID
  values: Array[1536],            // Embedding vector (OpenAI ada-002)
  metadata: {
    text: String,                 // Original text
    category: String,             // Document category
    source: String,               // Source reference
    timestamp: Date
  }
}
```

---

## 🧩 Component Architecture

### Backend Components

#### 1. **FastAPI Application Structure**
```
backend/
├── main.py                      # FastAPI app entry point
├── config.py                    # Configuration management
├── requirements.txt             # Dependencies
│
├── api/
│   ├── __init__.py
│   ├── upload.py                # Dataset upload endpoints
│   ├── hmpi.py                  # HMPI calculation endpoints
│   ├── chatbot.py               # Chatbot endpoints
│   ├── locations.py             # Location-based queries
│   └── dashboard.py             # Dashboard data endpoints
│
├── core/
│   ├── __init__.py
│   ├── hmpi_calculator.py       # HMPI calculation engine
│   ├── classifier.py            # Water quality classifier
│   ├── risk_assessor.py         # Health risk assessment
│   └── data_processor.py        # Data validation & processing
│
├── ai/
│   ├── __init__.py
│   ├── langchain_agent.py       # LangChain agent setup
│   ├── chains.py                # Custom LangChain chains
│   ├── tools.py                 # Custom tools for agent
│   ├── embeddings.py            # Embedding management
│   └── memory.py                # Conversation memory
│
├── database/
│   ├── __init__.py
│   ├── mongodb.py               # MongoDB connection & queries
│   ├── pinecone_db.py           # Pinecone connection & queries
│   └── models.py                # Pydantic models
│
├── services/
│   ├── __init__.py
│   ├── upload_service.py        # File upload handling
│   ├── calculation_service.py   # Batch calculations
│   └── export_service.py        # Report generation
│
└── utils/
    ├── __init__.py
    ├── validators.py            # Data validation
    ├── constants.py             # WHO/BIS standards
    └── helpers.py               # Utility functions
```

#### 2. **Frontend Structure**
```
frontend/
├── public/
│   ├── index.html
│   └── assets/
│
├── src/
│   ├── App.tsx                  # Main app component
│   ├── index.tsx                # Entry point
│   │
│   ├── components/
│   │   ├── Dashboard/
│   │   │   ├── Dashboard.tsx
│   │   │   ├── StatsCard.tsx
│   │   │   ├── TrendChart.tsx
│   │   │   └── DataTable.tsx
│   │   │
│   │   ├── Map/
│   │   │   ├── MapView.tsx
│   │   │   ├── LocationMarker.tsx
│   │   │   ├── HeatmapLayer.tsx
│   │   │   └── LocationPopup.tsx
│   │   │
│   │   ├── Chatbot/
│   │   │   ├── ChatInterface.tsx
│   │   │   ├── MessageList.tsx
│   │   │   ├── MessageInput.tsx
│   │   │   └── TypingIndicator.tsx
│   │   │
│   │   ├── Upload/
│   │   │   ├── FileUpload.tsx
│   │   │   ├── DataPreview.tsx
│   │   │   └── ValidationResults.tsx
│   │   │
│   │   └── Common/
│   │       ├── Header.tsx
│   │       ├── Sidebar.tsx
│   │       ├── LoadingSpinner.tsx
│   │       └── ErrorBoundary.tsx
│   │
│   ├── pages/
│   │   ├── Home.tsx
│   │   ├── Analysis.tsx
│   │   ├── Reports.tsx
│   │   └── Settings.tsx
│   │
│   ├── services/
│   │   ├── api.ts               # API client
│   │   ├── websocket.ts         # WebSocket for real-time updates
│   │   └── storage.ts           # Local storage management
│   │
│   ├── hooks/
│   │   ├── useHMPI.ts
│   │   ├── useChat.ts
│   │   ├── useMap.ts
│   │   └── useUpload.ts
│   │
│   ├── store/
│   │   ├── index.ts             # Redux/Zustand store
│   │   ├── slices/
│   │   │   ├── dataSlice.ts
│   │   │   ├── chatSlice.ts
│   │   │   └── uiSlice.ts
│   │
│   ├── styles/
│   │   ├── globals.css
│   │   ├── theme.ts
│   │   └── components/
│   │
│   └── utils/
│       ├── formatters.ts
│       ├── validators.ts
│       └── constants.ts
│
├── package.json
├── tsconfig.json
└── tailwind.config.js
```

---

## 🔧 Technology Stack

### Backend
- **Framework**: FastAPI (async, high performance)
- **AI/ML**: 
  - LangChain (agent framework)
  - OpenAI GPT-4 / Google Gemini (LLM)
  - OpenAI Embeddings (text-embedding-ada-002)
- **Databases**:
  - MongoDB (primary data storage)
  - Pinecone (vector database for RAG)
- **Data Processing**: Pandas, NumPy
- **Validation**: Pydantic
- **File Handling**: openpyxl, python-multipart

### Frontend
- **Framework**: Next.js 14 (React with TypeScript)
- **UI Library**: 
  - Tailwind CSS (styling)
  - shadcn/ui (components)
  - Framer Motion (animations)
- **Maps**: Leaflet.js with React-Leaflet
- **Charts**: Recharts / Chart.js
- **State Management**: Zustand / Redux Toolkit
- **API Client**: Axios with React Query

### DevOps
- **Containerization**: Docker, Docker Compose
- **API Documentation**: FastAPI auto-docs (Swagger)
- **Logging**: Python logging, Winston (Node.js)
- **Environment**: python-dotenv, dotenv

---

## 📊 Key Features Implementation

### 1. Dataset Upload & Processing
- Drag-and-drop file upload (CSV/Excel)
- Real-time validation with error highlighting
- Automatic geo-coordinate verification
- Batch processing with progress tracking
- Duplicate detection and handling

### 2. HMPI Calculation Engine
- Automated calculation for all samples
- Support for custom weights
- Batch processing optimization
- Real-time classification
- Historical trend analysis

### 3. Interactive Dashboard
- Real-time statistics cards
- Trend charts (time-series)
- Location-wise breakdown
- Risk level distribution
- Export functionality (PDF/Excel)

### 4. Map Visualization
- Interactive map with zoom/pan
- Color-coded markers (by risk level)
- Heatmap overlay for pollution intensity
- Click for detailed information
- Filter by date range, risk level, metals

### 5. AI Chatbot (LangChain)
- Natural language query understanding
- Context-aware responses using RAG
- Access to real-time data
- Multi-turn conversations
- Citation of sources
- Suggested follow-up questions

### 6. Location-Based Queries
- Search by location name or coordinates
- Historical HMPI data visualization
- Trend analysis (improving/worsening)
- Comparative analysis with nearby locations
- Downloadable reports

---

## 🔐 Security & Performance

### Security
- API key authentication
- Rate limiting
- Input validation and sanitization
- SQL injection prevention (using ORMs)
- CORS configuration
- Environment variable protection

### Performance
- Database indexing (MongoDB)
- Vector search optimization (Pinecone)
- Caching layer (Redis - optional)
- Lazy loading for large datasets
- Pagination for API responses
- WebSocket for real-time updates

---

## 📈 Scalability Considerations

1. **Horizontal Scaling**: Stateless API design
2. **Database Sharding**: MongoDB sharding for large datasets
3. **CDN**: Static asset delivery
4. **Load Balancing**: Nginx/HAProxy
5. **Microservices**: Separate chatbot and calculation services
6. **Queue System**: Celery for background tasks

---

## 🚀 Deployment Architecture

```
┌─────────────────────────────────────────┐
│          Load Balancer (Nginx)          │
└────────────┬────────────────────────────┘
             │
    ┌────────┴────────┐
    ▼                 ▼
┌─────────┐      ┌─────────┐
│ FastAPI │      │ FastAPI │
│ Server 1│      │ Server 2│
└────┬────┘      └────┬────┘
     │                │
     └────────┬───────┘
              ▼
    ┌──────────────────┐
    │     MongoDB      │
    │   Replica Set    │
    └──────────────────┘
              │
              ▼
    ┌──────────────────┐
    │  Pinecone Cloud  │
    └──────────────────┘
```

---

## 📝 API Endpoints Summary

### Upload APIs
- `POST /api/upload/dataset` - Upload CSV/Excel
- `GET /api/upload/status/{task_id}` - Check upload status
- `POST /api/upload/validate` - Validate before upload

### HMPI APIs
- `POST /api/hmpi/calculate` - Calculate HMPI for data
- `GET /api/hmpi/location/{location}` - Get HMPI by location
- `GET /api/hmpi/batch/{batch_id}` - Get batch results

### Chatbot APIs
- `POST /api/chat/message` - Send message to chatbot
- `GET /api/chat/history/{session_id}` - Get chat history
- `DELETE /api/chat/session/{session_id}` - Clear session

### Location APIs
- `GET /api/locations` - Get all locations
- `GET /api/locations/{location}/details` - Location details
- `GET /api/locations/{location}/history` - Historical data

### Dashboard APIs
- `GET /api/dashboard/stats` - Overall statistics
- `GET /api/dashboard/trends` - Trend data
- `GET /api/dashboard/map-data` - Map visualization data

---

This architecture provides a robust, scalable, and user-friendly solution for the SIH problem statement!
