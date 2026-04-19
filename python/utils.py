import json
from pyodide.http import pyfetch
from pyscript import window, document

GEMINI_API_KEY = "AIzaSyCRwgA5uv2CMF-hGdc-0i2FXvAM4gOmNko"

async def call_gemini_api(prompt, file_data=None):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"
    
    parts = [{"text": prompt}]
    
    if file_data:
        parts.append({
            "inlineData": {
                "mimeType": file_data["mimeType"],
                "data": file_data["base64"]
            }
        })
        
    payload = {
        "contents": [{"parts": parts}],
        "generationConfig": {"responseMimeType": "application/json"}
    }
    
    headers = {
        "Content-Type": "application/json"
    }

    response = await pyfetch(
        url,
        method="POST",
        headers=headers,
        body=json.dumps(payload)
    )

    if not response.ok:
        err_text = await response.string()
        raise Exception(f"API Error: {err_text}")

    data = await response.json()
    result_text = data["candidates"][0]["content"]["parts"][0]["text"]
    result_text = result_text.replace("```json", "").replace("```", "").strip()
    return json.loads(result_text)

def setup_dropzone(dropzone_id, file_input_id, handler_func):
    dropzone = document.getElementById(dropzone_id)
    file_input = document.getElementById(file_input_id)
    
    def prevent_defaults(e):
        e.preventDefault()
        e.stopPropagation()
        
    def highlight(e):
        dropzone.classList.add('dragover')
        
    def unhighlight(e):
        dropzone.classList.remove('dragover')
        
    def handle_drop(e):
        dt = e.dataTransfer
        files = dt.files
        if files.length > 0:
            handler_func(files.item(0))

    def handle_change(e):
        if e.target.files and e.target.files.length > 0:
            handler_func(e.target.files.item(0))
            
    def handle_click(e):
        if e.target.tagName != 'BUTTON' and not e.target.closest('button.btn-icon'):
            file_input.click()

    # Use create_proxy to prevent garbage collection
    from pyodide.ffi import create_proxy
    proxy_prevent_defaults = create_proxy(prevent_defaults)
    proxy_highlight = create_proxy(highlight)
    proxy_unhighlight = create_proxy(unhighlight)
    proxy_handle_drop = create_proxy(handle_drop)
    proxy_handle_change = create_proxy(handle_change)
    proxy_handle_click = create_proxy(handle_click)

    # Bind events
    for event_name in ['dragenter', 'dragover', 'dragleave', 'drop']:
        dropzone.addEventListener(event_name, proxy_prevent_defaults, False)
        
    for event_name in ['dragenter', 'dragover']:
        dropzone.addEventListener(event_name, proxy_highlight, False)
        
    for event_name in ['dragleave', 'drop']:
        dropzone.addEventListener(event_name, proxy_unhighlight, False)
        
    dropzone.addEventListener('drop', proxy_handle_drop, False)
    file_input.addEventListener('change', proxy_handle_change, False)
    dropzone.addEventListener('click', proxy_handle_click, False)

def format_bytes(b, decimals=2):
    if not b:
        return '0 Bytes'
    k = 1024
    dm = decimals if decimals >= 0 else 0
    sizes = ['Bytes', 'KB', 'MB', 'GB']
    import math
    i = math.floor(math.log(b) / math.log(k))
    val = b / (k ** i)
    return f"{round(val, dm)} {sizes[i]}"
