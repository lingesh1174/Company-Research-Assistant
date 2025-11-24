import os
from dotenv import load_dotenv
from google import genai
from google.genai import types 
import typing 

load_dotenv()

# --- Client Configuration ---

def configure():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("❌ GEMINI_API_KEY missing in .env file")
    return genai.Client(api_key=api_key)


# --- Model and Wrapper ---

def get_model():
    client = configure()

    class ModelWrapper:
        def __init__(self, model_name="gemini-2.5-flash"):
            self.client = client
            self.model_name = model_name

        def generate_content(self, 
                             prompt: str, 
                             temperature: float = None, 
                             max_output_tokens: int = None,
                             response_mime_type: typing.Optional[str] = None): # Added MIME type support
            
            contents = [prompt]
            
            config_args = {}
            if temperature is not None:
                config_args['temperature'] = temperature
                
            if max_output_tokens is not None:
                config_args['max_output_tokens'] = max_output_tokens

            if response_mime_type:
                config_args['response_mime_type'] = response_mime_type
            
            config = types.GenerateContentConfig(**config_args) if config_args else None
            
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=contents,
                config=config
            )
            
            text = getattr(response, "text", str(response))

            class R:
                def __init__(self, text):
                    self.text = text

            return R(text)

    return ModelWrapper()