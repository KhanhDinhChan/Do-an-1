import sys
import os

# Add parent directory to path to import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

try:
    from google import genai
    print("Google Gen AI SDK found.")
except ImportError:
    print("Google Gen AI SDK not found. Please wait for installation.")
    sys.exit(1)

def check_models():
    if not config.GEMINI_API_KEY:
        print("GEMINI_API_KEY not found in config.py")
        return

    client = genai.Client(api_key=config.GEMINI_API_KEY)
    
    print("\n--- Available Models ---")
    try:
        found_imagen = False
        for model in client.models.list():
            print(f"Model: {model.name}")
            if "imagen" in model.name.lower():
                found_imagen = True
        
        if found_imagen:
            print("\n[SUCCESS] Imagen (Image Generation) is available for your API key!")
        else:
            print("\n[INFO] Imagen model not found in the list. You might need to enable it in Google AI Studio or use a fallback.")
            
    except Exception as e:
        print(f"Error listing models: {e}")

if __name__ == "__main__":
    check_models()
