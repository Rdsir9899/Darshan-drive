from http.server import HTTPServer, BaseHTTPRequestHandler
import os, json, datetime
from urllib.parse import unquote_plus, parse_qs, urlparse
SAVE_FOLDER = "uploads"
os.makedirs(SAVE_FOLDER, exist_ok=True)
PASSWORD = "ram29"
FOLDERS = ["Ghar", "New 2027", "Family", "Marriage", "Dosto", "Others"]
WALLPAPER = "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=800"
def load_json(name):
    try:
        return json.load(open(name))
    except:
        return {}
def save_json(name, data):
    json.dump(data, open(name, 'w'))
def get_date(fpath):
    try:
        t = os.path.getmtime(fpath)
        return datetime.datetime.fromtimestamp(t).strftime("%d %b %Y, %I:%M %p")
    except:
        return ""
class MeraCloud(BaseHTTPRequestHandler):
    def is_login(self):
        c = self.headers.get('Cookie', '')
        return 'login=ok' in c
    def is_dark(self):
        c = self.headers.get('Cookie', '')
        return 'theme=dark' in c
    def theme(self):
        if self.is_dark():
            return ("#121212", "#1e1e1e", "white", "#aaa", "#333")
        else:
            return ("#f1f3f4", "white", "black", "grey", "#dadce0")
    def do_GET(self):
        q = parse_qs(urlparse(self.path).query)
        cur = q.get('folder', [''])[0]
        BG, CARD, TC, GC, BORD = self.theme()
        DARK_BTN = "☀️" if self.is_dark() else "🌙"
        DARK_LINK = "/light" if self.is_dark() else "/dark"
        FOOTER = '<div style="display:flex;justify-content:space-between;align-items:center;background:' + CARD + ';color:' + GC + ';padding:12px 15px;margin-top:20px;border-top:1px solid ' + BORD + ';font-size:12px;"><span>© 2026 Darshan Gallery. All Rights Reserved.</span><span style="text-align:right;font-weight:bold;color:' + TC + ';">Managed by RD</span></div>'
        if self.path == "/dark":
            self.send_response(302)
            self.send_header('Set-Cookie', 'theme=dark; Path=/')
            ref = self.headers.get('Referer', '/public')
            self.send_header('Location', ref)
            self.end_headers()
            return
        if self.path == "/light":
            self.send_response(302)
            self.send_header('Set-Cookie', 'theme=light; Path=/')
            ref = self.headers.get('Referer', '/public')
            self.send_header('Location', ref)
            self.end_headers()
            return
        if self.path == "/logout":
            self.send_response(302)
            self.send_header('Set-Cookie', 'login=; Path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT')
            self.send_header('Location', '/')
            self.end_headers()
            return
        if self.path.startswith("/like/"):
            fname = self.path.replace("/like/", "")
            folder = q.get('folder', ['Ghar'])[0]
            likes = load_json("likes.json")
            likes[fname] = likes.get(fname, 0) + 1
            save_json("likes.json", likes)
            self.send_response(302)
            self.send_header('Location', '/public?folder=' + folder)
            self.end_headers()
            return
        if self.path.startswith("/delete/"):
            fname = self.path.replace("/delete/", "")
            fpath = os.path.join(SAVE_FOLDER, fname)
            if os.path.exists(fpath):
                os.remove(fpath)
            self.send_response(302)
            self.send_header('Location', '/?folder=Ghar')
            self.end_headers()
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
        if self.path.startswith("/public"):
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            likes = load_json("likes.json")
            views = load_json("views.json")
            if cur == "":
                cards = ""
                for fo in FOLDERS:
                    files = os.listdir(SAVE_FOLDER)
                    cnt = 0
                    cover = ""
                    for f in files:
                        if f.startswith(fo + "__"):
                            cnt = cnt + 1
                            cover = f
                    img = '<img src="/photo/' + cover + '" style="width:100%;height:150px;object-fit:cover;border-radius:10px;">' if cover != "" else '<div style="height:150px;background:#dadce0;border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:40px;">📸</div>'
                    cards = cards + '<a href="/public?folder=' + fo + '" style="text-decoration:none;color:' + TC + ';"><div style="background:' + CARD + ';padding:12px;border-radius:12px;margin-bottom:14px;">' + img + '<h3 style="margin:8px 0px 2px 0px;">' + fo + '</h3><p style="margin:0px;color:' + GC + ';">' + str(cnt) + ' Photos - Dekhne ke liye dabao</p></div></a>'
                h = '<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><body style="font-family:sans-serif;background:' + BG + ';color:' + TC + ';padding:0px;margin:0px;text-align:center;"><div style="background-image:url(' + WALLPAPER + ');background-size:cover;background-position:center;padding:45px 15px;color:white;"><h1 style="margin:0px;text-shadow:2px 2px 5px black;">Darshan Gallery</h1><p style="text-shadow:1px 1px 3px black;">Apni Yaadein, Ek Jagah</p><a href="/public" style="background:white;color:black;padding:8px 14px;border-radius:50%;text-decoration:none;font-weight:bold;font-size:18px;">🏠</a> <a href="' + DARK_LINK + '" style="background:#333;color:white;padding:8px 14px;border-radius:50%;text-decoration:none;font-weight:bold;font-size:18px;">' + DARK_BTN + '</a></div><div style="padding:15px;"><h2>Hamari Gallery</h2>' + cards + '</div>' + FOOTER + '</body>'
                self.wfile.write(h.encode('utf-8'))
                return
            files = os.listdir(SAVE_FOLDER)
            btns = ""
            for fo in FOLDERS:
                col = "#4285F4" if fo == cur else CARD
                tcol = "white" if fo == cur else TC
                btns = btns + '<a href="/public?folder=' + fo + '" style="background:' + col + ';color:' + tcol + ';padding:8px 14px;border-radius:20px;text-decoration:none;margin:3px;display:inline-block;">' + fo + '</a>'
            cards = ""
            count = 0
            for f in files:
                if not f.startswith(cur + "__"):
                    continue
                count = count + 1
                views[f] = views.get(f, 0) + 1
                show = f.replace(cur + "__", "")
                lk = likes.get(f, 0)
                vw = views.get(f, 0)
                dt = get_date(os.path.join(SAVE_FOLDER, f))
                cards = cards + '<div style="background:' + CARD + ';padding:10px;border-radius:12px;margin-bottom:12px;"><img src="/photo/' + f + '" style="width:100%;border-radius:10px;"><p><b>' + show + '</b></p><p style="color:' + GC + ';font-size:12px;margin:2px;">📅 ' + dt + '</p><p style="color:' + GC + ';font-size:13px;">👁️ Views: ' + str(vw) + ' | ❤️ Likes: ' + str(lk) + '</p><a href="/like/' + f + '?folder=' + cur + '" style="background:#FF4081;color:white;padding:8px 16px;border-radius:20px;text-decoration:none;display:inline-block;">❤️ Like Karo</a> <a href="/photo/' + f + '" download style="background:#34A853;color:white;padding:8px 16px;border-radius:20px;text-decoration:none;display:inline-block;">Download</a></div>'
            save_json("views.json", views)
            if count == 0:
                cards = "<p>Isme abhi koi photo nahi hai.</p>"
            h = '<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><body style="font-family:sans-serif;background:' + BG + ';color:' + TC + ';padding:0px;margin:0px;text-align:center;"><div style="background-image:url(' + WALLPAPER + ');background-size:cover;background-position:center;padding:35px 15px;color:white;"><h1 style="margin:0px;text-shadow:2px 2px 5px black;">Darshan Gallery</h1><p style="text-shadow:1px 1px 3px black;">Like Karo, Dekho Kitne Logo Ne Dekha!</p><a href="/public" style="background:white;color:black;padding:8px 14px;border-radius:50%;text-decoration:none;font-weight:bold;font-size:18px;">🏠</a> <a href="' + DARK_LINK + '" style="background:#333;color:white;padding:8px 14px;border-radius:50%;text-decoration:none;font-weight:bold;font-size:18px;">' + DARK_BTN + '</a></div><div style="padding:15px;"><div style="margin-bottom:12px;">' + btns + '</div><h3>' + cur + ' (' + str(count) + ')</h3>' + cards + '</div>' + FOOTER + '</body>'
            self.wfile.write(h.encode('utf-8'))
            return
        if not self.is_login():
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            h = '<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><body style="font-family:sans-serif;background:' + BG + ';color:' + TC + ';padding:0px;margin:0px;text-align:center;"><div style="background-image:url(' + WALLPAPER + ');background-size:cover;background-position:center;padding:45px 15px;color:white;"><h1 style="margin:0px;text-shadow:2px 2px 5px black;">Darshan Drive</h1><p style="text-shadow:1px 1px 3px black;">Apni Saari Photos Ek Jagah</p></div><div style="padding:20px;"><div style="background:' + CARD + ';padding:20px;border-radius:12px;max-width:300px;margin:auto;"><h3>Login Karo</h3><form method="POST" action="/login"><input type="password" name="pass" placeholder="Password" style="padding:10px;width:90%;border-radius:8px;"><br><br><input type="submit" value="Login" style="background:#4285F4;color:white;border:none;padding:10px 25px;border-radius:8px;"></form></div><br><a href="/public" style="background:#34A853;color:white;padding:10px 18px;border-radius:8px;text-decoration:none;">Public Gallery Dekho</a> <a href="' + DARK_LINK + '" style="background:#333;color:white;padding:10px 14px;border-radius:50%;text-decoration:none;font-size:18px;">' + DARK_BTN + '</a></div>' + FOOTER + '</body>'
            self.wfile.write(h.encode('utf-8'))
            return
        if cur == "":
            cur = "Ghar"
        files = os.listdir(SAVE_FOLDER)
        folder_btns = ""
        for fo in FOLDERS:
            col = "#4285F4" if fo == cur else CARD
            tcol = "white" if fo == cur else TC
            folder_btns = folder_btns + '<a href="/?folder=' + fo + '" style="background:' + col + ';color:' + tcol + ';padding:8px 14px;border-radius:20px;text-decoration:none;margin:3px;display:inline-block;">' + fo + '</a>'
        opt = ""
        for fo in FOLDERS:
            sel = "selected" if fo == cur else ""
            opt = opt + '<option ' + sel + '>' + fo + '</option>'
        cards = ""
        count = 0
        likes = load_json("likes.json")
        views = load_json("views.json")
        for f in files:
            if not f.startswith(cur + "__"):
                continue
            count = count + 1
            show = f.replace(cur + "__", "")
            lk = likes.get(f, 0)
            vw = views.get(f, 0)
            dt = get_date(os.path.join(SAVE_FOLDER, f))
            cards = cards + '<div style="background:' + CARD + ';padding:10px;border-radius:12px;margin-bottom:12px;"><img src="/photo/' + f + '" style="width:100%;border-radius:10px;"><p><b>' + show + '</b></p><p style="color:' + GC + ';font-size:12px;">📅 ' + dt + ' | 👁️ ' + str(vw) + ' | ❤️ ' + str(lk) + '</p><a href="/photo/' + f + '" download style="background:#4285F4;color:white;padding:8px 14px;border-radius:8px;text-decoration:none;">Download</a><a href="/delete/' + f + '" onclick="return confirm(' + chr(39) + 'Pakka delete?' + chr(39) + ')" style="background:red;color:white;padding:8px 14px;border-radius:8px;text-decoration:none;margin-left:8px;">Delete</a></div>'
        if count == 0:
            cards = "<p>Is folder me abhi koi photo nahi hai.</p>"
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        h = '<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><body style="font-family:sans-serif;background:' + BG + ';color:' + TC + ';padding:0px;margin:0px;"><div style="background-image:url(' + WALLPAPER + ');background-size:cover;background-position:center;padding:30px 15px;color:white;text-align:center;"><h1 style="margin:0px;text-shadow:2px 2px 5px black;">Darshan Drive</h1><br><a href="/" style="background:white;color:black;padding:8px 14px;border-radius:50%;text-decoration:none;font-weight:bold;font-size:18px;">🏠</a> <a href="/public" style="background:#34A853;color:white;padding:8px 18px;border-radius:20px;text-decoration:none;font-weight:bold;">Public Gallery</a> <a href="' + DARK_LINK + '" style="background:#333;color:white;padding:8px 14px;border-radius:50%;text-decoration:none;font-weight:bold;font-size:18px;">' + DARK_BTN + '</a></div><div style="padding:15px;"><p style="text-align:right;"><a href="/logout" style="background:red;color:white;padding:8px 14px;border-radius:8px;text-decoration:none;">Logout</a></p><div style="text-align:center;margin-bottom:12px;">' + folder_btns + '</div><div style="background:' + CARD + ';padding:15px;border-radius:12px;text-align:center;"><form method="POST" enctype="multipart/form-data" action="/upload"><select name="folder" style="padding:8px;border-radius:8px;">' + opt + '</select><br><br><input type="file" name="photo"><br><br><input type="submit" value="Upload Karo" style="background:#34A853;color:white;border:none;padding:10px 20px;border-radius:8px;"></form></div><h3>' + cur + ' Folder (' + str(count) + ')</h3>' + cards + '<br><hr><p style="text-align:center;">Public Link: <b>darshan-drive.onrender.com/public</b></p></div>' + FOOTER + '</body>'
        self.wfile.write(h.encode('utf-8'))
    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        if self.path == "/login":
            data = self.rfile.read(length)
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
                data = self.rfile.read(length)
                ctype = self.headers.get('Content-Type', '')
                b = ctype.split('boundary=')[1].encode()
                parts = data.split(b'--' + b)
                folder = "Ghar"
                filename = "photo.jpg"
                file_data = b""
                for p in parts:
                    if b'name="folder"' in p:
                        v = p.split(b'\r\n\r\n', 1)[1].strip().split(b'\r\n')[0]
                        folder = v.decode().strip()
                    if b'name="photo"' in p:
                        h_end = p.find(b'\r\n\r\n')
                        head = p[:h_end].decode(errors='ignore')
                        if 'filename="' in head:
                            filename = head.split('filename="')[1].split('"')[0]
                            filename = os.path.basename(filename) or "photo.jpg"
                        file_data = p[h_end+4:]
                        if file_data.endswith(b'\r\n'):
                            file_data = file_data[:-2]
                if folder not in FOLDERS:
                    folder = "Ghar"
                open(os.path.join(SAVE_FOLDER, folder + "__" + filename), 'wb').write(file_data)
                msg = "<meta charset='utf-8'><h2>Ho Gaya! " + folder + " me gaya - " + filename + "</h2><a href='/?folder=" + folder + "'>Drive me Dekho</a>"
            except Exception as e:
                msg = "<meta charset='utf-8'><h2>Gadbad: " + str(e) + "</h2><a href='/'>Wapas</a>"
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(msg.encode('utf-8'))
            return
PORT = int(os.environ.get("PORT", 8080))
print("Drive chal raha hai")
HTTPServer(('0.0.0.0', PORT), MeraCloud).serve_forever()
