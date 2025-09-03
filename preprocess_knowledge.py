#!/usr/bin/env python3
"""
Mental Health Knowledge Base Preprocessor

This script helps you create a comprehensive mental health knowledge base
by processing PDF documents and creating embeddings before runtime.
"""

import os
import sys
from pathlib import Path
from PyPDF2 import PdfReader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
import google.generativeai as genai
from dotenv import load_dotenv
import argparse
import json
from datetime import datetime

class MentalHealthKnowledgeProcessor:
    def __init__(self, output_dir="knowledge_base"):
        """Initialize the processor"""
        load_dotenv()
        
        # Configure Google AI
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            raise ValueError("Please set GOOGLE_API_KEY in your .env file")
        
        genai.configure(api_key=api_key)
        
        self.embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
        self.output_dir = output_dir
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", ". ", "! ", "? ", " ", ""]
        )
        
        # Ensure output directory exists
        Path(self.output_dir).mkdir(exist_ok=True)
        
        print("🤖 Mental Health Knowledge Processor initialized")
        print(f"📁 Output directory: {self.output_dir}")
    
    def process_pdf_file(self, pdf_path):
        """Extract text from a single PDF file"""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PdfReader(file)
                text = ""
                
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text() or ""
                    text += f"\n--- Page {page_num + 1} ---\n{page_text}"
                
                return text
        except Exception as e:
            print(f"❌ Error processing {pdf_path}: {e}")
            return ""
    
    def process_directory(self, pdf_directory):
        """Process all PDF files in a directory"""
        pdf_dir = Path(pdf_directory)
        
        if not pdf_dir.exists():
            raise FileNotFoundError(f"Directory not found: {pdf_directory}")
        
        pdf_files = list(pdf_dir.glob("*.pdf"))
        if not pdf_files:
            print(f"⚠️ No PDF files found in {pdf_directory}")
            return []
        
        all_chunks = []
        metadata = {
            "processed_at": datetime.now().isoformat(),
            "source_files": [],
            "total_chunks": 0
        }
        
        print(f"📚 Found {len(pdf_files)} PDF files to process")
        
        for pdf_file in pdf_files:
            print(f"📄 Processing: {pdf_file.name}")
            
            # Extract text
            text = self.process_pdf_file(pdf_file)
            
            if text.strip():
                # Split into chunks
                chunks = self.text_splitter.split_text(text)
                
                # Add source information to chunks
                for i, chunk in enumerate(chunks):
                    chunk_with_source = f"[Source: {pdf_file.name}]\n{chunk}"
                    all_chunks.append(chunk_with_source)
                
                metadata["source_files"].append({
                    "filename": pdf_file.name,
                    "chunks_count": len(chunks),
                    "file_size": pdf_file.stat().st_size
                })
                
                print(f"   ✅ Extracted {len(chunks)} chunks")
            else:
                print(f"   ⚠️ No text extracted from {pdf_file.name}")
        
        metadata["total_chunks"] = len(all_chunks)
        return all_chunks, metadata
    
    def add_sample_content(self):
        """Add comprehensive sample mental health content"""
        sample_content = [
            # Anxiety Disorders
            """[Source: Mental Health Guide - Anxiety]
            Anxiety Disorders: Comprehensive Overview
            
            Anxiety is a natural response to stress, but when it becomes excessive, persistent, and interferes with daily functioning, it may be classified as an anxiety disorder. Anxiety disorders are the most common mental health conditions, affecting millions of people worldwide.
            
            Types of Anxiety Disorders:
            1. Generalized Anxiety Disorder (GAD): Characterized by excessive, uncontrollable worry about various life events and activities
            2. Panic Disorder: Involves recurrent, unexpected panic attacks and persistent concern about having additional attacks
            3. Social Anxiety Disorder: Intense fear of social situations and being judged by others
            4. Specific Phobias: Irrational fear of specific objects or situations
            5. Agoraphobia: Fear of places or situations where escape might be difficult
            
            Physical Symptoms: Racing heart, sweating, trembling, shortness of breath, chest pain, nausea, dizziness, hot or cold flashes
            Emotional Symptoms: Excessive worry, restlessness, irritability, difficulty concentrating, fear of losing control
            Behavioral Symptoms: Avoidance of triggers, safety behaviors, procrastination, social withdrawal""",
            
            """[Source: Mental Health Guide - Anxiety Coping]
            Evidence-Based Coping Strategies for Anxiety
            
            Immediate Anxiety Relief Techniques:
            1. Deep Breathing (4-7-8 technique): Inhale for 4 counts, hold for 7, exhale for 8
            2. Progressive Muscle Relaxation: Systematically tense and release muscle groups
            3. Grounding Techniques (5-4-3-2-1): Name 5 things you see, 4 you can touch, 3 you hear, 2 you smell, 1 you taste
            4. Mindful Awareness: Focus on present moment without judgment
            
            Long-term Management Strategies:
            - Regular aerobic exercise (30 minutes, 3-4 times per week)
            - Consistent sleep schedule (7-9 hours per night)
            - Limiting caffeine and alcohol consumption
            - Practicing yoga or tai chi
            - Maintaining social connections and support systems
            - Cognitive restructuring: challenging anxious thoughts with evidence
            - Exposure therapy: gradual, controlled exposure to feared situations""",
            
            # Depression
            """[Source: Mental Health Guide - Depression]
            Understanding Depression: Signs, Symptoms, and Types
            
            Depression is a serious mental health condition that affects how you feel, think, and handle daily activities. It's more than just feeling sad or going through a rough patch—it's a persistent condition that requires understanding and treatment.
            
            Major Symptoms of Depression (lasting 2+ weeks):
            - Persistent sad, anxious, or empty mood
            - Loss of interest or pleasure in activities once enjoyed
            - Significant weight loss or gain, or changes in appetite
            - Insomnia or excessive sleeping
            - Physical restlessness or sluggishness
            - Fatigue or loss of energy
            - Feelings of worthlessness or excessive guilt
            - Difficulty concentrating or making decisions
            - Thoughts of death or suicide
            
            Types of Depression:
            - Major Depressive Disorder: Most severe form with persistent symptoms
            - Persistent Depressive Disorder: Chronic, long-lasting depression
            - Seasonal Affective Disorder: Depression related to seasonal changes
            - Postpartum Depression: Occurs after childbirth
            - Bipolar Disorder: Alternating periods of depression and mania""",
            
            """[Source: Mental Health Guide - Depression Management]
            Depression Recovery and Management Strategies
            
            Daily Structure and Routine:
            - Establish consistent wake and sleep times
            - Create a daily schedule with achievable goals
            - Include pleasant activities, even if motivation is low
            - Break large tasks into smaller, manageable steps
            
            Physical Wellness:
            - Regular exercise: Even 20-30 minutes of walking can help
            - Nutritious eating: Focus on whole foods, limit processed foods
            - Sunlight exposure: Spend time outdoors daily
            - Limit alcohol and avoid recreational drugs
            
            Emotional Support:
            - Maintain connections with supportive friends and family
            - Join support groups (in-person or online)
            - Practice self-compassion and patience with recovery process
            - Keep a mood journal to track patterns and triggers
            
            Professional Treatment Options:
            - Psychotherapy (CBT, DBT, IPT)
            - Medication (antidepressants, when recommended)
            - Light therapy (for seasonal depression)
            - Electroconvulsive therapy (for severe cases)""",
            
            # Stress Management
            """[Source: Mental Health Guide - Stress Management]
            Comprehensive Stress Management and Resilience Building
            
            Understanding Stress:
            Stress is the body's natural response to challenges or demands. While some stress can be motivating, chronic stress can negatively impact physical and mental health.
            
            Signs of Chronic Stress:
            Physical: Headaches, muscle tension, fatigue, sleep problems, stomach issues
            Emotional: Anxiety, restlessness, irritability, depression, mood swings
            Cognitive: Racing thoughts, forgetfulness, difficulty concentrating, poor judgment
            Behavioral: Changes in appetite, procrastination, social withdrawal, nervous habits
            
            Stress Management Techniques:
            1. Time Management: Prioritize tasks, set realistic goals, learn to say no
            2. Relaxation Techniques: Meditation, deep breathing, yoga, tai chi
            3. Physical Activity: Regular exercise reduces stress hormones
            4. Social Support: Maintain relationships, share feelings with trusted individuals
            5. Healthy Lifestyle: Balanced diet, adequate sleep, limit stimulants
            6. Mindfulness: Practice present-moment awareness
            7. Problem-Solving: Address stressors directly when possible
            8. Boundaries: Set limits on work, commitments, and toxic relationships""",
            
            # Self-Care and Wellness
            """[Source: Mental Health Guide - Self-Care]
            Holistic Self-Care for Mental Health and Wellbeing
            
            The Four Dimensions of Self-Care:
            
            Physical Self-Care:
            - Regular medical and dental checkups
            - Adequate sleep (7-9 hours for most adults)
            - Nutritious, balanced meals
            - Regular physical activity
            - Limiting alcohol and avoiding drugs
            - Relaxation and rest time
            - Enjoying nature and fresh air
            
            Emotional Self-Care:
            - Acknowledging and expressing feelings
            - Setting healthy boundaries
            - Practicing self-compassion
            - Engaging in therapy or counseling
            - Keeping a gratitude journal
            - Allowing yourself to cry or feel emotions
            - Celebrating achievements and progress
            
            Mental/Intellectual Self-Care:
            - Learning new skills or hobbies
            - Reading books or articles of interest
            - Engaging in creative activities
            - Practicing mindfulness or meditation
            - Limiting news and social media consumption
            - Challenging yourself intellectually
            - Taking breaks from decision-making
            
            Social Self-Care:
            - Maintaining supportive relationships
            - Setting boundaries with difficult people
            - Asking for help when needed
            - Participating in community or group activities
            - Spending quality time with loved ones
            - Contributing to causes you care about""",
            
            # Crisis Resources and Professional Help
            """[Source: Mental Health Guide - Crisis Resources]
            Mental Health Crisis Resources and When to Seek Help
            
            Immediate Crisis Resources:
            - National Suicide Prevention Lifeline: 988 (US)
            - Crisis Text Line: Text HOME to 741741
            - Emergency Services: Call 911 for immediate danger
            - National Alliance on Mental Illness (NAMI): 1-800-950-NAMI
            
            International Crisis Resources:
            - International Association for Suicide Prevention: https://www.iasp.info/resources/Crisis_Centres/
            - Befrienders Worldwide: https://www.befrienders.org
            
            When to Seek Professional Help:
            - Persistent symptoms lasting more than 2 weeks
            - Symptoms interfering with daily life, work, or relationships
            - Thoughts of self-harm or suicide
            - Substance abuse as coping mechanism
            - Inability to cope with daily stressors
            - Significant changes in sleep, appetite, or energy
            - Social withdrawal and isolation
            
            Types of Mental Health Professionals:
            - Psychiatrists: Medical doctors who can prescribe medication
            - Psychologists: Provide therapy and psychological testing
            - Licensed Clinical Social Workers: Provide therapy and case management
            - Licensed Professional Counselors: Provide various types of therapy
            - Marriage and Family Therapists: Specialize in relationship issues
            
            Therapy Approaches:
            - Cognitive Behavioral Therapy (CBT): Focus on thought patterns and behaviors
            - Dialectical Behavior Therapy (DBT): Skills for emotional regulation
            - Acceptance and Commitment Therapy (ACT): Mindfulness-based approach
            - Eye Movement Desensitization and Reprocessing (EMDR): For trauma
            - Group Therapy: Peer support and shared experiences""",
            
            # Mindfulness and Meditation
            """[Source: Mental Health Guide - Mindfulness]
            Mindfulness and Meditation for Mental Health
            
            What is Mindfulness?
            Mindfulness is the practice of purposeful, non-judgmental awareness of the present moment. It involves observing thoughts, feelings, and sensations without trying to change them.
            
            Benefits of Mindfulness Practice:
            - Reduced anxiety and depression symptoms
            - Improved emotional regulation
            - Enhanced focus and concentration
            - Better sleep quality
            - Increased self-awareness
            - Reduced rumination and worry
            - Improved relationships and communication
            
            Basic Mindfulness Techniques:
            1. Breath Awareness: Focus attention on natural breathing patterns
            2. Body Scan: Systematically notice sensations throughout the body
            3. Mindful Walking: Pay attention to each step and surrounding environment
            4. Loving-Kindness Meditation: Send compassionate thoughts to self and others
            5. Mindful Eating: Fully experience taste, texture, and sensation of food
            
            Getting Started with Meditation:
            - Start with 5-10 minutes daily
            - Find a quiet, comfortable space
            - Use guided meditations for beginners
            - Be patient and non-judgmental with yourself
            - Consistency is more important than duration
            - Consider meditation apps or classes for support""",
        ]
        
        return sample_content
    
    def create_knowledge_base(self, pdf_directory=None, include_samples=True):
        """Create the complete knowledge base"""
        all_chunks = []
        
        # Add sample content first
        if include_samples:
            print("📋 Adding comprehensive sample mental health content...")
            sample_chunks = self.add_sample_content()
            all_chunks.extend(sample_chunks)
            print(f"   ✅ Added {len(sample_chunks)} sample content chunks")
        
        # Process PDF directory if provided
        if pdf_directory:
            print(f"📁 Processing PDF directory: {pdf_directory}")
            pdf_chunks, metadata = self.process_directory(pdf_directory)
            all_chunks.extend(pdf_chunks)
            
            # Save metadata
            with open(Path(self.output_dir) / "metadata.json", "w") as f:
                json.dump(metadata, f, indent=2)
        
        if not all_chunks:
            print("⚠️ No content to process!")
            return
        
        print(f"🔄 Creating embeddings for {len(all_chunks)} chunks...")
        
        try:
            # Create vector store
            vector_store = FAISS.from_texts(all_chunks, embedding=self.embeddings)
            
            # Save vector store
            vector_store.save_local(self.output_dir)
            
            # Save chunk information
            chunk_info = {
                "total_chunks": len(all_chunks),
                "created_at": datetime.now().isoformat(),
                "embedding_model": "models/embedding-001",
                "chunk_size": 1000,
                "chunk_overlap": 200,
                "includes_samples": include_samples,
                "pdf_directory": pdf_directory
            }
            
            with open(Path(self.output_dir) / "chunk_info.json", "w") as f:
                json.dump(chunk_info, f, indent=2)
            
            print(f"✅ Knowledge base created successfully!")
            print(f"📊 Total chunks: {len(all_chunks)}")
            print(f"💾 Saved to: {self.output_dir}")
            
        except Exception as e:
            print(f"❌ Error creating knowledge base: {e}")
            raise
    
    def test_knowledge_base(self, test_queries=None):
        """Test the created knowledge base with sample queries"""
        if not Path(self.output_dir).exists():
            print("❌ Knowledge base not found. Please create it first.")
            return
        
        try:
            # Load the vector store
            vector_store = FAISS.load_local(
                self.output_dir, 
                self.embeddings, 
                allow_dangerous_deserialization=True
            )
            
            default_queries = [
                "How can I manage anxiety?",
                "What are symptoms of depression?",
                "Stress management techniques",
                "When should I seek professional help?",
                "Self-care practices for mental health"
            ]
            
            queries = test_queries or default_queries
            
            print("🧪 Testing knowledge base with sample queries:")
            print("=" * 50)
            
            for query in queries:
                print(f"\n❓ Query: {query}")
                results = vector_store.similarity_search(query, k=2)
                
                for i, doc in enumerate(results[:2], 1):
                    content = doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content
                    print(f"   📄 Result {i}: {content}")
                
                print("-" * 30)
            
            print("\n✅ Knowledge base test completed!")
            
        except Exception as e:
            print(f"❌ Error testing knowledge base: {e}")

