from flask import Flask, render_template, request, jsonify, session
import os
import json
from datetime import datetime
from PyPDF2 import PdfReader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
import google.generativeai as genai
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains.question_answering import load_qa_chain
from langchain.prompts import PromptTemplate
from dotenv import load_dotenv
import uuid

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Load environment variables
load_dotenv()
genai.configure(api_key=os.getenv('GOOGLE_API_KEY'))

class PreprocessedVectorStore:
    """Handles pre-processed mental health knowledge base"""
    def __init__(self, knowledge_base_path="knowledge_base", embedding_model="models/embedding-001"):
        self.knowledge_base_path = knowledge_base_path
        self.embeddings = GoogleGenerativeAIEmbeddings(model=embedding_model)
        self.vector_store = None
        self._load_or_create_knowledge_base()
    
    def _load_or_create_knowledge_base(self):
        """Load existing knowledge base or create from sample data"""
        try:
            if os.path.exists(self.knowledge_base_path):
                self.vector_store = FAISS.load_local(
                    self.knowledge_base_path, 
                    self.embeddings, 
                    allow_dangerous_deserialization=True
                )
                print("✅ Loaded existing mental health knowledge base")
            else:
                print("📚 Creating new mental health knowledge base...")
                self._create_sample_knowledge_base()
        except Exception as e:
            print(f"⚠️ Error loading knowledge base: {e}")
            self._create_sample_knowledge_base()
    
    def _create_sample_knowledge_base(self):
        """Create a sample mental health knowledge base"""
        sample_mental_health_content = [
            # Anxiety Information
            """Anxiety Disorders Overview:
            Anxiety is a normal stress response, but when it becomes excessive and interferes with daily life, it may be an anxiety disorder. 
            Common symptoms include persistent worry, restlessness, fatigue, difficulty concentrating, irritability, muscle tension, and sleep problems.
            Types include Generalized Anxiety Disorder (GAD), Panic Disorder, Social Anxiety Disorder, and specific phobias.""",
            
            """Coping Strategies for Anxiety:
            1. Deep breathing exercises: Practice 4-7-8 breathing technique
            2. Progressive muscle relaxation: Tense and release muscle groups systematically
            3. Mindfulness meditation: Focus on present moment awareness
            4. Regular exercise: Physical activity reduces stress hormones
            5. Limit caffeine and alcohol consumption
            6. Maintain a regular sleep schedule
            7. Challenge negative thought patterns with cognitive restructuring""",
            
            # Depression Information
            """Depression Overview:
            Depression is a mood disorder characterized by persistent feelings of sadness, hopelessness, and loss of interest in activities.
            Symptoms include: persistent sad mood, loss of interest or pleasure, significant weight changes, sleep disturbances, 
            fatigue, feelings of worthlessness or guilt, difficulty concentrating, and thoughts of death or suicide.
            Major Depressive Disorder affects millions worldwide and is highly treatable.""",
            
            """Depression Management Strategies:
            1. Maintain a daily routine and structure
            2. Engage in regular physical activity, even light exercise
            3. Practice good sleep hygiene
            4. Connect with supportive friends and family
            5. Engage in activities you previously enjoyed
            6. Practice mindfulness and meditation
            7. Consider journaling to express thoughts and feelings
            8. Seek professional help when symptoms persist""",
            
            # Stress Management
            """Stress Management Techniques:
            Effective stress management involves both immediate coping strategies and long-term lifestyle changes.
            Immediate techniques: Deep breathing, grounding exercises (5-4-3-2-1 technique), progressive muscle relaxation.
            Long-term strategies: Regular exercise, healthy diet, adequate sleep, time management, social support, 
            boundary setting, and relaxation practices like yoga or meditation.""",
            
            # Self-Care Practices
            """Self-Care for Mental Health:
            Self-care is essential for maintaining good mental health. It includes:
            Physical self-care: Regular exercise, nutritious eating, adequate sleep, medical check-ups
            Emotional self-care: Expressing feelings, setting boundaries, practicing self-compassion
            Mental self-care: Learning new skills, reading, engaging in creative activities
            Social self-care: Maintaining relationships, asking for help when needed
            Spiritual self-care: Meditation, spending time in nature, practicing gratitude""",
            
            # Crisis Resources
            """Mental Health Crisis Resources:
            If you're experiencing thoughts of self-harm or suicide:
            - National Suicide Prevention Lifeline: 988 (US)
            - Crisis Text Line: Text HOME to 741741
            - International Association for Suicide Prevention: https://www.iasp.info/resources/Crisis_Centres/
            Remember: You are not alone, help is available, and things can get better.
            For non-emergency support: Contact your healthcare provider, local mental health services, or trusted friends/family.""",
            
            # Therapy Information
            """Types of Mental Health Therapy:
            Cognitive Behavioral Therapy (CBT): Focuses on identifying and changing negative thought patterns and behaviors
            Dialectical Behavior Therapy (DBT): Teaches skills for emotional regulation and distress tolerance
            Acceptance and Commitment Therapy (ACT): Emphasizes accepting difficult thoughts and feelings while committing to value-based actions
            Interpersonal Therapy: Focuses on improving relationships and social functioning
            EMDR: Effective for trauma processing
            Group therapy and support groups can also provide valuable peer support."""
        ]
        
        try:
            # Create vector store from sample content
            self.vector_store = FAISS.from_texts(
                sample_mental_health_content, 
                embedding=self.embeddings
            )
            self.vector_store.save_local(self.knowledge_base_path)
            print("✅ Created sample mental health knowledge base")
        except Exception as e:
            print(f"❌ Error creating knowledge base: {e}")
    
    def add_pdf_content(self, pdf_files):
        """Add new PDF content to existing knowledge base"""
        text_chunks = self._process_pdfs(pdf_files)
        if text_chunks:
            new_vector_store = FAISS.from_texts(text_chunks, embedding=self.embeddings)
            if self.vector_store:
                self.vector_store.merge_from(new_vector_store)
            else:
                self.vector_store = new_vector_store
            self.vector_store.save_local(self.knowledge_base_path)
            return len(text_chunks)
        return 0
    
    def _process_pdfs(self, pdf_files):
        """Extract and chunk text from PDF files"""
        text = ""
        for pdf in pdf_files:
            try:
                pdf_reader = PdfReader(pdf)
                for page in pdf_reader.pages:
                    text += page.extract_text() or ""
            except Exception as e:
                print(f"Error processing PDF: {e}")
        
        if text:
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000, 
                chunk_overlap=200
            )
            return text_splitter.split_text(text)
        return []
    
    def search(self, query, k=4):
        """Search for relevant documents"""
        if self.vector_store:
            return self.vector_store.similarity_search(query, k=k)
        return []

