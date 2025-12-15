from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
import google.generativeai as genai
import chromadb
from chromadb.utils import embedding_functions
import numpy as np
from datetime import datetime
import os
from dotenv import load_dotenv

app = Flask(__name__)
CORS(app)

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")  
MONGODB_URI = "mongodb://localhost:27017/" 

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-pro')

chroma_client = chromadb.PersistentClient(path="./chroma_db")
gemini = embedding_functions.GoogleGenerativeAiEmbeddingFunction(api_key="GEMINI_API_KEY")

try:
    collection = chroma_client.get_collection(
        name="hmpi_knowledge",
        embedding_function=gemini
    )
except:
    collection = chroma_client.create_collection(
        name="hmpi_knowledge",
        embedding_function=gemini
    )

mongo_client = MongoClient(MONGODB_URI)
db = mongo_client['hmpi']
heavy_metals_collection = db['HMPI_SIH']
reports_collection = db['analysis_reports']

def calculate_hmpi(metal_concentrations, weights=None):
    """
    Calculate Heavy Metal Pollution Index
    metal_concentrations: dict with metal names and their concentrations
    weights: dict with metal names and their weights (default equal weights)
    """
    if weights is None:
        weights = {metal: 1 for metal in metal_concentrations.keys()}
    
    standards = {
        'arsenic': 10, 'cadmium': 3, 'chromium': 50, 'copper': 2000,
        'lead': 10, 'mercury': 6, 'nickel': 70, 'zinc': 3000,
        'iron': 300, 'manganese': 400
    }
    
    hmpi = 0
    total_weight = sum(weights.values())
    
    for metal, conc in metal_concentrations.items():
        metal_lower = metal.lower()
        if metal_lower in standards:
            Wi = weights.get(metal, 1)
            Si = standards[metal_lower]
            Qi = (conc / Si) * 100
            Hi = Wi * Qi
            hmpi += Hi
    
    hmpi = hmpi / total_weight if total_weight > 0 else 0
    
    if hmpi < 100:
        classification = "Low pollution"
    elif hmpi < 200:
        classification = "Medium pollution"
    elif hmpi < 300:
        classification = "High pollution"
    else:
        classification = "Very high pollution"
    
    return {
        'hmpi_value': round(hmpi, 2),
        'classification': classification,
        'individual_indices': {
            metal: round((conc / standards[metal.lower()]) * 100, 2)
            for metal, conc in metal_concentrations.items()
            if metal.lower() in standards
        }
    }

def calculate_hei(metal_concentrations):
    """Calculate Heavy Metal Evaluation Index"""
    standards = {
        'arsenic': 10, 'cadmium': 3, 'chromium': 50, 'copper': 2000,
        'lead': 10, 'mercury': 6, 'nickel': 70, 'zinc': 3000
    }
    
    hei = sum(
        metal_concentrations[metal] / standards[metal.lower()]
        for metal in metal_concentrations
        if metal.lower() in standards
    )
    
    return round(hei, 2)

def calculate_cd(metal_concentrations):
    """Calculate Contamination Degree"""
    standards = {
        'arsenic': 10, 'cadmium': 3, 'chromium': 50, 'copper': 2000,
        'lead': 10, 'mercury': 6, 'nickel': 70, 'zinc': 3000
    }
    
    cf_sum = sum(
        (metal_concentrations[metal] / standards[metal.lower()]) - 1
        for metal in metal_concentrations
        if metal.lower() in standards
    )
    
    return round(cf_sum, 2)

def query_knowledge_base(query, n_results=3):
    try:
        results = collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        if results['documents'] and results['documents'][0]:
            context = "\n\n".join(results['documents'][0])
            return context
        return None
    except Exception as e:
        print(f"Error querying knowledge base: {e}")
        return None

