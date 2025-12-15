# 📚 RAG Chatbot Dataset Requirements & Resources

## 🎯 Overview

This document provides comprehensive information about datasets required to train and fine-tune the HMPI RAG chatbot for high accuracy.

---

## 📊 **Dataset Types & Formats**

### **1. Knowledge Base Documents (For RAG - Pinecone)**

#### **Purpose**: Provide context for chatbot responses

| Data Type | Format | Size | Priority |
|-----------|--------|------|----------|
| Research Papers | PDF, TXT | 200-500 papers | **HIGH** |
| Technical Docs | PDF, MD, HTML | 100-300 docs | **HIGH** |
| Guidelines | PDF, DOCX | 50-100 docs | **MEDIUM** |
| Case Studies | JSON, MD | 200-500 cases | **MEDIUM** |

**Example Structure**:
```json
{
  "documents": [
    {
      "id": "doc_001",
      "title": "Heavy Metal Pollution Index Methodology",
      "content": "Full text content here...",
      "category": "methodology",
      "metadata": {
        "authors": ["Author 1"],
        "year": 2023,
        "source": "Journal Name",
        "keywords": ["HMPI", "calculation"]
      }
    }
  ]
}
```

---

### **2. Q&A Pairs (For Fine-tuning)**

#### **Purpose**: Train the model on domain-specific Q&A

| Format | Minimum | Recommended | Optimal |
|--------|---------|-------------|---------|
| JSON | 500 pairs | 2,000 pairs | 10,000+ pairs |
| CSV | 500 pairs | 2,000 pairs | 10,000+ pairs |
| JSONL | 500 pairs | 2,000 pairs | 10,000+ pairs |

**JSON Format**:
```json
{
  "qa_pairs": [
    {
      "question": "What is HMPI and how is it calculated?",
      "answer": "Heavy Metal Pollution Index (HMPI) is calculated using: HMPI = Σ(Wi × Qi) / ΣWi, where Wi is weight and Qi = (Ci/Si) × 100",
      "category": "methodology",
      "difficulty": "intermediate",
      "keywords": ["HMPI", "calculation", "formula"],
      "source": "WHO Guidelines"
    }
  ]
}
```

**CSV Format**:
```csv
question,answer,category,difficulty,source
"What is the WHO standard for arsenic?","10 µg/L","standards","basic","WHO 2022"
"How to calculate HMPI?","HMPI = Σ(Wi × Qi) / ΣWi","methodology","intermediate","Research"
```

---

### **3. Conversational Data (For Fine-tuning)**

#### **Purpose**: Train on realistic multi-turn conversations

**JSONL Format** (OpenAI fine-tuning format):
```jsonl
{"messages": [{"role": "system", "content": "You are an expert on HMPI."}, {"role": "user", "content": "What is HMPI?"}, {"role": "assistant", "content": "HMPI is a comprehensive method..."}]}
{"messages": [{"role": "system", "content": "You are an expert on HMPI."}, {"role": "user", "content": "Is arsenic dangerous?"}, {"role": "assistant", "content": "Yes, arsenic is highly dangerous..."}]}
```

**Recommended Size**: 5,000-20,000 conversation turns

---

### **4. Structured Data (For Database)**

#### **A. Metal Standards Database**

**CSV Format**:
```csv
metal,who_standard_ugl,bis_standard_ugl,health_effects,sources,treatment
Arsenic,10,10,"Cancer, skin lesions","Geological, industrial","RO, ion exchange"
Cadmium,3,3,"Kidney damage, cancer","Industrial, batteries","RO, ion exchange"
Lead,10,10,"Neurological damage","Plumbing, industrial","RO, activated carbon"
```

#### **B. Historical Sample Data**

**CSV Format**:
```csv
sample_id,location,lat,lon,date,arsenic,cadmium,lead,chromium,mercury,hmpi,classification
HMPI-001,Delhi,28.61,77.21,2024-01-15,12.5,2.1,11.2,45.0,4.5,145.67,Moderate
HMPI-002,Mumbai,19.08,72.88,2024-01-16,8.3,1.5,9.8,38.2,3.2,98.45,Safe
```

