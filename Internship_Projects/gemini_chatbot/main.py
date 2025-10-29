import google.generativeai as genai
import json
import os
import requests
from googlesearch import search
from datetime import datetime

# Configuration
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"  # Get from https://aistudio.google.com/app/apikey
GOOGLE_SEARCH_API_KEY = "YOUR_GOOGLE_SEARCH_API_KEY"  # Get from Google Cloud Console
SEARCH_ENGINE_ID = "YOUR_SEARCH_ENGINE_ID"  # Get from Google Custom Search

# Initialize Gemini
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-pro')

class GeminiChatbot:
    def __init__(self):
        self.conversation_history = []
        self.load_conversation_history()
    
    def load_conversation_history(self):
        """Load conversation history from JSON file"""
        try:
            with open('conversation_history.json', 'r') as f:
                self.conversation_history = json.load(f)
        except FileNotFoundError:
            self.conversation_history = []
    
    def save_conversation_history(self):
        """Save conversation history to JSON file"""
        with open('conversation_history.json', 'w') as f:
            json.dump(self.conversation_history, f, indent=2)
    
    def search_google(self, query):
        """Search Google for real-time information"""
        try:
            # Method 1: Using googlesearch-python (simpler but limited)
            search_results = []
            for result in search(query, num_results=3):
                search_results.append(result)
            return search_results
        except Exception as e:
            print(f"Search error: {e}")
            return []
    
    def get_real_time_data(self, query):
        """Check if query needs real-time data and fetch it"""
        real_time_keywords = [
            "current", "today", "now", "latest", "price", "weather", 
            "news", "stock", "bitcoin", "crypto", "temperature"
        ]
        
        if any(keyword in query.lower() for keyword in real_time_keywords):
            search_results = self.search_google(query)
            if search_results:
                return f"Recent search results: {', '.join(search_results[:2])}"
        return None
    
    def format_conversation_context(self):
        """Format conversation history for context"""
        if not self.conversation_history:
            return ""
        
        context = "Previous conversation context:\n"
        # Include last 5 exchanges to avoid token limits
        recent_history = self.conversation_history[-10:]
        for entry in recent_history:
            context += f"User: {entry['user']}\nAssistant: {entry['assistant']}\n\n"
        return context
    
    def chat(self, user_input):
        """Main chat function with memory and real-time data"""
        try:
            # Get real-time data if needed
            real_time_info = self.get_real_time_data(user_input)
            
            # Prepare prompt with context
            context = self.format_conversation_context()
            
            prompt = f"""
            {context}
            
            Current user message: {user_input}
            
            {f"Real-time information: {real_time_info}" if real_time_info else ""}
            
            Please provide a helpful response. If you're referencing previous conversation, 
            acknowledge it naturally. If real-time information is provided, incorporate it 
            into your response.
            """
            
            # Generate response
            response = model.generate_content(prompt)
            assistant_response = response.text
            
            # Save to conversation history
            conversation_entry = {
                "timestamp": datetime.now().isoformat(),
                "user": user_input,
                "assistant": assistant_response,
                "real_time_data": real_time_info if real_time_info else None
            }
            
            self.conversation_history.append(conversation_entry)
            self.save_conversation_history()
            
            return assistant_response
            
        except Exception as e:
            return f"Sorry, I encountered an error: {str(e)}"
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        self.save_conversation_history()
        return "Conversation history cleared!"

def main():
    chatbot = GeminiChatbot()
    
    print("🤖 Gemini Chatbot with Memory & Real-time Data")
    print("Commands: 'clear' to clear history, 'quit' to exit\n")
    
    while True:
        user_input = input("You: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'bye']:
            print("Goodbye!")
            break
        elif user_input.lower() == 'clear':
            print(chatbot.clear_history())
            continue
        elif user_input == '':
            continue
        
        response = chatbot.chat(user_input)
        print(f"Assistant: {response}\n")

if __name__ == "__main__":
    main()
