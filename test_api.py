"""
test_api.py - Test Gemini API từ config.py
Chạy script này để verify API key hoạt động
"""
import os
import sys

# Add parent directory to import config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_api_key():
    """Test if API key is valid and accessible."""
    print("="*60)
    print("TESTING GEMINI API FROM config.py")
    print("="*60 + "\n")
    
    # Step 1: Import config
    print("[1/4] Loading config.py...")
    try:
        import config
        api_key = config.GEMINI_API_KEY
        key_preview = api_key[:20] + "..." if api_key else "EMPTY"
        print(f"  ✓ Config loaded: {key_preview}\n")
    except ImportError as e:
        print(f"  ✗ Failed to import config: {e}\n")
        return False
    
    if not api_key or api_key == "YOUR_API_KEY_HERE":
        print("  ✗ API key is not set or is placeholder!\n")
        return False
    
    # Step 2: Import Google GenAI
    print("[2/4] Importing Google GenAI SDK...")
    try:
        from google import genai
        print("  ✓ google-genai imported successfully\n")
    except ImportError as e:
        print(f"  ✗ google-genai import failed: {e}")
        print("  Install: pip install google-genai\n")
        return False
    
    # Step 3: Create client
    print("[3/4] Creating Gemini client...")
    try:
        client = genai.Client(api_key=api_key)
        print("  ✓ Client created successfully\n")
    except Exception as e:
        print(f"  ✗ Failed to create client: {e}\n")
        return False
    
    # Step 4: List available models
    print("[4/4] Finding available models...")
    available_models = []
    try:
        for model in client.models.list():
            available_models.append(model.name)
            print(f"  - {model.name}")
    except Exception as e:
        print(f"  ✗ Error listing models: {e}\n")
        return False
    
    if not available_models:
        print("  ✗ No models found!\n")
        return False
    
    print()
    
    # Step 5: Test with available model
    print("[5/5] Testing API call with available model...")
    try:
        # Use first available model
        model_to_use = available_models[0]
        print(f"  Using: {model_to_use}\n")
        
        response = client.models.generate_content(
            model=model_to_use,
            contents="Say 'API is working!' only. No explanation needed.",
        )
        
        if response and response.text:
            print(f"  ✓ API response: {response.text.strip()}\n")
            return True
        else:
            print("  ✗ API returned empty response\n")
            return False
    
    except Exception as e:
        print(f"  ✗ API call failed: {e}\n")
        return False


def test_image_generation():
    """Test image generation capability."""
    print("="*60)
    print("TESTING IMAGE GENERATION")
    print("="*60 + "\n")
    
    import config
    from google import genai
    
    try:
        client = genai.Client(api_key=config.GEMINI_API_KEY)
        
        print("[1/2] Checking available models...")
        has_imagen = False
        for model in client.models.list():
            if "imagen" in model.name.lower():
                print(f"  ✓ Found: {model.name}\n")
                has_imagen = True
                break
        
        if not has_imagen:
            print("  ⚠ Imagen model not available for this API key")
            print("  (Will use PIL fallback for image generation)\n")
            return False
        
        return True
    
    except Exception as e:
        print(f"  ✗ Error checking models: {e}\n")
        return False


def main():
    """Run all tests."""
    
    # Test API key
    api_ok = test_api_key()
    
    if not api_ok:
        print("\n❌ API TEST FAILED!")
        print("\nTo fix:")
        print("1. Get API key: https://makersuite.google.com/app/apikey")
        print("2. Update config.py with your actual key")
        return 1
    
    print("✅ API CONNECTION SUCCESSFUL!\n")
    
    # Test image generation
    imagen_ok = test_image_generation()
    
    if imagen_ok:
        print("✅ IMAGEN AVAILABLE - Will generate AI images!")
    else:
        print("✅ IMAGEN FALLBACK - Will generate placeholder images via PIL")
    
    print("\n" + "="*60)
    print("🎉 ALL TESTS PASSED!")
    print("="*60)
    print("\nYou can now run:")
    print("  - python labeled_data_generator/setup.py")
    print("  - python labeled_data_generator/main.py")
    print("\nBoth will use your Gemini API key from config.py")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
