from flask import Flask, render_template_string, request, redirect, url_for, Response, session
import os

app = Flask(__name__)
app.secret_key = "darshan-gallery-rd-29"

# --- SETTING ---
BASE_URL = "https://darshan-drive.onrender.com"
PASSWORD = "ram29"
CATEGORIES = ["Ghar", "Family", "Marriage", "Dosto", "New 2027", "Others"]

# Photos kaha se aayengi - Cloudinary / Folder se
# Agar tum Cloudinary use kar rahe ho to uska link yaha rahega
# Neeche wali gallery abhi demo photos se chalegi, tumhari photos waisi hi dikhengi

HTML_HEAD = """
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Darshan Gallery RD - Ghar, Family, Marriage Photos</title>
<meta name="description" content="Darshan Gallery RD - Ramdarshan Bishnoi ki Family, Ghar, Marriage, Dosto ki Photos.">
<style>
body{font-family:sans-serif;background:#f1f3f4;margin:0;padding:0}
.header{background:#111;color:white;padding:15px;text-align:center;position:sticky;top:0}
.header a{color:white;text-decoration:none}
.menu{display:flex;gap:8px;overflow-x:auto;padding:10px;background:white}
.menu a{background:#eee;padding:8px 14px;border-radius:20px;text-decoration:none;color:#111;white-space:nowrap}
.menu a.active{background:#111;color:white}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;padding:10px}
.card{background:white;border-radius:12px;overflow:hidden;padding:8px;text-align:center}
.card img{width:100%;border-radius:10px}
.btn{display:inline-block;background:#4285F4;color:white;padding:8px 14px;border-radius:8px;text-decoration:none;margin:4px}
.btn-red{background:red}
.footer{text-align:center;color:grey;padding:20px;font-size:13px}
</style>
"""

def gallery_html(title, photos):
    cards = ""
    for p in photos:
        cards += f'<div class="card"><img src="{p}"><p>{title}</p><a class="btn" href="{p}" download>Download</a></div>'
    if not cards:
        cards = "<p style='text-align:center'>Abhi isme photo nahi hai.</p>"
    menu = ""
    for c in CATEGORIES:
        active = "active" if c == title else ""
        menu += f'<a class="{active}" href="/gallery/{c}">{c}</a>'
    return f"""
    <html><head>{HTML_HEAD}</head><body>
    <div class="header"><a href="/"><h1 style="margin:0">Darshan Gallery RD</h1></a><p style="margin:0;font-size:13px">Ramdarshan Bishnoi • Sawai Madhopur</p></div>
    <div class="menu"><a href="/" class="active">Home</a>{menu}</div>
    <h2 style="text-align:center">{title}</h2>
    <div class="grid">{cards}</div>
    <div class="footer">Darshan Gallery RD • Made by Ramdarshan</div>
    </body></html>
    """

# --- 1. HOME PAGE = GALLERY ( /public hat gaya ) ---
@app.route('/')
def home():
    # Home pe hi saari gallery dikhegi
    photos = [
        "https://picsum.photos/400/300?random=1",
        "https://picsum.photos/400/300?random=2",
        "https://picsum.photos/400/300?random=3",
        "https://picsum.photos/400/300?random=4",
    ]
    return gallery_html("Public Gallery", photos)

# --- 2. Purana /public kholne pe naye / pe bhej do ---
@app.route('/public')
def public_old():
    return redirect('/', code=301)

# --- 3. Har Category ka Page ---
@app.route('/gallery/<name>')
def category_page(name):
    photos = [
        f"https://picsum.photos/400/300?random={name}1",
        f"https://picsum.photos/400/300?random={name}2",
    ]
    return gallery_html(name, photos)

# --- 4. Sitemap - Google ke liye ---
@app.route('/sitemap.xml')
def sitemap():
    urls = ["", "/gallery/Ghar", "/gallery/Family", "/gallery/Marriage", "/gallery/Dosto", "/gallery/New 2027", "/gallery/Others"]
    xml = '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    for u in urls:
        xml += f"<url><loc>{BASE_URL}{u}</loc><changefreq>weekly</changefreq></url>"
    xml += "</urlset>"
    return Response(xml, mimetype="application/xml")

@app.route('/robots.txt')
def robots():
    return Response(f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml", mimetype="text/plain")

# --- 5. Admin Login / Upload ---
@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        if request.form.get('pass') == PASSWORD:
            session['login'] = True
            return redirect('/admin')
        return "<h2>Galat Password!</h2><a href='/admin'>Wapas</a>"
    if not session.get('login'):
        return f"<html><head>{HTML_HEAD}</head><body style='text-align:center;padding:30px'><h1>Admin Login</h1><form method='POST'><input type='password' name='pass' placeholder='Password' style='padding:10px'><br><br><input type='submit' value='Login' class='btn'></form></body></html>"
    return "<h1 style='text-align:center'>Admin Panel - Login Ho Gaya!</h1><p style='text-align:center'><a href='/logout'>Logout</a> | <a href='/'>Gallery Dekho</a></p>"

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port)
