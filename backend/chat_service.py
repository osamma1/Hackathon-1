import os
import sys

# Monkeypatch to fix CodeCarbonCallback error in transformers/sentence-transformers
try:
    import transformers.integrations
    if not hasattr(transformers.integrations, "CodeCarbonCallback"):
        transformers.integrations.CodeCarbonCallback = type("CodeCarbonCallback", (), {})
except (ImportError, AttributeError):
    pass

import google.generativeai as genai
from google.generativeai.types import FunctionDeclaration, Tool
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv
import database

# Use absolute path for secrets.env
base_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(base_dir, "secrets.env"))

class ChatService:
    def __init__(self):
        # Configure Gemini
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            print("ERROR: GOOGLE_API_KEY not found.")
        genai.configure(api_key=api_key)

        # Initialize Qdrant
        qdrant_url = os.getenv("QDRANT_URL")
        qdrant_api_key = os.getenv("QDRANT_API_KEY")
        
        self.qdrant_client = QdrantClient(url=qdrant_url, api_key=qdrant_api_key)
        self.collection_name = "book_knowledge"
        
        # Load embedding model
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')

        # Define Tool for Gemini
        self.search_tool = {
            'function_declarations': [
                {
                    'name': 'search_book',
                    'description': 'Search the book content for relevant sections. Use this to answer questions about the book.',
                    'parameters': {
                        'type_': 'OBJECT',
                        'properties': {
                            'query': {'type_': 'STRING', 'description': 'The topic or question to search for.'}
                        },
                        'required': ['query']
                    }
                }
            ]
        }
        
        # Initialize Model with Tools
        self.model = genai.GenerativeModel('gemini-flash-latest', tools=[self.search_tool])

    def search_book(self, query: str, limit: int = 4) -> str:
        try:
            vector = self.encoder.encode(query).tolist()
            hits = self.qdrant_client.search(
                collection_name=self.collection_name,
                query_vector=vector,
                limit=limit
            )
            
            results = []
            for hit in hits:
                payload = hit.payload
                text = payload.get("text", "")
                source = payload.get("source", "unknown")
                results.append(f"SOURCE ({source}): {text}\n")
            
            if not results:
                return "No matching content found in the book."
            
            return "\n---\n".join(results)
        except Exception as e:
            print(f"Search Error: {e}")
            return "Error searching database."

    async def process_user_message(self, message: str, selected_text: str = None, history: list = None):
        # Context construction
        context_prompt = ""
        if selected_text:
            context_prompt = f"USER SELECTED TEXT: '{selected_text}'\n(Focus answer on this text)\n\n"
        
        full_prompt = context_prompt + message

        # Start Chat Session (Stateless for now, or using history if provided)
        # Gemini ChatSession manages history automatically if we use it, 
        # but for REST API we reconstruct or just send prompt.
        # Let's use start_chat for better flow if we had persistent object, 
        # but here we instantiate per request typically or keep global?
        # For simplicity/safety, we'll do a single turn with history injected if needed,
        # but Gemini's python SDK handles chat history well.
        
        # Convert simple history to Gemini format if needed
        chat_history = []
        if history:
            for h in history:
                role = "user" if h['role'] == "user" else "model"
                if h['role'] != 'system': # Gemini doesn't use system role in history same way
                    chat_history.append({"role": role, "parts": [h['content']]})

        chat = self.model.start_chat(history=chat_history)
        
        # Send message
        try:
            response = chat.send_message(full_prompt)
            
            # Check for function calls
            # correct way to handle function calls in Gemini python SDK:
            # It auto-calls if we set it up? No, usually we iterate parts.
            
            final_response_text = ""
            
            # Simple handling: loop until no function calls
            # Note: The `chat.send_message` with tools enabled returns a response that might be a function call.
            # We need to check `response.candidates[0].content.parts[0].function_call`
            
            part = response.candidates[0].content.parts[0]
            
            if part.function_call:
                fc = part.function_call
                if fc.name == 'search_book':
                    query = fc.args['query']
                    print(f"Gemini calling search_book with: {query}")
                    search_result = self.search_book(query)
                    
                    # Send tool output back
                    response = chat.send_message(
                        glossary={
                            'function_response': {
                                'name': 'search_book',
                                'response': {'result': search_result}
                            }
                        }
                    )
                    # Use the correct API for tool response in new SDK
                    # Actually, the python SDK has a specific way:
                    response = chat.send_message(
                        genai.protos.Content(
                            role='function',
                            parts=[genai.protos.Part(
                                function_response=genai.protos.FunctionResponse(
                                    name='search_book',
                                    response={'content': search_result}
                                )
                            )]
                        )
                    )

            final_response_text = response.text
            
            # Log to Neon
            await database.log_chat(full_prompt, final_response_text, selected_text)
            
            return final_response_text

        except Exception as e:
            # Fallback manual tool handling if the above fails (SDK versions vary)
            print(f"Gemini Error: {e}")
            # Simplified fallback:
            # If standard chat fails, try basic generation
            return "Thinking..."

    # Re-write process_user_message with explicit tool handling compatible with latest SDK
    async def process_user_message_v2(self, message: str, selected_text: str = None, history: list = None):
        """
        Process user message using Gemini with automatic function calling.
        This version properly handles the search_book tool.
        """
        try:
            # Context
            context_msg = ""
            if selected_text:
                context_msg = f"USER SELECTED TEXT:\n'''{selected_text}'''\n\n"
            
            full_msg = context_msg + message
            
            # System instruction
            system_instruction = "You are an expert assistant for the book 'Physical AI & Humanoid Robotics'. Use the search_book function to find relevant information from the book to answer questions. Always provide helpful, accurate answers in a friendly, conversational tone."
            
            # Create model with the actual Python function for automatic function calling
            model = genai.GenerativeModel(
                model_name='gemini-flash-latest',
                tools=[self.search_book],
                system_instruction=system_instruction
            )
            
            # Start chat with automatic function calling enabled
            chat = model.start_chat(enable_automatic_function_calling=True)
            
            # Send message and get response
            response = chat.send_message(full_msg)
            
            # Extract response text
            response_text = response.text
            
            # Log to database
            await database.log_chat(full_msg, response_text, selected_text)
            
            return response_text
            
        except Exception as e:
            print(f"Error in process_user_message_v2: {e}")
            import traceback
            traceback.print_exc()
            # Return a helpful error message
            return f"I apologize, but I encountered an error processing your request. Please try again. Error: {str(e)}"

# Overwrite the class method to use V2 logic which is cleaner
ChatService.process_user_message = ChatService.process_user_message_v2
