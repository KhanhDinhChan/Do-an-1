"""
setup.py - Quick setup and testing script for Labeled Data Generator
Run this to verify environment and test components
"""
import os
import sys
import subprocess

def print_header(text):
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")


def check_python_version():
    """Check if Python version is compatible."""
    print_header("1. Python Version Check")
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ required!")
        return False
    
    print("✓ Python version OK")
    return True


def install_requirements():
    """Install required packages."""
    print_header("2. Installing Dependencies")
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
        print("✓ pip upgraded\n")
    except:
        pass
    
    try:
        # Install from requirements.txt in the same directory as this script
        req_file = os.path.join(os.path.dirname(__file__), "requirements.txt")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", req_file])
        print("\n✓ All dependencies installed")
        return True
    except Exception as e:
        print(f"\n❌ Installation failed: {e}")
        return False


def check_api_key():
    """Check if API key is configured."""
    print_header("3. API Key Configuration")
    
    try:
        parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        config_file = os.path.join(parent_dir, "config.py")
        
        if not os.path.exists(config_file):
            print(f"❌ config.py not found at {config_file}")
            print("\nTo fix:")
            print("1. Make sure config.py exists in the parent directory")
            print(f"2. Add your API key: GEMINI_API_KEY = 'your_key_here'")
            return False
        
        import config
        if config.GEMINI_API_KEY and config.GEMINI_API_KEY != "YOUR_API_KEY_HERE":
            key_preview = config.GEMINI_API_KEY[:20] + "..." if len(config.GEMINI_API_KEY) > 20 else config.GEMINI_API_KEY
            print(f"✓ API key configured: {key_preview}")
            return True
        else:
            print("❌ GEMINI_API_KEY not set or is placeholder")
            print("\nTo fix:")
            print("1. Go to https://makersuite.google.com/app/apikey")
            print("2. Create a new API key")
            print("3. Update config.py: GEMINI_API_KEY = 'your_key'")
            return False
    
    except Exception as e:
        print(f"❌ Error checking config: {e}")
        return False


def verify_modules():
    """Verify that core modules can be imported."""
    print_header("4. Module Verification")
    
    modules_ok = True
    
    # Check Google GenAI
    try:
        from google import genai
        print("✓ google-genai imported successfully")
    except ImportError as e:
        print(f"❌ google-genai import failed: {e}")
        modules_ok = False
    
    # Check Pillow
    try:
        from PIL import Image
        print("✓ Pillow (PIL) imported successfully")
    except ImportError:
        print("⚠ Pillow not installed - image placeholders will be minimal")
    
    # Check Playwright
    try:
        from playwright.sync_api import sync_playwright
        print("✓ Playwright imported successfully")
    except ImportError:
        print("⚠ Playwright not installed - web scraping will be disabled")
    
    # Check requests
    try:
        import requests
        print("✓ requests imported successfully")
    except ImportError as e:
        print(f"❌ requests import failed: {e}")
        modules_ok = False
    
    return modules_ok


def test_api_connection():
    """Test connection to Gemini API."""
    print_header("5. API Connection Test")
    
    try:
        import config
        from google import genai
        from models_config import DEFAULT_TEXT_MODEL, DEFAULT_IMAGE_MODEL
        
        client = genai.Client(api_key=config.GEMINI_API_KEY)
        
        # Try a simple API call
        response = client.models.generate_content(
            model=DEFAULT_TEXT_MODEL,
            contents="Say 'Hello' only.",
        )
        
        if response and response.text:
            print(f"✓ API connection successful")
            print(f"  Model: {DEFAULT_TEXT_MODEL}")
            print(f"  Response: {response.text.strip()}")
            return True
        else:
            print("❌ API returned empty response")
            return False
    
    except Exception as e:
        print(f"❌ API connection failed: {e}")
        print("\nMake sure:")
        print("1. Your API key is valid")
        print("2. You have internet connection")
        print("3. The Gemini models are available")
        return False


def test_image_generation():
    """Test image generation capability."""
    print_header("6. Image Generation Test")
    
    try:
        import config
        from google import genai
        from google.genai import types
        from models_config import DEFAULT_IMAGE_MODEL
        
        client = genai.Client(api_key=config.GEMINI_API_KEY)
        
        print("[1/2] Checking Imagen availability...")
        print(f"  Using model: {DEFAULT_IMAGE_MODEL}\n")
        
        print("[2/2] Testing image generation...")
        response = client.models.generate_images(
            model=DEFAULT_IMAGE_MODEL,
            prompt="A simple test image",
            config=types.GenerateImagesConfig(
                number_of_images=1,
                output_mime_type="image/jpeg",
            ),
        )
        
        if response and response.generated_images:
            print(f"  ✓ Image generation successful!\n")
            return True
        else:
            print(f"  ⚠ Image generation not available")
            print(f"  (Will use PIL fallback)\n")
            return False
    
    except Exception as e:
        print(f"  ⚠ Image generation test failed: {e}")
        print(f"  (This is OK - will use PIL fallback)\n")
        return False


def create_output_dir():
    """Create output directory if it doesn't exist."""
    output_dir = os.path.join(os.path.dirname(__file__), "output")
    os.makedirs(output_dir, exist_ok=True)
    return output_dir


def main():
    """Run all setup checks."""
    print("\n")
    print("╔════════════════════════════════════════════════════════╗")
    print("║   LABELED DATA GENERATOR - SETUP & VERIFICATION        ║")
    print("╚════════════════════════════════════════════════════════╝")
    
    results = {}
    
    # Change to script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # Add to path for imports
    sys.path.insert(0, script_dir)
    sys.path.insert(0, os.path.dirname(script_dir))
    
    # Run checks
    results['python_version'] = check_python_version()
    results['requirements'] = install_requirements()
    results['api_key'] = check_api_key()
    results['modules'] = verify_modules()
    results['api_connection'] = test_api_connection()
    results['image_gen'] = test_image_generation()
    
    # Create output directory
    output_dir = create_output_dir()
    
    # Summary
    print_header("SETUP SUMMARY")
    
    all_passed = all(results.values())
    
    for check, passed in results.items():
        status = "✓ PASS" if passed else "❌ FAIL"
        print(f"  {check:.<30} {status}")
    
    print(f"\nOutput directory: {output_dir}")
    
    if all_passed:
        print("""
╔════════════════════════════════════════════════════════════╗
║  🎉 SETUP COMPLETE! Ready to use!                         ║
╠════════════════════════════════════════════════════════════╣
║  Run this to generate dataset:                             ║
║    python main.py                                          ║
║                                                            ║
║  Or test individual components:                            ║
║    python real_data_scraper.py                            ║
║    python fake_data_generator.py                          ║
╚════════════════════════════════════════════════════════════╝
        """)
        return 0
    else:
        print("""
╔════════════════════════════════════════════════════════════╗
║  ⚠️  SETUP INCOMPLETE - PLEASE FIX THE FAILURES           ║
║  See error messages above for details                       ║
╚════════════════════════════════════════════════════════════╝
        """)
        return 1


if __name__ == "__main__":
    sys.exit(main())
