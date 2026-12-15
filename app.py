from http.server import HTTPServer, BaseHTTPRequestHandler
import os, json, datetime, shutil, urllib.request, urllib.parse
from urllib.parse import unquote_plus, parse_qs, urlparse
SAVE_FOLDER = "uploads"
TRASH_FOLDER = "trash"
os.makedirs(SAVE_FOLDER, exist_ok=True)
os.makedirs(TRASH_FOLDER, exist_ok=True)
PASSWORD = "ram29"
FOLDERS = ["Ghar", "New 2027", "Family", "Marriage", "Dosto", "Others"]
ICONS = {"Ghar": "🏠", "New 2027": "✨", "Family": "👨‍👩‍👧‍👦", "Marriage": "💍", "Dosto": "🤝", "Others": "🗂️"}
WALLPAPER = "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=800"
MUSIC_URL = "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3"
SITE_URL = "https://darshan-drive.onrender.com"
CLOUD_NAME = "o6grse1l"
UPLOAD_PRESET = "darshan"
SEO = '<meta name="google-site-verification" content="NEn34BkCRlsZc8_5B_plsNQCAB6t0GVBSImUxrvrL4E" /><title>Darshan Gallery RD - Apni Yaadein, Ek Jagah | Darshan Drive Gallery</title><meta name="description" content="Darshan Gallery RD - Ramdarshan Bishnoi ki personal photo gallery. Ghar, Family, Marriage, Dosto ki yaadein, photos, likes aur views ke saath. Darshan Drive Gallery."><meta name="keywords" content="Darshan Gallery, Darshan Drive Gallery, Ramdarshan Bishnoi, Darshan Gallery RD, Darshan Drive, Bishnoi Gallery"><meta name="author" content="Ramdarshan Bishnoi"><meta name="robots" content="index, follow"><link rel="canonical" href="https://darshan-drive.onrender.com/"><meta property="og:title" content="Darshan Gallery RD - Apni Yaadein"><meta property="og:description" content="Ghar, Family, Marriage ki saari yaadein ek jagah. Darshan Gallery RD."><meta property="og:image" content="https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=800"><meta property="og:url" content="https://darshan-drive.onrender.com/"><meta property="og:type" content="website">'
DESKTOP_CSS = '<style>.wrap{max-width:1100px;margin:auto;padding:15px;} .grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;} .grid2{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;} @media(max-width:800px){.grid,.grid2{grid-template-columns:repeat(2,1fr);}} @media(max-width:500px){.grid,.grid2{grid-template-columns:repeat(2,1fr);gap:10px;}} #menu{display:none;position:fixed;top:0;left:0;width:230px;height:100%;background:white;color:black;z-index:999;padding:20px;box-shadow:2px 0 10px rgba(0,0,0,0.3);text-align:left;} #menu a{display:block;padding:12px 8px;border-bottom:1px solid #eee;color:black;text-decoration:none;font-size:16px;} .topbar{position:sticky;top:0;z-index:998;background:white;display:flex;align-items:center;gap:12px;padding:10px 12px;box-shadow:0 1px 5px rgba(0,0,0,0.1);}</style><script>function tog(){var m=document.getElementById("menu");m.style.display=m.style.display=="block"?"none":"block";}function clo(){document.getElementById("menu").style.display="none";}</script>'
def load_json(name):
    try:
        return json.load(open(name))
    except:
        return {}
def save_json(name, data):
    json.dump(data, open(name, 'w'))
def load_cloud():
    d = load_json("cloud_photos.json")
    return d if isinstance(d, list) else []
def save_cloud(data):
    save_json("cloud_photos.json", data)
def get_date(fpath):
    try:
        t = os.path.getmtime(fpath)
        return datetime.datetime.fromtimestamp(t).strftime("%d %b %Y, %I:%M %p")
    except:
        return ""