def main():
    parser = argparse.ArgumentParser(description="Mental Health Knowledge Base Preprocessor")
    parser.add_argument("--pdf-dir", type=str, help="Directory containing PDF files to process")
    parser.add_argument("--output", type=str, default="knowledge_base", help="Output directory for knowledge base")
    parser.add_argument("--no-samples", action="store_true", help="Don't include sample content")
    parser.add_argument("--test", action="store_true", help="Test the knowledge base after creation")
    parser.add_argument("--test-only", action="store_true", help="Only test existing knowledge base")
    
    args = parser.parse_args()
    
    try:
        processor = MentalHealthKnowledgeProcessor(output_dir=args.output)
        
        if args.test_only:
            processor.test_knowledge_base()
            return
        
        # Create knowledge base
        processor.create_knowledge_base(
            pdf_directory=args.pdf_dir,
            include_samples=not args.no_samples
        )
        
        # Test if requested
        if args.test:
            print("\n" + "="*50)
            processor.test_knowledge_base()
            
    except KeyboardInterrupt:
        print("\n⚠️ Process interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    # Example usage information
    if len(sys.argv) == 1:
        print("""
🤖 Mental Health Knowledge Base Preprocessor

This script helps you create a comprehensive mental health knowledge base
by processing PDF documents and creating embeddings before runtime.

Usage Examples:
    # Create knowledge base with samples only
    python preprocess_knowledge.py
    
    # Add PDFs from a directory
    python preprocess_knowledge.py --pdf-dir /path/to/mental/health/pdfs
    
    # Create without sample content
    python preprocess_knowledge.py --pdf-dir /path/to/pdfs --no-samples
    
    # Test the knowledge base
    python preprocess_knowledge.py --test
    
    # Only test existing knowledge base
    python preprocess_knowledge.py --test-only

Requirements:
    - Set GOOGLE_API_KEY in your .env file
    - Install required packages: pip install PyPDF2 langchain langchain-google-genai python-dotenv faiss-cpu

The script will create a 'knowledge_base' directory with:
    - FAISS vector store files
    - metadata.json (processing information)
    - chunk_info.json (chunk statistics)

After running this script, your Flask app will automatically load the
pre-processed knowledge base for faster response times!
        """)
        sys.exit(0)
    
    main()