#### **C. Case Studies**

**JSON Format**:
```json
{
  "case_studies": [
    {
      "id": "case_001",
      "location": "West Bengal, India",
      "issue": "Arsenic contamination",
      "year": 2023,
      "affected_population": 5000000,
      "contamination_level": {"arsenic_avg": 50, "unit": "µg/L"},
      "intervention": ["Arsenic removal plants", "Alternative water supply"],
      "outcome": "60% reduction in exposure",
      "references": ["DOI:10.xxxx/xxxxx"]
    }
  ]
}
```

---

## 🔍 **Data Sources**

### **1. Academic & Research Sources**

#### **Databases**:
- **PubMed**: https://pubmed.ncbi.nlm.nih.gov/
  - Search: "Heavy Metal Pollution Index"
  - Filter: Last 5 years, Free full text
  
- **Google Scholar**: https://scholar.google.com/
  - Search: "HMPI groundwater India"
  - Download PDFs of open-access papers
  
- **ResearchGate**: https://www.researchgate.net/
  - Search: "Heavy metal water quality assessment"
  
- **ScienceDirect**: https://www.sciencedirect.com/
  - Search: "Groundwater contamination heavy metals"

#### **Recommended Papers** (Download these):
1. "Heavy Metal Pollution Index for Groundwater Quality Assessment" (2020)
2. "Health Risk Assessment of Heavy Metals in Drinking Water" (2021)
3. "Groundwater Contamination in India: A Comprehensive Review" (2022)
4. "Application of HMPI in Water Quality Monitoring" (2023)

---

### **2. Government & Regulatory Sources**

#### **WHO (World Health Organization)**:
- **Guidelines for Drinking Water Quality** (4th Edition)
  - Download: https://www.who.int/publications/i/item/9789241549950
  - Format: PDF
  - Pages: 631 pages
  
#### **BIS (Bureau of Indian Standards)**:
- **IS 10500:2012** - Drinking Water Specification
  - Purchase/Download from BIS website
  - Format: PDF

#### **CPCB (Central Pollution Control Board, India)**:
- **Water Quality Reports**
  - Download: https://cpcb.nic.in/
  - Format: PDF, Excel
  
#### **CGWB (Central Ground Water Board)**:
- **Groundwater Quality Reports**
  - Download: http://cgwb.gov.in/
  - Format: PDF, Excel

---

### **3. Open Datasets**

#### **Kaggle**:
- Search: "water quality dataset"
- Recommended datasets:
  - "Water Quality Dataset" (5,000+ samples)
  - "Indian Water Quality Data" (10,000+ samples)
  - "Heavy Metal Contamination Dataset"

#### **Data.gov.in**:
- Search: "groundwater quality"
- Download state-wise water quality data
- Format: CSV, Excel

#### **UCI Machine Learning Repository**:
- "Water Quality Dataset"
- Format: CSV

---

## 📦 **Ready-to-Use Dataset Templates**

### **Template 1: Q&A Dataset (500 pairs)**

Download from: `training_data/qa_dataset_template.json`

**Categories**:
- HMPI Methodology (100 pairs)
- Health Effects (100 pairs)
- WHO/BIS Standards (100 pairs)
- Treatment Methods (100 pairs)
- Indian Context (100 pairs)

### **Template 2: Conversational Dataset (1,000 turns)**

Download from: `training_data/conversations_template.jsonl`

**Conversation Types**:
- Basic Q&A (300 turns)
- Multi-turn discussions (400 turns)
- Troubleshooting (200 turns)
- Data interpretation (100 turns)

### **Template 3: Knowledge Base (200 documents)**

Download from: `training_data/knowledge_base_template.json`

**Document Types**:
- Research summaries (80 docs)
- Technical guides (60 docs)
- Case studies (40 docs)
- Standards documentation (20 docs)

---

## 🛠️ **Dataset Preparation Workflow**

