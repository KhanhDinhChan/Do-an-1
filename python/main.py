from pyscript import document
from pyodide.ffi import create_proxy
from text_analyzer import init_text_analyzer
from image_analyzer import init_image_analyzer

def init_app():
    # === Tab Switching Logic ===
    tab_btns = document.querySelectorAll('.tab-btn')
    tab_contents = document.querySelectorAll('.tab-content')
    
    def switch_tab(e):
        btn = e.currentTarget
        for b in tab_btns:
            b.classList.remove('active')
        for c in tab_contents:
            c.classList.remove('active')
            
        btn.classList.add('active')
        target_id = btn.getAttribute('data-target')
        document.getElementById(target_id).classList.add('active')

    # Keep a reference to the proxy to avoid GC
    proxy_switch_tab = create_proxy(switch_tab)
    for btn in tab_btns:
        btn.addEventListener('click', proxy_switch_tab, False)

    # Initialize individual modules
    init_text_analyzer()
    init_image_analyzer()

# Run the app
init_app()