def upload_to_cloudinary(file_data, filename, folder):
    try:
        boundary = "----DarshanGallery1234"
        body = b""
        body += ("--" + boundary + "\r\nContent-Disposition: form-data; name=\"upload_preset\"\r\n\r\n" + UPLOAD_PRESET + "\r\n").encode()
        body += ("--" + boundary + "\r\nContent-Disposition: form-data; name=\"folder\"\r\n\r\n" + folder + "\r\n").encode()
        body += ("--" + boundary + "\r\nContent-Disposition: form-data; name=\"file\"; filename=\"" + filename + "\"\r\nContent-Type: image/jpeg\r\n\r\n").encode()
        body += file_data + ("\r\n--" + boundary + "--\r\n").encode()
        req = urllib.request.Request("https://api.cloudinary.com/v1_1/" + CLOUD_NAME + "/image/upload", data=body, headers={"Content-Type": "multipart/form-data; boundary=" + boundary})
        with urllib.request.urlopen(req, timeout=60) as res:
            j = json.loads(res.read().decode())
            return j.get("secure_url", "")
    except Exception as e:
        print("Cloudinary Error:", e)
        return ""
def navbar(DARK_LINK, DARK_BTN):
    links = ""
    for fo in FOLDERS:
        links = links + '<a href="/?folder=' + fo + '" onclick="clo()">' + ICONS.get(fo, "🗂️") + ' ' + fo + '</a>'
    return '<div class="topbar"><span onclick="tog()" style="font-size:24px;cursor:pointer;">☰</span><a href="/" style="font-size:22px;text-decoration:none;">🏠</a><b style="font-size:17px;flex:1;text-align:left;">Darshan Gallery</b><a href="' + DARK_LINK + '" style="font-size:20px;text-decoration:none;">' + DARK_BTN + '</a></div><div id="menu"><div style="display:flex;justify-content:space-between;align-items:center;"><b>🗂️ Folders</b><span onclick="clo()" style="font-size:22px;cursor:pointer;">✖</span></div><hr><a href="/" onclick="clo()">🏠 Home - Sab Folder</a>' + links + '<a href="/admin" onclick="clo()">🔐 Admin</a></div>'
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
    def stats_bar(self, BG, CARD, TC):
        files = [f for f in os.listdir(SAVE_FOLDER) if "__" in f]
        cloud = load_cloud()
        total_photos = len(files) + len(cloud)
        likes = load_json("likes.json")
        views = load_json("views.json")
        total_like = sum(likes.values()) if isinstance(likes, dict) else 0
        total_view = sum(views.values()) if isinstance(views, dict) else 0
        return '<div style="background:' + CARD + ';margin:12px auto;max-width:1100px;padding:12px;border-radius:12px;display:flex;justify-content:space-around;text-align:center;"><div><b style="font-size:18px;">📸 ' + str(total_photos) + '</b><br><span style="font-size:12px;color:grey;">Photos</span></div><div><b style="font-size:18px;">👁️ ' + str(total_view) + '</b><br><span style="font-size:12px;color:grey;">Views</span></div><div><b style="font-size:18px;">❤️ ' + str(total_like) + '</b><br><span style="font-size:12px;color:grey;">Likes</span></div></div>'
    def music_bar(self):
        return '<div style="text-align:center;margin:10px;"><audio id="myaudio" src="' + MUSIC_URL + '" loop></audio><button onclick="var a=document.getElementById(\'myaudio\');if(a.paused){a.play();this.innerHTML=\'⏸️\';}else{a.pause();this.innerHTML=\'🎵\';}" style="background:#9C27B0;color:white;border:none;padding:10px 14px;border-radius:50%;font-size:20px;">🎵</button></div>'
    def do_HEAD(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
    def do_GET(self):
        q = parse_qs(urlparse(self.path).query)
        cur = q.get('folder', [''])[0]
        BG, CARD, TC, GC, BORD = self.theme()
        DARK_BTN = "☀️" if self.is_dark() else "🌙"
        DARK_LINK = "/light" if self.is_dark() else "/dark"
        FOOTER = '<div style="display:flex;justify-content:space-between;align-items:center;background:' + CARD + ';color:' + GC + ';padding:12px 15px;margin-top:20px;border-top:1px solid ' + BORD + ';font-size:12px;max-width:1100px;margin-left:auto;margin-right:auto;"><span>© 2026 Darshan Gallery. All Rights Reserved.</span><span style="text-align:right;font-weight:bold;color:' + TC + ';">Managed by RD</span></div>'
        META_APP = '<meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Darshan Gallery"><meta name="theme-color" content="#4285F4"><link rel="manifest" href="/manifest.json"><link rel="icon" href="https://cdn-icons-png.flaticon.com/512/1160/1160358.png"><link rel="apple-touch-icon" href="https://cdn-icons-png.flaticon.com/512/1160/1160358.png">'
        HEAD = '<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">' + SEO + META_APP + DESKTOP_CSS + '</head>'
        NAV = navbar(DARK_LINK, DARK_BTN)
        if self.path == "/robots.txt":
            self.send_response(200)
            self.send_header('Content-type', 'text/plain')
            self.end_headers()
            self.wfile.write(b'User-agent: *\nAllow: /\nSitemap: https://darshan-drive.onrender.com/sitemap.xml')
            return
        if self.path == "/sitemap.xml":
            self.send_response(200)
            self.send_header('Content-type', 'application/xml')
            self.end_headers()
            urls = '<url><loc>' + SITE_URL + '/</loc></url>'
            for fo in FOLDERS:
                urls = urls + '<url><loc>' + SITE_URL + '/?folder=' + fo.replace(' ','%20') + '</loc></url>'
            self.wfile.write(('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + urls + '</urlset>').encode())
            return
        if self.path == "/manifest.json":
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(b'{"name":"Darshan Gallery RD","short_name":"Darshan Gallery","start_url":"/","display":"standalone","background_color":"#f1f3f4","theme_color":"#4285F4","icons":[{"src":"https://cdn-icons-png.flaticon.com/512/1160/1160358.png","sizes":"512x512","type":"image/png"}]}')
            return
        if self.path == "/dark":
            self.send_response(302)
            self.send_header('Set-Cookie', 'theme=dark; Path=/')
            ref = self.headers.get('Referer', '/')
            self.send_header('Location', ref)
            self.end_headers()
            return
        if self.path == "/light":
            self.send_response(302)
            self.send_header('Set-Cookie', 'theme=light; Path=/')
            ref = self.headers.get('Referer', '/')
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
            if not isinstance(likes, dict):
                likes = {}
            likes[fname] = likes.get(fname, 0) + 1
            save_json("likes.json", likes)
            self.send_response(302)
            self.send_header('Location', '/?folder=' + folder)
            self.end_headers()
            return
        if self.path.startswith("/like_cloud"):
            u = q.get('u', [''])[0]
            folder = q.get('folder', ['Ghar'])[0]
            likes = load_json("likes.json")
            if not isinstance(likes, dict):
                likes = {}
            likes[u] = likes.get(u, 0) + 1
            save_json("likes.json", likes)
            self.send_response(302)
            self.send_header('Location', '/?folder=' + folder)
            self.end_headers()
            return
        if self.path.startswith("/delete/"):
            fname = self.path.replace("/delete/", "")
            fpath = os.path.join(SAVE_FOLDER, fname)
            if os.path.exists(fpath):
                shutil.move(fpath, os.path.join(TRASH_FOLDER, fname))
            self.send_response(302)
            self.send_header('Location', '/admin?folder=Ghar')
            self.end_headers()
            return
        if self.path.startswith("/delete_cloud"):
            u = q.get('u', [''])[0]
            cloud = load_cloud()
            cloud = [c for c in cloud if c.get("url") != u]
            save_cloud(cloud)
            self.send_response(302)
            self.send_header('Location', '/admin?folder=Ghar')
            self.end_headers()
            return
        if self.path.startswith("/restore/"):
            fname = self.path.replace("/restore/", "")
            fpath = os.path.join(TRASH_FOLDER, fname)
            if os.path.exists(fpath):
                shutil.move(fpath, os.path.join(SAVE_FOLDER, fname))
            self.send_response(302)
            self.send_header('Location', '/trash')
            self.end_headers()
            return
        if self.path.startswith("/permanent/"):
            fname = self.path.replace("/permanent/", "")
            fpath = os.path.join(TRASH_FOLDER, fname)
            if os.path.exists(fpath):
                os.remove(fpath)
            self.send_response(302)
            self.send_header('Location', '/trash')
            self.end_headers()
            return
        if self.path.startswith("/trash_photo/"):
            fname = self.path.replace("/trash_photo/", "")
            fpath = os.path.join(TRASH_FOLDER, fname)
            if os.path.exists(fpath):
                self.send_response(200)
                self.send_header('Content-type', 'image/jpeg')
                self.end_headers()
                self.wfile.write(open(fpath, 'rb').read())
                return
        if self.path == "/trash":
            if not self.is_login():
                self.send_response(302)
                self.send_header('Location', '/admin')
                self.end_headers()
                return
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            cards = ""
            for f in os.listdir(TRASH_FOLDER):
                dt = get_date(os.path.join(TRASH_FOLDER, f))
                cards = cards + '<div style="background:' + CARD + ';padding:10px;border-radius:12px;"><img src="/trash_photo/' + f + '" style="width:100%;height:auto;object-fit:contain;border-radius:10px;"><p><b>' + f + '</b></p><p style="font-size:12px;color:' + GC + ';">📅 ' + dt + '</p><a href="/restore/' + f + '" style="background:#34A853;color:white;padding:8px 14px;border-radius:8px;text-decoration:none;">♻️ Wapas Lao</a> <a href="/permanent/' + f + '" onclick="return confirm(\'Pakka hamesha ke liye delete?\')" style="background:red;color:white;padding:8px 14px;border-radius:8px;text-decoration:none;margin-left:8px;">Hamesha Delete</a></div>'
            if cards == "":
                cards = "<p>Trash khali hai. Koi delete ki hui photo nahi hai.</p>"
            h = HEAD + '<body style="font-family:sans-serif;background:' + BG + ';color:' + TC + ';padding:0px;margin:0px;">' + NAV + '<div class="wrap"><h2>🗑️ Recycle Bin</h2><a href="/admin" style="background:#4285F4;color:white;padding:8px 16px;border-radius:20px;text-decoration:none;">⬅️ Wapas Drive Me</a><br><br><div class="grid">' + cards + '</div></div>' + FOOTER + '</body></html>'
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
        if self.path.startswith("/public"):
            self.send_response(301)
            self.send_header('Location', '/' + ('?folder=' + cur if cur else ''))
            self.end_headers()
            return
        if urlparse(self.path).path == "/" or urlparse(self.path).path == "":
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            likes = load_json("likes.json")
            if not isinstance(likes, dict):
                likes = {}
            views = load_json("views.json")
            if not isinstance(views, dict):
                views = {}
            if cur == "":
                cards = ""
                cloud = load_cloud()
                for fo in FOLDERS:
                    files = os.listdir(SAVE_FOLDER)
                    cnt = 0
                    cover = ""
                    for f in files:
                        if f.startswith(fo + "__"):
                            cnt = cnt + 1
                            cover = "/photo/" + f
                    for c in cloud:
                        if c.get("folder") == fo:
                            cnt = cnt + 1
                            if cover == "":
                                cover = c.get("url", "")
                    img = '<img src="' + cover + '" style="width:100%;height:180px;object-fit:cover;border-radius:10px;">' if cover != "" else '<div style="height:180px;background:#dadce0;border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:50px;">' + ICONS.get(fo, "🗂️") + '</div>'
                    cards = cards + '<a href="/?folder=' + fo + '" style="text-decoration:none;color:' + TC + ';"><div style="background:' + CARD + ';padding:10px;border-radius:12px;">' + img + '<h3 style="margin:8px 0px 2px 0px;font-size:16px;">' + ICONS.get(fo, "🗂️") + ' ' + fo + '</h3><p style="margin:0px;color:' + GC + ';font-size:13px;">' + str(cnt) + ' Photos</p></div></a>'
                h = HEAD + '<body style="font-family:sans-serif;background:' + BG + ';color:' + TC + ';padding:0px;margin:0px;text-align:center;">' + NAV + '<div style="background-image:url(' + WALLPAPER + ');background-size:cover;background-position:center;padding:35px 15px;color:white;"><h1 style="margin:0px;text-shadow:2px 2px 5px black;">Darshan Gallery</h1><p style="text-shadow:1px 1px 3px black;font-size:18px;">अपनी यादें, एक जगह</p></div>' + self.stats_bar(BG, CARD, TC) + self.music_bar() + '<div class="wrap"><h2 style="font-size:32px;margin-bottom:15px;">हमारी गैलरी</h2><div class="grid">' + cards + '</div></div>' + FOOTER + '</body></html>'
                self.wfile.write(h.encode('utf-8'))
                return
            files = os.listdir(SAVE_FOLDER)
            cloud = load_cloud()
            btns = ""
            for fo in FOLDERS:
                col = "#4285F4" if fo == cur else CARD
                tcol = "white" if fo == cur else TC
                btns = btns + '<a href="/?folder=' + fo + '" style="background:' + col + ';color:' + tcol + ';padding:8px 14px;border-radius:20px;text-decoration:none;margin:3px;display:inline-block;">' + ICONS.get(fo, "🗂️") + ' ' + fo + '</a>'
            cards = ""
            count = 0
            for c in cloud:
                if c.get("folder") != cur:
                    continue
                count = count + 1
                u = c.get("url", "")
                views[u] = views.get(u, 0) + 1
                lk = likes.get(u, 0)
                vw = views.get(u, 0)
                dt = c.get("date", "")
                eu = urllib.parse.quote(u, safe='')
                cards = cards + '<div style="background:' + CARD + ';padding:10px;border-radius:12px;"><img src="' + u + '" style="width:100%;height:280px;object-fit:cover;border-radius:10px;"><p><b>' + c.get("name", "Photo") + '</b></p><p style="color:' + GC + ';font-size:12px;margin:2px;">📅 ' + dt + ' | ☁️ Cloudinary</p><p style="color:' + GC + ';font-size:13px;">👁️ Views: ' + str(vw) + ' | ❤️ Likes: ' + str(lk) + '</p><a href="/like_cloud?u=' + eu + '&folder=' + cur + '" style="background:#FF4081;color:white;padding:8px 16px;border-radius:20px;text-decoration:none;display:inline-block;">❤️ Like Karo</a> <a href="' + u + '" download style="background:#34A853;color:white;padding:8px 16px;border-radius:20px;text-decoration:none;display:inline-block;">Download</a></div>'
            for f in files:
                if not f.startswith(cur + "__"):
                    continue
                count = count + 1
                views[f] = views.get(f, 0) + 1
                show = f.replace(cur + "__", "")
                lk = likes.get(f, 0)
                vw = views.get(f, 0)
                dt = get_date(os.path.join(SAVE_FOLDER, f))
                cards = cards + '<div style="background:' + CARD + ';padding:10px;border-radius:12px;"><img src="/photo/' + f + '" style="width:100%;height:280px;object-fit:cover;border-radius:10px;"><p><b>' + show + '</b></p><p style="color:' + GC + ';font-size:12px;margin:2px;">📅 ' + dt + '</p><p style="color:' + GC + ';font-size:13px;">👁️ Views: ' + str(vw) + ' | ❤️ Likes: ' + str(lk) + '</p><a href="/like/' + f + '?folder=' + cur + '" style="background:#FF4081;color:white;padding:8px 16px;border-radius:20px;text-decoration:none;display:inline-block;">❤️ Like Karo</a> <a href="/photo/' + f + '" download style="background:#34A853;color:white;padding:8px 16px;border-radius:20px;text-decoration:none;display:inline-block;">Download</a></div>'
            save_json("views.json", views)
            if count == 0:
                cards = "<p>Isme abhi koi photo nahi hai.</p>"
            h = HEAD + '<body style="font-family:sans-serif;background:' + BG + ';color:' + TC + ';padding:0px;margin:0px;text-align:center;">' + NAV + '<div style="background-image:url(' + WALLPAPER + ');background-size:cover;background-position:center;padding:30px 15px;color:white;"><h1 style="margin:0px;text-shadow:2px 2px 5px black;">Darshan Gallery</h1><p style="text-shadow:1px 1px 3px black;">Like Karo, Dekho Kitne Logo Ne Dekha!</p></div>' + self.stats_bar(BG, CARD, TC) + self.music_bar() + '<div class="wrap"><div style="margin-bottom:12px;">' + btns + '</div><h3>' + ICONS.get(cur, "🗂️") + ' ' + cur + ' (' + str(count) + ')</h3><div class="grid2">' + cards + '</div></div>' + FOOTER + '</body></html>'
            self.wfile.write(h.encode('utf-8'))
            return
        if urlparse(self.path).path == "/admin":
            if not self.is_login():
                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                h = HEAD + '<body style="font-family:sans-serif;background:' + BG + ';color:' + TC + ';padding:0px;margin:0px;text-align:center;">' + NAV + '<div style="background-image:url(' + WALLPAPER + ');background-size:cover;background-position:center;padding:35px 15px;color:white;"><h1 style="margin:0px;text-shadow:2px 2px 5px black;">Darshan Gallery</h1><p style="text-shadow:1px 1px 3px black;">अपनी यादें, एक जगह</p></div><div style="padding:20px;"><div style="background:' + CARD + ';padding:20px;border-radius:12px;max-width:400px;margin:auto;"><h3>Login Karo</h3><form method="POST" action="/login"><input type="password" name="pass" placeholder="Password" style="padding:10px;width:90%;border-radius:8px;"><br><br><input type="submit" value="Login" style="background:#4285F4;color:white;border:none;padding:10px 25px;border-radius:8px;"></form></div><br><a href="/" style="background:#34A853;color:white;padding:10px 18px;border-radius:8px;text-decoration:none;">Public Gallery Dekho</a></div>' + FOOTER + '</body></html>'
                self.wfile.write(h.encode('utf-8'))
                return
            if cur == "":
                cur = "Ghar"
            files = os.listdir(SAVE_FOLDER)
            cloud = load_cloud()
            folder_btns = ""
            for fo in FOLDERS:
                col = "#4285F4" if fo == cur else CARD
                tcol = "white" if fo == cur else TC
                folder_btns = folder_btns + '<a href="/admin?folder=' + fo + '" style="background:' + col + ';color:' + tcol + ';padding:8px 14px;border-radius:20px;text-decoration:none;margin:3px;display:inline-block;">' + ICONS.get(fo, "🗂️") + ' ' + fo + '</a>'
            opt = ""
            for fo in FOLDERS:
                sel = "selected" if fo == cur else ""
                opt = opt + '<option ' + sel + '>' + fo + '</option>'
            cards = ""
            count = 0
            likes = load_json("likes.json")
            if not isinstance(likes, dict):
                likes = {}
            views = load_json("views.json")
            if not isinstance(views, dict):
                views = {}
            for c in cloud:
                if c.get("folder") != cur:
                    continue
                count = count + 1
                u = c.get("url", "")
                eu = urllib.parse.quote(u, safe='')
                cards = cards + '<div style="background:' + CARD + ';padding:10px;border-radius:12px;"><img src="' + u + '" style="width:100%;height:250px;object-fit:cover;border-radius:10px;"><p><b>' + c.get("name", "Photo") + ' ☁️ Cloud</b></p><p style="color:' + GC + ';font-size:12px;">👁️ ' + str(views.get(u, 0)) + ' | ❤️ ' + str(likes.get(u, 0)) + '</p><a href="' + u + '" download style="background:#4285F4;color:white;padding:8px 14px;border-radius:8px;text-decoration:none;">Download</a><a href="/delete_cloud?u=' + eu + '" onclick="return confirm(\'Gallery se hatayu? Cloudinary me rahegi\')" style="background:red;color:white;padding:8px 14px;border-radius:8px;text-decoration:none;margin-left:8px;">Delete</a></div>'
            for f in files:
                if not f.startswith(cur + "__"):
                    continue
                count = count + 1
                show = f.replace(cur + "__", "")
                lk = likes.get(f, 0)
                vw = views.get(f, 0)
                dt = get_date(os.path.join(SAVE_FOLDER, f))
                cards = cards + '<div style="background:' + CARD + ';padding:10px;border-radius:12px;"><img src="/photo/' + f + '" style="width:100%;height:250px;object-fit:cover;border-radius:10px;"><p><b>' + show + '</b></p><p style="color:' + GC + ';font-size:12px;">📅 ' + dt + ' | 👁️ ' + str(vw) + ' | ❤️ ' + str(lk) + '</p><a href="/photo/' + f + '" download style="background:#4285F4;color:white;padding:8px 14px;border-radius:8px;text-decoration:none;">Download</a><a href="/delete/' + f + '" onclick="return confirm(' + chr(39) + 'Trash me bheju?' + chr(39) + ')" style="background:red;color:white;padding:8px 14px;border-radius:8px;text-decoration:none;margin-left:8px;">Delete</a></div>'
            if count == 0:
                cards = "<p>Is folder me abhi koi photo nahi hai.</p>"
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            trash_count = len(os.listdir(TRASH_FOLDER))
            h = HEAD + '<body style="font-family:sans-serif;background:' + BG + ';color:' + TC + ';padding:0px;margin:0px;">' + NAV + '<div style="background-image:url(' + WALLPAPER + ');background-size:cover;background-position:center;padding:25px 15px;color:white;text-align:center;"><h1 style="margin:0px;text-shadow:2px 2px 5px black;">Darshan Gallery</h1></div>' + self.stats_bar(BG, CARD, TC) + '<div class="wrap"><p style="text-align:right;"><a href="/trash" style="background:grey;color:white;padding:8px 14px;border-radius:8px;text-decoration:none;">🗑️ Trash (' + str(trash_count) + ')</a> <a href="/logout" style="background:red;color:white;padding:8px 14px;border-radius:8px;text-decoration:none;">Logout</a></p><div style="text-align:center;margin-bottom:12px;">' + folder_btns + '</div><div style="background:' + CARD + ';padding:15px;border-radius:12px;text-align:center;"><p style="color:green;">☁️ Ab photo Cloudinary pe save hogi - Kabhi delete nahi hogi!</p><form method="POST" enctype="multipart/form-data" action="/upload"><select name="folder" style="padding:8px;border-radius:8px;">' + opt + '</select><br><br><input type="file" name="photo"><br><br><input type="submit" value="Upload Karo - Cloudinary" style="background:#34A853;color:white;border:none;padding:10px 20px;border-radius:8px;"></form></div><h3>' + ICONS.get(cur, "🗂️") + ' ' + cur + ' Folder (' + str(count) + ')</h3><div class="grid2">' + cards + '</div><br><hr><p style="text-align:center;">Public Link: <b>darshan-drive.onrender.com</b></p></div>' + FOOTER + '</body></html>'
            self.wfile.write(h.encode('utf-8'))
            return
    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        if self.path == "/login":
            data = self.rfile.read(length)
            if PASSWORD in unquote_plus(data.decode()):
                self.send_response(302)
                self.send_header('Set-Cookie', 'login=ok; Path=/')
                self.send_header('Location', '/admin')
                self.end_headers()
            else:
                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                self.wfile.write("<html><head><meta charset='utf-8'></head><body><h2>Galat Password!</h2><a href='/admin'>Dobara Try Karo</a></body></html>".encode('utf-8'))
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
                cloud_url = upload_to_cloudinary(file_data, filename, folder)
                if cloud_url:
                    cloud = load_cloud()
                    cloud.append({"folder": folder, "name": filename, "url": cloud_url, "date": datetime.datetime.now().strftime("%d %b %Y, %I:%M %p")})
                    save_cloud(cloud)
                    msg = "<html><head><meta charset='utf-8'></head><body><h2>Ho Gaya! ☁️ Cloudinary me gaya - " + folder + " - " + filename + "</h2><a href='/admin?folder=" + folder + "'>Drive me Dekho</a><br><br><a href='/'>Gallery Dekho</a></body></html>"
                else:
                    open(os.path.join(SAVE_FOLDER, folder + "__" + filename), 'wb').write(file_data)
                    msg = "<html><head><meta charset='utf-8'></head><body><h2>Cloudinary fail hua, Local me save hua - " + filename + "</h2><a href='/admin?folder=" + folder + "'>Drive me Dekho</a></body></html>"
            except Exception as e:
                msg = "<html><head><meta charset='utf-8'></head><body><h2>Gadbad: " + str(e) + "</h2><a href='/admin'>Wapas</a></body></html>"
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(msg.encode('utf-8'))
            return
PORT = int(os.environ.get("PORT", 8080))
print("Drive chal raha hai")
HTTPServer(('0.0.0.0', PORT), MeraCloud).serve_forever()
