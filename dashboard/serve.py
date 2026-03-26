#!/usr/bin/env python3
"""Simple HTTP server for the AI conversation review dashboard."""
import http.server
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))
print("Dashboard: http://localhost:8080")
print("Via Tailscale: http://100.118.179.9:8080")
http.server.HTTPServer(("0.0.0.0", 8080), http.server.SimpleHTTPRequestHandler).serve_forever()