class ConversationManager:
    """Manages conversation history and context"""
    def __init__(self):
        self.conversations = {}
    
    def get_or_create_session(self, session_id):
        """Get existing conversation or create new one"""
        if session_id not in self.conversations:
            self.conversations[session_id] = {
                'history': [],
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat()
            }
        return self.conversations[session_id]
    
    def add_exchange(self, session_id, question, answer):
        """Add question-answer exchange to conversation history"""
        conversation = self.get_or_create_session(session_id)
        conversation['history'].append({
            'question': question,
            'answer': answer,
            'timestamp': datetime.now().isoformat()
        })
        conversation['updated_at'] = datetime.now().isoformat()
        
        # Keep only last 10 exchanges to manage memory
        if len(conversation['history']) > 10:
            conversation['history'] = conversation['history'][-10:]
    
    def get_history_context(self, session_id, max_exchanges=5):
        """Get formatted conversation history for context"""
        conversation = self.get_or_create_session(session_id)
        history = conversation['history'][-max_exchanges:]
        
        if not history:
            return "No previous conversation."
        
        context = []
        for exchange in history:
            context.append(f"Previous Q: {exchange['question']}")
            context.append(f"Previous A: {exchange['answer'][:200]}...")
        
        return "\n".join(context)

class EnhancedChatBot:
    """Enhanced chatbot with better prompting and increased output tokens"""
    def __init__(self, model_name="gemini-1.5-flash", temperature=0.7):
        # Configure model with increased max output tokens
        generation_config = {
            'temperature': temperature,
            'max_output_tokens': 2048,  # Increased from default
            'top_p': 0.8,
            'top_k': 40
        }
        
        self.model = ChatGoogleGenerativeAI(
            model=model_name,
            generation_config=generation_config
        )
        self.chain = self._create_chain()
    
    def _create_chain(self):
        """Create QA chain with enhanced mental health prompt"""
        prompt_template = """You are MindfulBot, a compassionate and knowledgeable mental health support assistant. Your role is to provide helpful, empathetic, and evidence-based information while maintaining appropriate boundaries.

GUIDELINES:
- Provide supportive, non-judgmental responses
- Offer practical coping strategies and resources
- Acknowledge the person's feelings and experiences
- Encourage professional help when appropriate
- Never provide medical diagnoses or replace professional therapy
- If discussing crisis situations, always provide crisis resources
- Keep responses comprehensive but accessible

CONTEXT FROM KNOWLEDGE BASE:
{context}

RECENT CONVERSATION HISTORY:
{history}

CURRENT QUESTION: {question}

Please provide a thorough, compassionate response that addresses the question while considering the conversation history. Include practical suggestions when relevant, and remember to validate the person's experience.

RESPONSE:"""

        prompt = PromptTemplate(
            template=prompt_template, 
            input_variables=['context', 'history', 'question']
        )
        return load_qa_chain(self.model, chain_type="stuff", prompt=prompt)
    
    def get_response(self, question, vector_store, conversation_history):
        """Generate response using enhanced context"""
        try:
            # Get relevant documents from knowledge base
            docs = vector_store.search(question)
            
            # Get conversation context
            history_context = conversation_history
            
            # Generate response
            response = self.chain(
                {
                    "input_documents": docs, 
                    "question": question, 
                    "history": history_context
                },
                return_only_outputs=True
            )
            
            return response["output_text"]
        except Exception as e:
            return f"I apologize, but I'm having trouble processing your question right now. Please try again or consider reaching out to a mental health professional for support. Error: {str(e)}"

