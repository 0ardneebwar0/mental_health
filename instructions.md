Enhanced Mental Health Chatbot Setup Guide
🚀 Quick Start
1. Install Dependencies
Create a requirements.txt file:
txtflask==3.0.0
PyPDF2==3.0.1
langchain==0.1.0
langchain-google-genai==0.0.6
langchain-community==0.0.13
google-generativeai==0.3.2
faiss-cpu==1.7.4
python-dotenv==1.0.0
numpy==1.24.3
Install the packages:
bashpip install -r requirements.txt

2. Environment Setup
Create a .env file in your project root:
envGOOGLE_API_KEY=your_google_api_key_here
FLASK_SECRET_KEY=your_secret_key_here
To get your Google API Key:

Go to Google AI Studio
Create a new API key
Copy and paste it into your .env file

3. Create Mental Health Knowledge Base
Option A: Use Sample Content Only (Fastest Start)
bashpython preprocess_knowledge.py
Option B: Add Your Own PDFs
bash# Create a directory for your mental health PDFs
mkdir mental_health_pdfs

# Add your PDF files to this directory
# Then run:
python preprocess_knowledge.py --pdf-dir mental_health_pdfs
Option C: Test Existing Knowledge Base
bashpython preprocess_knowledge.py --test-only
4. Run the Application
bashpython app.py
Visit http://localhost:5000 in your browser!
📁 Project Structure
mental-health-chatbot/
├── app.py                    # Enhanced Flask application
├── preprocess_knowledge.py   # Knowledge base preprocessing script
├── templates/
│   └── index.html           # Enhanced frontend
├── knowledge_base/          # Pre-processed embeddings (created by script)
│   ├── index.faiss
│   ├── index.pkl
│   ├── metadata.json
│   └── chunk_info.json
├── mental_health_pdfs/      # Your PDF documents (optional)
├── .env                     # Environment variables
└── requirements.txt         # Dependencies
🎯 Key Features
Enhanced Backend Features:

Pre-processed Knowledge Base: Faster response times with pre-created embeddings
Comprehensive Sample Content: Built-in mental health information covering anxiety, depression, stress management, self-care, and crisis resources
Session Management: Proper conversation history tracking across sessions
Increased Token Limits: Enhanced output capacity (2048 tokens) for more detailed responses
Better Error Handling: Graceful error management and user feedback
Professional Prompting: Enhanced prompts for more empathetic and comprehensive responses

Enhanced Frontend Features:

Modern Mental Health Design: Calming colors and professional layout specifically designed for mental health support
Responsive Interface: Works seamlessly on desktop, tablet, and mobile devices
Quick Topic Buttons: Easy access to common mental health topics
Conversation Management: Clear history, start new sessions, download conversations
Real-time Typing Indicators: Visual feedback during bot responses
Crisis Resources: Prominent display of emergency support contacts
Smooth Animations: Engaging micro-interactions and transitions

📚 Sample Mental Health Topics Covered
The pre-built knowledge base includes comprehensive information on:
🧠 Anxiety Disorders

Types of anxiety disorders (GAD, panic disorder, social anxiety, phobias)
Symptoms recognition
Coping strategies (breathing techniques, grounding exercises)
Long-term management approaches

😔 Depression

Major depression symptoms and types
Daily management strategies
Self-care techniques
Treatment options overview

😤 Stress Management

Understanding chronic stress
Time management techniques
Relaxation methods
Building resilience

💚 Self-Care & Wellness

Physical, emotional, mental, and social self-care
Mindfulness and meditation practices
Healthy lifestyle habits
Boundary setting

🆘 Crisis Resources

Emergency contacts and hotlines
When to seek professional help
Types of mental health professionals
Therapy approaches overview

🔧 Customization Options
Adding Your Own Content

Place PDF files in a directory
Run: python preprocess_knowledge.py --pdf-dir your_directory
Restart the Flask app

Modifying the Knowledge Base

Edit the sample content in preprocess_knowledge.py
Adjust chunk size and overlap parameters
Add domain-specific mental health resources

UI Customization

Modify CSS variables in the HTML for different color schemes
Add custom topics to the quick access buttons
Adjust the layout for your specific use case

🚨 Important Notes
Ethical Considerations

This chatbot is for informational and support purposes only
It does not replace professional mental health care
Always include crisis resources and professional referrals
Maintain user privacy and data security

API Usage

Monitor your Google AI API usage and costs
The free tier includes generous limits for development
Consider implementing rate limiting for production use

Performance Tips

The pre-processed knowledge base significantly improves response times
Consider using a vector database like Pinecone for production scaling
Implement caching for frequently asked questions

🔄 Updating the Knowledge Base
To add new content or update existing information:

Add new PDFs:
bashpython preprocess_knowledge.py --pdf-dir new_pdfs_directory

Rebuild from scratch:
bashrm -rf knowledge_base/
python preprocess_knowledge.py --pdf-dir all_pdfs_directory

Test changes:
bashpython preprocess_knowledge.py --test


🎨 Frontend Customization
Color Scheme
The CSS uses custom properties for easy theming:
css:root {
    --primary-color: #4F46E5;      /* Main brand color */
    --secondary-color: #10B981;     /* Success/positive */
    --accent-color: #F59E0B;        /* Attention/warning */
    --background: #F8FAFC;          /* Page background */
    --surface: #FFFFFF;             /* Card backgrounds */
}
Adding New Quick Topics
In the HTML, add new topic buttons:
html<button class="topic-btn" data-topic="Your question here">
    <i class="fas fa-icon"></i> Topic Name
</button>
📊 Monitoring and Analytics
Consider adding:

Conversation analytics
Common question tracking
User satisfaction feedback
Response time monitoring

🛡️ Security Considerations

Keep your API keys secure and never commit them to version control
Implement rate limiting to prevent abuse
Consider user authentication for sensitive deployments
Regular security updates for dependencies

🤝 Getting Help
If you encounter issues:

Check the console for error messages
Verify your API key is correctly set
Ensure all dependencies are installed
Test the knowledge base with the test script
Check Google AI API quotas and billing

📈 Next Steps
Consider enhancing with:

User authentication and profiles
Conversation export to healthcare providers
Integration with calendar apps for therapy reminders
Mood tracking features
Multi-language support
Voice interaction capabilities


Remember: This tool is designed to support mental health awareness and provide information. It should complement, not replace, professional mental health care. Always encourage users to seek professional help when appropriate.