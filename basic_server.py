#!/usr/bin/env python3

import http.server
import socketserver
from pathlib import Path
import os

# Change to frontend dist directory
dist_dir = Path("frontend/dist")
if dist_dir.exists():
    os.chdir(dist_dir)
    print(f"✅ Serving from: {dist_dir.absolute()}")
else:
    print("❌ Frontend dist directory not found!")
    exit(1)

PORT = 8000

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # Fix MIME type for JS files
        if self.path.endswith('.js'):
            self.send_header('Content-Type', 'text/javascript')
        elif self.path.endswith('.css'):
            self.send_header('Content-Type', 'text/css')
        super().end_headers()
    
    def do_GET(self):
        # Serve index.html for SPA routes
        if not self.path.startswith('/assets/') and '.' not in self.path.split('/')[-1]:
            self.path = '/index.html'
        return super().do_GET()

with socketserver.TCPServer(("0.0.0.0", PORT), MyHTTPRequestHandler) as httpd:
    print(f"🚀 HTTP Server running on port {PORT}")
    print(f"📱 Open: http://localhost:{PORT}")
    httpd.serve_forever()