# Initialize components
vector_store = PreprocessedVectorStore()
conversation_manager = ConversationManager()
chatbot = EnhancedChatBot()

@app.route('/')
def index():
    # Create session ID if doesn't exist
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_documents():
    """Upload additional PDF documents to enhance knowledge base"""
    if 'files' not in request.files:
        return jsonify({'error': 'No files uploaded'}), 400

    files = request.files.getlist('files')
    if not files or all(f.filename == '' for f in files):
        return jsonify({'error': 'No files selected'}), 400

    try:
        chunks_added = vector_store.add_pdf_content(files)
        return jsonify({
            'message': f'Successfully processed and added {chunks_added} chunks from your documents to the knowledge base. You can now ask questions!'
        })
    except Exception as e:
        return jsonify({'error': f'Error processing documents: {str(e)}'}), 500

@app.route('/ask', methods=['POST'])
def ask_question():
    """Process user question and return response"""
    data = request.get_json()
    question = data.get('question', '').strip()

    if not question:
        return jsonify({'error': 'Please provide a question'}), 400

    try:
        session_id = session.get('session_id')
        
        # Get conversation history context
        history_context = conversation_manager.get_history_context(session_id)
        
        # Generate response
        answer = chatbot.get_response(question, vector_store, history_context)
        
        # Add to conversation history
        conversation_manager.add_exchange(session_id, question, answer)
        
        # Get updated history for frontend
        conversation = conversation_manager.get_or_create_session(session_id)
        
        return jsonify({
            'answer': answer,
            'session_id': session_id,
            'conversation_length': len(conversation['history'])
        })
        
    except Exception as e:
        return jsonify({'error': f'Error processing question: {str(e)}'}), 500

@app.route('/history', methods=['GET'])
def get_conversation_history():
    """Get conversation history for current session"""
    session_id = session.get('session_id')
    if not session_id:
        return jsonify({'history': []})
    
    conversation = conversation_manager.get_or_create_session(session_id)
    return jsonify({'history': conversation['history']})

@app.route('/clear-history', methods=['POST'])
def clear_history():
    """Clear conversation history for current session"""
    session_id = session.get('session_id')
    if session_id and session_id in conversation_manager.conversations:
        conversation_manager.conversations[session_id]['history'] = []
    
    return jsonify({'message': 'Conversation history cleared'})

@app.route('/new-session', methods=['POST'])
def new_session():
    """Start a new conversation session"""
    session['session_id'] = str(uuid.uuid4())
    return jsonify({'message': 'New session started', 'session_id': session['session_id']})

if __name__ == '__main__':
    print("🤖 Starting Enhanced Mental Health Support Chatbot...")
    print("📚 Knowledge base loaded and ready!")
    app.run(debug=True, port=5000)