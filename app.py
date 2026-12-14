from http.server import HTTPServer, BaseHTTPRequestHandler
import os
from urllib.parse import unquote_plus
SAVE_FOLDER = "uploads"
os.makedirs(SAVE_FOLDER, exist_ok=True)
PASSWORD = "ram29"
class MeraCloud(BaseHTTPRequestHandler):
    def is_login(self):
        c = self.headers.get('Cookie', '')
        return 'login=ok' in c
    def do_GET(self):
        if self.path == "/logout":
            self.send_response(302)
            self.send_header('Set-Cookie', 'login=; Path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT')
            self.send_header('Location', '/')
            self.end_headers()
            return
        if self.path.startswith("/delete/"):
            fname = self.path.replace("/delete/", "")
            fpath = os.path.join(SAVE_FOLDER, fname)
            if os.path.exists(fpath):
                os.remove(fpath)
            self.send_response(302)
            self.send_header('Location', '/')
            self.end_headers()
            return
        if not self.is_login():
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            h = '<meta charset="utf-8"><body style="font-family:sans-serif;background:#f1f3f4;padding:20px;text-align:center;"><h1>Darshan Drive</h1><div style="background:white;padding:20px;border-radius:12px;max-width:300px;margin:auto;"><h3>Login Karo</h3><form method="POST" action="/login"><input type="password" name="pass" placeholder="Password" style="padding:10px;width:90%;border-radius:8px;"><br><br><input type="submit" value="Login" style="background:#4285F4;color:white;border:none;padding:10px 25px;border-radius:8px;"></form></div></body>'
            self.wfile.write(h.encode('utf-8'))
            return
        if self.path.startswith("/photo/"):
            fname = self.path.replace("/photo/", "")
            fpath = os.path.join(SAVE_FOLDER, fname)
            if os.path.exists(fpath):
                self.send_response(200)
                self.send_header('Content-type', 'image/jpeg')
                self.end_headers()
                self.wfile.write(open(fpath, 'rb').read())
                return
        files = os.listdir(SAVE_FOLDER)
        cards = ""
        for f in files:
            cards = cards + '<div style="background:white;padding:10px;border-radius:12px;margin-bottom:12px;"><img src="/photo/' + f + '" style="width:100%;border-radius:10px;"><p><b>' + f + '</b></p><a href="/photo/' + f + '" download style="background:#4285F4;color:white;padding:8px 14px;border-radius:8px;text-decoration:none;">Download</a><a href="/delete/' + f + '" onclick="return confirm(' + chr(39) + 'Pakka delete?' + chr(39) + ')" style="background:red;color:white;padding:8px 14px;border-radius:8px;text-decoration:none;margin-left:8px;">Delete</a></div>'
        if len(files) == 0:
            cards = "<p>Abhi koi photo nahi hai.</p>"
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        h = '<meta charset="utf-8"><body style="font-family:sans-serif;background:#f1f3f4;padding:15px;"><p style="text-align:right;"><a href="/logout" style="background:red;color:white;padding:8px 14px;border-radius:8px;text-decoration:none;">Logout</a></p><h1 style="text-align:center;">Darshan Drive</h1><div style="background:white;padding:15px;border-radius:12px;text-align:center;"><form method="POST" enctype="multipart/form-data" action="/upload"><input type="file" name="photo"><br><br><input type="submit" value="Upload Karo" style="background:#34A853;color:white;border:none;padding:10px 20px;border-radius:8px;"></form></div><h3>Photos (' + str(len(files)) + ')</h3>' + cards + '</body>'
        self.wfile.write(h.encode('utf-8'))
    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        data = self.rfile.read(length)
        if self.path == "/login":
            if PASSWORD in unquote_plus(data.decode()):
                self.send_response(302)
                self.send_header('Set-Cookie', 'login=ok; Path=/')
                self.send_header('Location', '/')
                self.end_headers()
            else:
                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                self.wfile.write("<meta charset='utf-8'><h2>Galat Password!</h2><a href='/'>Dobara Try Karo</a>".encode('utf-8'))
            return
        if self.path == "/upload":
            try:
                start = data.find(b'filename="') + 10
                end = data.find(b'"', start)
                filename = data[start:end].decode()
                header_end = data.find(b'\r\n\r\n', end) + 4
                file_end = data.rfind(b'\r\n--')
                file_data = data[header_end:file_end]
                open(os.path.join(SAVE_FOLDER, filename), 'wb').write(file_data)
                msg = "<meta charset='utf-8'><h2>Ho Gaya! " + filename + "</h2><a href='/'>Drive me Dekho</a>"
            except Exception as e:
                msg = "<meta charset='utf-8'><h2>Gadbad</h2><a href='/'>Wapas</a>"
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(msg.encode('utf-8'))
            return
PORT = int(os.environ.get("PORT", 8080))
print("Drive chal raha hai")
HTTPServer(('0.0.0.0', PORT), MeraCloud).serve_forever()
