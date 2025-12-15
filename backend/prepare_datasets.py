"""
Dataset Preparation Script for HMPI RAG Chatbot

This script helps prepare various data formats for training the RAG chatbot.
"""

import json
import pandas as pd
from pathlib import Path
from typing import List, Dict
import PyPDF2
from datetime import datetime

class DatasetPreparation:
    """Prepare datasets for RAG chatbot training"""
    
    def __init__(self, output_dir: str = "training_data"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def extract_pdf_text(self, pdf_path: str) -> Dict:
        """Extract text from PDF research papers"""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text()
                
                return {
                    "source": Path(pdf_path).name,
                    "content": text,
                    "page_count": len(pdf_reader.pages),
                    "extracted_date": datetime.now().isoformat()
                }
        except Exception as e:
            print(f"Error extracting PDF {pdf_path}: {e}")
            return None
    
    def create_qa_dataset(self, qa_pairs: List[Dict], output_file: str = "qa_dataset.json"):
        """
        Create Q&A dataset for fine-tuning
        
        Args:
            qa_pairs: List of dicts with 'question', 'answer', 'category', 'keywords'
        """
        dataset = {
            "metadata": {
                "created_date": datetime.now().isoformat(),
                "total_pairs": len(qa_pairs),
                "categories": list(set(qa['category'] for qa in qa_pairs))
            },
            "qa_pairs": qa_pairs
        }
        
        output_path = self.output_dir / output_file
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(dataset, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Q&A dataset saved: {output_path}")
        return output_path
    
    def create_conversational_dataset(
        self,
        conversations: List[List[Dict]],
        output_file: str = "conversations.jsonl"
    ):
        """
        Create conversational dataset in JSONL format for fine-tuning
        
        Args:
            conversations: List of conversation threads
                Each thread is a list of messages with 'role' and 'content'
        """
        output_path = self.output_dir / output_file
        
        with open(output_path, 'w', encoding='utf-8') as f:
            for conversation in conversations:
                # Add system message
                messages = [
                    {
                        "role": "system",
                        "content": "You are an expert on Heavy Metal Pollution Index (HMPI) and groundwater contamination. Provide accurate, evidence-based information."
                    }
                ]
                messages.extend(conversation)
                
                # Write as JSONL
                f.write(json.dumps({"messages": messages}, ensure_ascii=False) + '\n')
        
        print(f"✅ Conversational dataset saved: {output_path}")
        return output_path
    
    def create_knowledge_base(
        self,
        documents: List[Dict],
        output_file: str = "knowledge_base.json"
    ):
        """
        Create knowledge base for RAG
        
        Args:
            documents: List of dicts with 'title', 'content', 'category', 'metadata'
        """
        knowledge_base = {
            "metadata": {
                "created_date": datetime.now().isoformat(),
                "total_documents": len(documents),
                "categories": list(set(doc['category'] for doc in documents))
            },
            "documents": documents
        }
        
        output_path = self.output_dir / output_file
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(knowledge_base, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Knowledge base saved: {output_path}")
        return output_path
    
    def create_standards_database(self, output_file: str = "metal_standards.csv"):
        """Create heavy metal standards database"""
        standards_data = {
            'metal': ['Arsenic', 'Cadmium', 'Lead', 'Chromium', 'Mercury', 
                     'Copper', 'Nickel', 'Zinc', 'Iron', 'Manganese'],
            'who_standard_ugl': [10, 3, 10, 50, 6, 2000, 70, 3000, 300, 400],
            'bis_standard_ugl': [10, 3, 10, 50, 6, 2000, 70, 3000, 300, 400],
            'health_effects': [
                'Skin lesions, cancer, cardiovascular disease',
                'Kidney damage, bone disease, cancer',
                'Neurological damage, hypertension',
                'Cancer, skin irritation, respiratory problems',
                'Nervous system damage, kidney damage',
                'Gastrointestinal distress, liver damage',
                'Allergic reactions, respiratory issues',
                'Nausea, vomiting, immune problems',
                'Gastrointestinal issues, organ damage',
                'Neurological problems'
            ],
            'primary_sources': [
                'Geological sources, industrial discharge',
                'Industrial effluents, batteries, mining',
                'Old plumbing, industrial discharge',
                'Tanning, electroplating, textiles',
                'Industrial discharge, mining',
                'Plumbing, industrial processes',
                'Industrial discharge, natural deposits',
                'Industrial discharge, natural deposits',
                'Natural deposits, corrosion',
                'Natural deposits, industrial discharge'
            ],
            'treatment_methods': [
                'RO, ion exchange, activated alumina',
                'RO, ion exchange',
                'RO, ion exchange, activated carbon',
                'Chemical reduction, RO, activated carbon',
                'Activated carbon, RO',
                'RO, activated carbon',
                'RO, ion exchange',
                'RO, activated carbon',
                'Aeration, filtration',
                'Oxidation, filtration'
            ]
        }
        
        df = pd.DataFrame(standards_data)
        output_path = self.output_dir / output_file
        df.to_csv(output_path, index=False)
        
        print(f"✅ Standards database saved: {output_path}")
        return output_path
    
    def create_sample_location_data(
        self,
        num_samples: int = 100,
        output_file: str = "sample_location_data.csv"
    ):
        """Create sample location-based data"""
        import random
        
        cities = ['Delhi', 'Mumbai', 'Kolkata', 'Chennai', 'Bangalore', 
                 'Hyderabad', 'Pune', 'Ahmedabad', 'Jaipur', 'Lucknow']
        
        data = []
        for i in range(num_samples):
            city = random.choice(cities)
            data.append({
                'sample_id': f'HMPI-{i+1:04d}',
                'location_name': city,
                'latitude': round(random.uniform(8.0, 35.0), 4),
                'longitude': round(random.uniform(68.0, 97.0), 4),
                'sample_date': f'2024-{random.randint(1,12):02d}-{random.randint(1,28):02d}',
                'arsenic': round(random.uniform(2, 25), 2),
                'cadmium': round(random.uniform(0.5, 5), 2),
                'lead': round(random.uniform(3, 20), 2),
                'chromium': round(random.uniform(20, 80), 2),
                'mercury': round(random.uniform(1, 10), 2),
                'copper': round(random.uniform(500, 2500), 2),
                'nickel': round(random.uniform(30, 100), 2),
                'zinc': round(random.uniform(1000, 4000), 2),
                'iron': round(random.uniform(100, 500), 2),
                'manganese': round(random.uniform(150, 600), 2),
                'ph': round(random.uniform(6.5, 8.5), 2),
                'tds': random.randint(300, 2000)
            })
        
        df = pd.DataFrame(data)
        output_path = self.output_dir / output_file
        df.to_csv(output_path, index=False)
        
        print(f"✅ Sample location data saved: {output_path}")
        return output_path


# Example usage
if __name__ == "__main__":
    prep = DatasetPreparation()
    
    # 1. Create Q&A dataset
    qa_pairs = [
        {
            "question": "What is HMPI?",
            "answer": "Heavy Metal Pollution Index (HMPI) is a comprehensive method for assessing groundwater quality with respect to heavy metal contamination.",
            "category": "methodology",
            "keywords": ["HMPI", "definition"]
        },
        {
            "question": "What is the WHO standard for arsenic?",
            "answer": "The WHO guideline value for arsenic in drinking water is 10 µg/L.",
            "category": "standards",
            "keywords": ["arsenic", "WHO", "standard"]
        }
    ]
    prep.create_qa_dataset(qa_pairs)
    
    # 2. Create conversational dataset
    conversations = [
        [
            {"role": "user", "content": "What is HMPI?"},
            {"role": "assistant", "content": "HMPI stands for Heavy Metal Pollution Index..."}
        ],
        [
            {"role": "user", "content": "Is arsenic dangerous?"},
            {"role": "assistant", "content": "Yes, arsenic is highly dangerous..."}
        ]
    ]
    prep.create_conversational_dataset(conversations)
    
    # 3. Create knowledge base
    documents = [
        {
            "title": "HMPI Methodology",
            "content": "Heavy Metal Pollution Index is calculated using...",
            "category": "methodology",
            "metadata": {"source": "Research Paper", "year": 2023}
        }
    ]
    prep.create_knowledge_base(documents)
    
    # 4. Create standards database
    prep.create_standards_database()
    
    # 5. Create sample location data
    prep.create_sample_location_data(num_samples=100)
    
    print("\n✅ All datasets created successfully!")
