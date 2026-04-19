"""
run_local_server.py - Start TruGuard AI Web App on localhost
"""
import os
import sys
import http.server
import socketserver
import threading
import time
import webbrowser

# Change to project directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

PORT = 8000
HOST = "localhost"

class QuietHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    """Quiet HTTP handler - less verbose logging"""
    
    def log_message(self, format, *args):
        """Override to show only important messages"""
        if "GET" in format:
            print(f"  ▸ {self.client_address[0]} → {args[0]}")
        elif "error" in format.lower():
            print(f"  ✗ {format % args}")

def start_server():
    """Start local web server"""
    handler = QuietHTTPRequestHandler
    
    with socketserver.TCPServer((HOST, PORT), handler) as httpd:
        url = f"http://{HOST}:{PORT}"
        
        print("""
╔════════════════════════════════════════════════════════════╗
║           🚀 TruGuard AI - Web App Server                  ║
╠════════════════════════════════════════════════════════════╣
║                                                              ║
║  Server running at: http://localhost:8000                  ║
║  Open browser → http://localhost:8000                      ║
║                                                              ║
║  Press Ctrl+C to stop                                       ║
║                                                              ║
╚════════════════════════════════════════════════════════════╝
        """)
        
        # Open browser after short delay
        def open_browser():
            time.sleep(1.5)
            print("\n  🌐 Opening browser...\n")
            webbrowser.open(url)
        
        thread = threading.Thread(target=open_browser, daemon=True)
        thread.start()
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\n  ✓ Server stopped.")
            sys.exit(0)

if __name__ == "__main__":
    try:
        start_server()
    except OSError as e:
        if "Address already in use" in str(e):
            print(f"""
✗ Port 8000 is already in use!

Try one of these:
  1. Change port: python run_local_server.py --port 8080
  2. Kill process: netstat -ano | findstr :8000
  3. Wait a moment and try again
            """)
        else:
            print(f"✗ Error: {e}")
        sys.exit(1)