### **Step 1: Collect Raw Data**

```bash
# Create directories
mkdir -p training_data/{raw,processed,embeddings}

# Download research papers
# Download WHO/BIS guidelines
# Download open datasets
```

### **Step 2: Process PDFs**

```python
# Use the provided script
python prepare_datasets.py

# This will:
# 1. Extract text from PDFs
# 2. Create Q&A pairs
# 3. Generate conversational data
# 4. Structure knowledge base
```

### **Step 3: Create Embeddings**

```python
# Run embedding generation
python generate_embeddings.py

# This will:
# 1. Generate OpenAI embeddings
# 2. Upload to Pinecone
# 3. Create vector index
```

### **Step 4: Validate Data**

```python
# Validate dataset quality
python validate_datasets.py

# Checks:
# - Format correctness
# - Missing fields
# - Data quality
# - Duplicate detection
```

---

## 📊 **Recommended Dataset Sizes for High Accuracy**

### **Minimum (Basic Functionality)**:
- Research Papers: 50
- Q&A Pairs: 500
- Conversational Turns: 1,000
- Knowledge Documents: 100
- Historical Samples: 1,000

### **Recommended (Good Accuracy)**:
- Research Papers: 200
- Q&A Pairs: 2,000
- Conversational Turns: 5,000
- Knowledge Documents: 300
- Historical Samples: 10,000

### **Optimal (High Accuracy)**:
- Research Papers: 500+
- Q&A Pairs: 10,000+
- Conversational Turns: 20,000+
- Knowledge Documents: 500+
- Historical Samples: 50,000+

---

## 🎯 **Priority Order**

### **Phase 1 (Essential)**:
1. ✅ WHO/BIS Standards (Download PDFs)
2. ✅ Top 50 Research Papers (HMPI methodology)
3. ✅ 500 Q&A Pairs (Create manually or use GPT-4)
4. ✅ Metal Standards Database (Use provided template)

### **Phase 2 (Important)**:
1. ✅ 100 Technical Documents
2. ✅ 2,000 Q&A Pairs
3. ✅ 5,000 Conversational Turns
4. ✅ 100 Case Studies

### **Phase 3 (Enhancement)**:
1. ✅ 500+ Research Papers
2. ✅ 10,000+ Q&A Pairs
3. ✅ 20,000+ Conversational Turns
4. ✅ 50,000+ Historical Samples

---

## 📝 **Sample Dataset Creation**

### **Using GPT-4 to Generate Q&A Pairs**:

```python
import openai

prompt = """Generate 10 Q&A pairs about Heavy Metal Pollution Index (HMPI).
Include questions about:
- HMPI calculation
- WHO standards
- Health effects
- Treatment methods

Format as JSON with question, answer, category, keywords."""

response = openai.ChatCompletion.create(
    model="gpt-4",
    messages=[{"role": "user", "content": prompt}]
)

# Save to file
```

---

## 🔗 **Download Links**

### **Essential Documents**:
1. WHO Guidelines: https://www.who.int/publications/i/item/9789241549950
2. BIS IS 10500:2012: https://www.bis.gov.in/
3. CPCB Reports: https://cpcb.nic.in/water-quality-status/

### **Open Datasets**:
1. Kaggle Water Quality: https://www.kaggle.com/datasets
2. Data.gov.in: https://data.gov.in/
3. UCI Repository: https://archive.ics.uci.edu/

---

## ✅ **Quick Start Checklist**

- [ ] Download WHO Guidelines PDF
- [ ] Download BIS IS 10500:2012
- [ ] Collect 50 research papers from PubMed
- [ ] Create 500 Q&A pairs (use GPT-4 or manual)
- [ ] Download 3 open datasets from Kaggle
- [ ] Run `prepare_datasets.py` script
- [ ] Generate embeddings with OpenAI
- [ ] Upload to Pinecone
- [ ] Test chatbot with sample queries

---

**For high accuracy, focus on quality over quantity. Start with Phase 1 essentials, then expand!** 🚀
