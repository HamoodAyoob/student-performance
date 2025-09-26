from flask import Blueprint, request, jsonify, render_template
import google.generativeai as genai
import os
from dotenv import load_dotenv
import traceback

# Load environment variables from .env file
load_dotenv()

# Create a blueprint for chatbot routes
chatbot_bp = Blueprint('chatbot', __name__)

# Configure Gemini API
try:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: GEMINI_API_KEY not found in environment variables!")
    else:
        print(f"API Key found: {api_key[:10]}...")  # Print first 10 chars for debugging
        genai.configure(api_key=api_key)
        print("Gemini API configured successfully")
except Exception as e:
    print(f"Error configuring Gemini API: {e}")

# Initialize the Gemini model
def get_gemini_model():
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        print("Gemini model initialized successfully")
        return model
    except Exception as e:
        print(f"Error initializing Gemini model: {e}")
        raise

@chatbot_bp.route('/chat', methods=['POST'])
def chat():
    try:
        print("Chat endpoint hit")
        
        # Check if request contains JSON data
        if not request.is_json:
            return jsonify({'error': 'Request must contain JSON data'}), 400
            
        # Get JSON data from request
        data = request.json
        print(f"Received data: {data}")
        
        if not data:
            return jsonify({'error': 'No data received'}), 400
            
        user_message = data.get('message', '')
        print(f"User message: {user_message}")
        
        if not user_message.strip():
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        # Get student data if available
        student_data = data.get('student_data', {})
        print(f"Student data: {student_data}")
        
        # Prepare context for the AI based on student data
        context = generate_context(student_data)
        print(f"Generated context: {context[:100]}...")  # Print first 100 chars
        
        # Combine context and user message
        prompt = f"{context}\n\nStudent message: {user_message}"
        
        # Get response from Gemini
        print("Getting Gemini model...")
        model = get_gemini_model()
        
        print("Generating content...")
        response = model.generate_content(prompt)
        
        print(f"Gemini response: {response.text}")
        
        return jsonify({
            'response': response.text
        })
    
    except Exception as e:
        # Print full traceback for debugging
        print("ERROR in chat endpoint:")
        traceback.print_exc()
        return jsonify({'error': f'Server error: {str(e)}'}), 500

def generate_context(student_data):
    """Generate context for Gemini based on student data"""
    if not student_data:
        return "You are an educational counselor assistant for students. Help them with academic advice, study tips, and general guidance."
    
    # Extract key info from student data
    grade = student_data.get('prediction', 'Unknown')
    factors = student_data.get('factors', [])
    recommendation = student_data.get('recommendation', '')
    
    # Create detailed context for the AI
    context = f"""
    You are an educational counselor assistant for students. You have access to the following data about the student:
    
    Current Grade: {grade}
    Recommendation: {recommendation}
    Areas for improvement: {', '.join(factors) if factors else 'None identified'}
    
    Based on this information, provide personalized, empathetic, and constructive advice to help the student improve 
    their academic performance. Focus on practical, actionable steps they can take. Be encouraging and supportive.
    If the student asks about specific areas not covered in the data, provide general best practices for that area.
    
    Keep your responses concise (2-3 paragraphs maximum), friendly, and focused on solutions rather than problems.
    """
    
    return context

# Add this route to render the chatbot popup UI
@chatbot_bp.route('/chatbot_popup')
def chatbot_popup():
    return render_template('chatbot.html')

# Test endpoint to check if chatbot is working
@chatbot_bp.route('/test', methods=['GET'])
def test():
    try:
        # Test basic API configuration
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            return jsonify({
                'status': 'error',
                'message': 'GEMINI_API_KEY not found in environment variables'
            })
        
        # Test model initialization
        model = get_gemini_model()
        
        # Test simple generation
        response = model.generate_content("Hello, this is a test message.")
        
        return jsonify({
            'status': 'success',
            'message': 'Chatbot is working correctly',
            'test_response': response.text
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

# Function to integrate with main app
def init_chatbot(app):
    app.register_blueprint(chatbot_bp)