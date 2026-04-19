"""
models_config.py - Cấu hình các Google Gemini/Imagen models
Tập trung hóa cấu hình model string để dễ bảo trì
"""

# Available models cho text generation
TEXT_GENERATION_MODELS = [
    "models/gemini-2.5-flash",           # ← Default (nhanh + hiệu quả)
    "models/gemini-2.5-pro",              # Pro version
    "models/gemini-2.0-flash",
    "models/gemini-flash-latest",
]

# Available models cho image generation
IMAGE_GENERATION_MODELS = [
    "models/imagen-4.0-generate-001",     # ← Default (mới nhất)
    "models/imagen-4.0-ultra-generate-001",
    "models/imagen-4.0-fast-generate-001",
]

# Available models cho embedding
EMBEDDING_MODELS = [
    "models/gemini-embedding-001",
    "models/gemini-embedding-2-preview",
]

# Default models (first choice)
DEFAULT_TEXT_MODEL = TEXT_GENERATION_MODELS[0]     # "models/gemini-2.5-flash"
DEFAULT_IMAGE_MODEL = IMAGE_GENERATION_MODELS[0]   # "models/imagen-4.0-generate-001"
DEFAULT_EMBEDDING_MODEL = EMBEDDING_MODELS[0]

# Model capabilities
MODEL_CAPABILITIES = {
    "models/gemini-2.5-flash": {
        "type": "text",
        "speed": "fast",
        "quality": "high",
        "supports_streaming": True,
        "supports_vision": False,
        "max_tokens": 8192,
    },
    "models/gemini-2.5-pro": {
        "type": "text",
        "speed": "medium",
        "quality": "ultra",
        "supports_streaming": True,
        "supports_vision": True,
        "max_tokens": 16384,
    },
    "models/imagen-4.0-generate-001": {
        "type": "image",
        "speed": "medium",
        "quality": "ultra",
        "resolution": "1024x1024",
        "formats": ["jpeg", "png", "webp"],
    },
    "models/imagen-4.0-ultra-generate-001": {
        "type": "image",
        "speed": "slow",
        "quality": "ultra_hd",
        "resolution": "2048x2048",
        "formats": ["jpeg", "png", "webp"],
    },
}

# Configuration templates for common use cases
QUICK_CONFIG = {
    "model": "models/gemini-2.5-flash",
    "temperature": 0.7,
    "max_tokens": 1024,
}

QUALITY_CONFIG = {
    "model": "models/gemini-2.5-pro",
    "temperature": 0.5,
    "max_tokens": 2048,
}

CREATIVE_CONFIG = {
    "model": "models/gemini-2.5-flash",
    "temperature": 0.9,
    "max_tokens": 2048,
}

if __name__ == "__main__":
    print("Available Text Models:")
    for model in TEXT_GENERATION_MODELS:
        print(f"  - {model}")
    
    print("\nAvailable Image Models:")
    for model in IMAGE_GENERATION_MODELS:
        print(f"  - {model}")
    
    print(f"\nDefault Text Model: {DEFAULT_TEXT_MODEL}")
    print(f"Default Image Model: {DEFAULT_IMAGE_MODEL}")
