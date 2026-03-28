#!/usr/bin/env python3
"""Mock REST API server for testing."""
import sys, json, os
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime

DATA = {}

class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body):
        self.send_response(code)
        self.send_header('Content-Type','application/json')
        self.send_header('Access-Control-Allow-Origin','*')
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())
    def do_GET(self):
        path = self.path.strip('/')
        parts = path.split('/')
        col = parts[0] if parts else ''
        if not col: self._send(200,{'collections':list(DATA.keys()),'time':datetime.now().isoformat()}); return
        if col not in DATA: self._send(404,{'error':'not found'}); return
        if len(parts) > 1:
            items = [i for i in DATA[col] if str(i.get('id'))==parts[1]]
            self._send(200, items[0] if items else {'error':'not found'})
        else:
            self._send(200, DATA[col])
    def do_POST(self):
        col = self.path.strip('/')
        length = int(self.headers.get('Content-Length',0))
        body = json.loads(self.rfile.read(length)) if length else {}
        DATA.setdefault(col,[])
        body['id'] = len(DATA[col])+1
        body['created'] = datetime.now().isoformat()
        DATA[col].append(body)
        self._send(201, body)
    def do_DELETE(self):
        parts = self.path.strip('/').split('/')
        if len(parts)==2 and parts[0] in DATA:
            DATA[parts[0]] = [i for i in DATA[parts[0]] if str(i.get('id'))!=parts[1]]
            self._send(200,{'deleted':parts[1]})
        else: self._send(404,{'error':'not found'})
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin','*')
        self.send_header('Access-Control-Allow-Methods','GET,POST,PUT,DELETE,OPTIONS')
        self.send_header('Access-Control-Allow-Headers','Content-Type')
        self.end_headers()
    def log_message(self,fmt,*args): print(f"[{datetime.now():%H:%M:%S}] {fmt%args}")

if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    if len(sys.argv) > 2:
        DATA.update(json.load(open(sys.argv[2])))
        print(f"Loaded {sum(len(v) for v in DATA.values())} records")
    print(f"Mock API on http://localhost:{port}")
    HTTPServer(('',port), Handler).serve_forever()
