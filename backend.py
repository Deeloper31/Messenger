# whatsapp_backend.py
import http.server
import socketserver
import urllib.parse
import json
import os

PORT = int(os.environ.get("PORT", 5000))  # Render sets PORT automatically

# ---------- IN-MEMORY DATA ----------
data = {
    "users": [],
    "contacts": [],
    "groups": [],
    "messages": []
}

# ---------- HELPER FUNCTIONS ----------
def parse_post(body):
    """Parse URL-encoded POST body into dict"""
    return dict(urllib.parse.parse_qsl(body))

def send_json(handler, obj):
    """Send JSON response"""
    resp = json.dumps(obj).encode("utf-8")
    handler.send_response(200)
    handler.send_header("Content-Type", "application/json")
    handler.send_header("Content-Length", str(len(resp)))
    handler.end_headers()
    handler.wfile.write(resp)

# ---------- HTTP REQUEST HANDLER ----------
class WhatsAppHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        if path == "/get_contacts":
            username = query.get("username", [""])[0]
            contacts = [c for c in data["contacts"] if c["owner"] == username]
            send_json(self, contacts)

        elif path == "/get_groups":
            username = query.get("username", [""])[0]
            groups = [g for g in data["groups"] if username in g["members"]]
            send_json(self, groups)

        elif path == "/get_messages":
            username = query.get("username", [""])[0]
            contact = query.get("contact", [""])[0]
            msgs = [m for m in data["messages"] if (m["from"]==username and m["to"]==contact) or (m["from"]==contact and m["to"]==username)]
            send_json(self, msgs)

        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Not Found")

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode()
        params = parse_post(body)
        path = self.path

        if path == "/signup":
            username = params.get("username", "")
            password = params.get("password", "")
            if any(u["username"] == username for u in data["users"]):
                send_json(self, {"status":"error","message":"Username exists"})
            else:
                data["users"].append({"username":username,"password":password})
                send_json(self, {"status":"success"})

        elif path == "/login":
            username = params.get("username", "")
            password = params.get("password", "")
            user = next((u for u in data["users"] if u["username"]==username), None)
            if user and user["password"] == password:
                send_json(self, {"status":"success"})
            elif not user:
                send_json(self, {"status":"signup"})
            else:
                send_json(self, {"status":"error","message":"Invalid Password"})

        elif path == "/add_contact":
            owner = params.get("owner", "")
            contact = params.get("contact", "")
            if not any(u["username"] == contact for u in data["users"]):
                send_json(self, {"status":"error","message":"User does not exist"})
                return
            if not any(c for c in data["contacts"] if c["owner"]==owner and c["contact_username"]==contact):
                data["contacts"].append({"owner":owner,"contact_username":contact})
            send_json(self, {"status":"success"})

        elif path == "/create_group":
            owner = params.get("owner","")
            group_name = params.get("group_name","")
            members = params.get("members","").split(",") if "members" in params else []
            if not any(g["group_name"]==group_name for g in data["groups"]):
                data["groups"].append({"group_name":group_name,"members":members,"messages":[]})
            send_json(self, {"status":"success"})

        elif path == "/send_message":
            from_user = params.get("from","")
            to_user = params.get("to","")
            message = params.get("message","")
            data["messages"].append({"from":from_user,"to":to_user,"message":message})
            send_json(self, {"status":"success"})

        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Not Found")

# ---------- SERVER ----------
with socketserver.ThreadingTCPServer(("", PORT), WhatsAppHandler) as httpd:
    print(f"Server running on port {PORT}")
    httpd.serve_forever()e","application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

if __name__=="__main__":
    os.chdir(".")  # Make sure paths are correct
    server = HTTPServer(("", PORT), WhatsAppHandler)
    print(f"Server running on http://127.0.0.1:{PORT}")
    server.serve_forever()