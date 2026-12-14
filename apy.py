from http.server import HTTPServer, BaseHTTPRequestHandler
import os
from urllib.parse import unquote_plus
SAVE_FOLDER = "uploads"
os.makedirs(SAVE_FOLDER, exist_ok=True)
PASSWORD = "ram29"
class MeraCloud(BaseHTTPRequestHandler):
    def is_login(self):
        cookie = self.headers.get('Cookie', '')
        return 'login=ok' in cookie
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
            html = """<meta charset="utf-8"><body style="font-family:sans-serif; background:#f1f3f4; padding:20px; text-align:center;"><h1>Darshan Drive</h1><div style="background:white; padding:20px; border-radius:12px; max-width:300px; margin:auto;"><h3>Login Karo</h3><form method="POST" action="/login"><input type="password" name="pass" placeholder="Password likho" style="padding:10px; width:90%; border-radius:8px;"><br><br><input type="submit" value="Login" style="background:#4285F4; color:white; border:none; padding:10px 25px; border-radius:8px;"></form></div></body>"""
            self.wfile.write(html.encode('utf-8'))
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
            cards += f"""<div style="background:white; padding:10px; border-radius:12px; margin-bottom:12px;"><img src="/photo/{f}" style="width:100%; border-radius:10px;"><p><b>{f}</b></p><a href="/photo/{f}" download style="background:#4285F4; color:white; padding:8px 14px; border-radius:8px; text-decoration:none;">Download</a><a href="/delete/{f}" onclick="return confirm('Pakka delete karna hai?')" style="background:red; color:white; padding:8px 14px; border-radius:8px; text-decoration:none; margin-left:8px;">Delete</a></div>"""
        if not files:
            cards = "<p>Abhi koi photo nahi hai.</p>"
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        html = f"""<meta charset="utf-8"><body style="font-family:sans-serif; background:#f1f3f4; padding:15px;"><p style="text-align:right;"><a href="/logout" style="background:red; color:white; padding:8px 14px; border-radius:8px
