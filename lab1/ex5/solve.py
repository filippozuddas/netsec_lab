from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
import threading

PORT = 8090
VPN_IP = "10.8.0.11"

latest_token = ""

class Handler(BaseHTTPRequestHandler): 
    
    def _send(self, status, body=b"", content_type="text/html"): 
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        
    def do_GET(self): 
        url = urlparse(self.path)
        
        if url.path == "/": 
            self._send(200)
            
        elif url.path == "/claim": 
            self._send(200, latest_token.encode(), "text/plain")
        
        else: 
            self._send(404)
            
    def do_POST(self): 
        global latest_token
        url = urlparse(self.path)
        
        if url.path == "/claim": 
            length = int(self.headers.get("Content-Length", 0))
            latest_token = self.rfile.read(length).decode()
            self._send(200)
        
        else: 
            self._send(404)
            
if __name__ == "__main__": 
    onion = ThreadingHTTPServer(("127.0.0.1", 8080), Handler)
    threading.Thread(target=onion.serve_forever, daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0", 8090), Handler).serve_forever()