def generate_ai_response(user_query, context=None):
    """Generate response using Gemini with RAG context"""
    try:
        if context:
            prompt = f"""You are an expert assistant for Heavy Metal Pollution Index (HMPI) analysis.
            
Context from knowledge base:
{context}

User Question: {user_query}

Provide a clear, accurate, and helpful response based on the context and your knowledge of HMPI, groundwater contamination, and heavy metal analysis. If the context doesn't contain relevant information, use your general knowledge but mention that."""
        else:
            prompt = f"""You are an expert assistant for Heavy Metal Pollution Index (HMPI) analysis.

User Question: {user_query}

Provide a clear, accurate, and helpful response about HMPI, groundwater contamination, heavy metal analysis, or related topics."""
        
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error generating response: {str(e)}"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chatbot queries"""
    try:
        data = request.json
        user_message = data.get('message', '')
        
        context = query_knowledge_base(user_message)
        
        response = generate_ai_response(user_message, context)
        
        return jsonify({
            'success': True,
            'response': response,
            'has_context': context is not None
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/cities', methods=['GET'])
def get_cities():
    """Get list of available cities"""
    try:
        cities = heavy_metals_collection.distinct('city')
        return jsonify({
            'success': True,
            'cities': cities
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/city-data/<city>', methods=['GET'])
def get_city_data(city):
    """Get heavy metal data for a specific city"""
    try:
        data = list(heavy_metals_collection.find(
            {'city': city},
            {'_id': 0}
        ))
        
        return jsonify({
            'success': True,
            'data': data,
            'count': len(data)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/calculate-hmpi', methods=['POST'])
def calculate_hmpi_endpoint():
    """Calculate HMPI from provided data"""
    try:
        data = request.json
        metal_concentrations = data.get('concentrations', {})
        weights = data.get('weights', None)
        
        result = calculate_hmpi(metal_concentrations, weights)
        hei = calculate_hei(metal_concentrations)
        cd = calculate_cd(metal_concentrations)
        
        return jsonify({
            'success': True,
            'hmpi': result,
            'hei': hei,
            'cd': cd
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/generate-report', methods=['POST'])
def generate_report():
    """Generate AI-based decision support report"""
    try:
        data = request.json
        city = data.get('city', '')
        
        city_data = list(heavy_metals_collection.find(
            {'city': city},
            {'_id': 0}
        ))
        
        if not city_data:
            return jsonify({
                'success': False,
                'error': 'No data found for this city'
            }), 404
        
        metals = ['arsenic', 'cadmium', 'chromium', 'copper', 'lead', 
                  'mercury', 'nickel', 'zinc', 'iron', 'manganese']
        
        stats = {}
        for metal in metals:
            values = [d[metal] for d in city_data if metal in d]
            if values:
                stats[metal] = {
                    'mean': round(np.mean(values), 2),
                    'max': round(max(values), 2),
                    'min': round(min(values), 2),
                    'std': round(np.std(values), 2)
                }
        
        hmpi_values = []
        for record in city_data:
            concentrations = {m: record[m] for m in metals if m in record}
            hmpi_result = calculate_hmpi(concentrations)
            hmpi_values.append(hmpi_result['hmpi_value'])
        
        avg_hmpi = round(np.mean(hmpi_values), 2)
        
        prompt = f"""Generate a comprehensive analytical report for groundwater heavy metal pollution in {city}.

Data Summary:
- Number of sampling locations: {len(city_data)}
- Average HMPI: {avg_hmpi}
- Metal concentrations (mean values in µg/L):
{chr(10).join([f'  - {metal.capitalize()}: {stats[metal]["mean"]} (range: {stats[metal]["min"]}-{stats[metal]["max"]})' for metal in stats])}

Provide:
1. Overall pollution assessment
2. Key heavy metals of concern
3. Health risk implications
4. Recommended actions and interventions
5. Areas requiring immediate attention

Be specific, actionable, and evidence-based."""
        
        summary = model.generate_content(prompt).text
        
        report = {
            'city': city,
            'generated_date': datetime.now(),
            'statistics': stats,
            'average_hmpi': avg_hmpi,
            'sample_count': len(city_data),
            'ai_summary': summary
        }
        
        reports_collection.insert_one(report)
        
        return jsonify({
            'success': True,
            'report': {
                'city': city,
                'statistics': stats,
                'average_hmpi': avg_hmpi,
                'sample_count': len(city_data),
                'summary': summary
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/add-knowledge', methods=['POST'])
def add_knowledge():
    """Add documents to ChromaDB knowledge base"""
    try:
        data = request.json
        documents = data.get('documents', [])
        
        if not documents:
            return jsonify({
                'success': False,
                'error': 'No documents provided'
            }), 400
        
        ids = [f"doc_{i}_{datetime.now().timestamp()}" for i in range(len(documents))]
        
        collection.add(
            documents=documents,
            ids=ids
        )
        
        return jsonify({
            'success': True,
            'message': f'Added {len(documents)} documents to knowledge base'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)