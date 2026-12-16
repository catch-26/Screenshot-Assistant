"""Builds benchmark/corpus from pinned public sources and synthetic UI pages.

Usage: python3 build_corpus.py <codec-corpus checkout> <output dir>

The codec-corpus checkout must be https://github.com/imazen/codec-corpus at CODEC_CORPUS_COMMIT
with the folders gb82, gb82-sc and clic2025/training. Synthetic pages are rendered with Playwright
Chromium at 360x800 CSS pixels and device scale 3, which gives 1080x2400 like a common phone.
Every output is stored as lossless WebP and listed in SOURCES.md.
"""

import base64
import hashlib
import io
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

CODEC_CORPUS_COMMIT = "ac980c295cb62c925d03d47990925d49c36eef18"
REPO = Path(__file__).resolve().parents[2]
APP_SHOTS = REPO / "fastlane/metadata/android/en-US/images/phoneScreenshots"
CHROMIUM = "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome"

CLIC = {
    "van": "0c49a5cce349020bbba2f97ae41e90ba",
    "crowd": "100a02c269c5948392f283b2aa3bb4da",
    "portrait_dark": "100f17892cf7bb12beb12479641fcc4c",
    "glitter": "1e2f9d41529197f10d32bfa68a1e0bcc",
    "beach_hut": "22ea12c903e41583b7c469cb86040157",
    "portrait_cap": "28d24b9c83de066597ff96a68769884f",
    "pavilion": "5e5ce43575fa67fdc0dd37146d7f479e",
    "pepper": "60430844748882ff66b9a5598ef06dd6",
    "palms": "7e499613c3e376ea93afb3649719abeb",
    "portrait_pink": "9466a908d088d32ee73f04116c40e48c",
    "festival_crowd": "a10ae819a2d24873079c93346200cab3",
    "orange_bridge": "aed95e005df28e790519eefb6eb1e565",
    "street_crowd": "afe3676bbfcf7183d697ff7b5d5bd45b",
    "portrait_smile": "b51d5fb537246482ef7a7ab63f093cab",
    "beach_carts": "b939ac34faa94b5d0e753d570edc7048",
    "tulips": "c80999cd5533e448167cd9b3ccfa2a37",
}

LICENSES = {
    "clic": "Unsplash License (CLIC 2025 via imazen/codec-corpus)",
    "gb82": "CC0 1.0 (GB82 by Gianni Rosato via imazen/codec-corpus)",
    "gb82sc": "CC0 1.0 (GB82-SC by Gianni Rosato via imazen/codec-corpus)",
    "app": "Apache 2.0 (this repository's store screenshots)",
    "synthetic": "Apache 2.0 (rendered by build_corpus.py)",
}

FONT = "font-family: Inter, 'DejaVu Sans', sans-serif;"


def status_bar(dark):
    color = "#fff" if dark else "#1b1b1f"
    return f"""<div style="height:28px;display:flex;align-items:center;justify-content:space-between;
      padding:0 18px;font-size:13px;color:{color};{FONT}"><span>12:00</span>
      <span style="letter-spacing:4px">&#9660; &#9650; &#9646;</span></div>"""


def nav_bar(dark):
    color = "#fff" if dark else "#1b1b1f"
    return f"""<div style="position:absolute;bottom:8px;left:0;right:0;display:flex;justify-content:center">
      <div style="width:108px;height:4px;border-radius:2px;background:{color};opacity:.8"></div></div>"""


def page(body, dark=False, background=None):
    bg = background or ("#121316" if dark else "#fbf8ff")
    fg = "#e4e1e6" if dark else "#1b1b1f"
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
      html,body{{margin:0;width:360px;height:800px;overflow:hidden;background:{bg};color:{fg};{FONT}}}
      *{{box-sizing:border-box}} .muted{{opacity:.68}}
    </style></head><body style="position:relative">{status_bar(dark)}{body}{nav_bar(dark)}</body></html>"""


class Sources:
    def __init__(self, corpus_root):
        self.root = Path(corpus_root)
        self.cache = {}

    def clic(self, name):
        return self._load(f"clic2025/training/{CLIC[name]}.png")

    def gb82(self, name):
        return self._load(f"gb82/{name}-lossless.png")

    def gb82sc(self, name):
        return self._load(f"gb82-sc/{name}.png")

    def _load(self, rel):
        if rel not in self.cache:
            self.cache[rel] = Image.open(self.root / rel).convert("RGB")
        return self.cache[rel]


def data_uri(image, max_side=2048):
    image = image.copy()
    image.thumbnail((max_side, max_side), Image.LANCZOS)
    buffer = io.BytesIO()
    image.save(buffer, "PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode()


def img(src, style):
    return f'<img src="{data_uri(src)}" style="display:block;{style}">'


def lorem(words, seed=0):
    text = ("the quick update brings a cleaner layout faster sync and fewer taps for the things you do every day "
            "battery life improves while the new widgets show more at a glance and photos load in an instant "
            "settings are easier to find and the dark theme now covers every screen of the app").split()
    return " ".join(text[(seed + i) % len(text)] for i in range(words)).capitalize() + "."


def settings_light(s):
    rows = [("Network & internet", "Mobile, Wi-Fi, hotspot", "#4c7bd9"), ("Connected devices", "Bluetooth, pairing", "#3fa66b"),
            ("Apps", "Recent apps, default apps", "#e08a3c"), ("Notifications", "Notification history", "#8b5cd6"),
            ("Battery", "82% - About 1 day left", "#2aa39a"), ("Storage", "41% used - 75 GB free", "#c94f7c"),
            ("Sound & vibration", "Volume, haptics, Do Not Disturb", "#5a8f2e"), ("Display", "Dark theme, font size", "#d6a21c"),
            ("Wallpaper & style", "Colors, themed icons", "#c0582b"), ("Accessibility", "Display, interaction, audio", "#4a6fa5"),
            ("Security & privacy", "App security, device lock", "#7a7a7a"), ("Location", "On - 6 apps have access", "#2e7d9a")]
    items = "".join(f"""<div style="display:flex;align-items:center;padding:12px 20px;gap:18px">
        <div style="width:36px;height:36px;border-radius:18px;background:{c}"></div>
        <div><div style="font-size:16px">{t}</div><div class="muted" style="font-size:13px;margin-top:2px">{d}</div></div></div>"""
                    for t, d, c in rows)
    return page(f"""<div style="font-size:30px;padding:28px 20px 16px">Settings</div>
      <div style="margin:0 16px 12px;height:48px;border-radius:24px;background:#e9e7f0;display:flex;align-items:center;
      padding:0 18px;color:#5d5e67">Search settings</div>{items}""")


def chat_dark(s):
    msgs = [(False, "Are we still on for tomorrow?"), (True, "Yes! 7pm at the usual place"), (False, "Great. Can you bring the charger I lent you last week?"),
            (True, "Sure, it's already in my bag"), (False, "Also, Mia is coming, she gets in at 6:30"), (True, "Perfect, I'll book a table for three"),
            (False, "Thanks. The weather looks rainy though"), (True, "Then let's take the tram, the stop is right outside"),
            (False, "Good idea 👍"), (True, "See you tomorrow!"), (False, "See you")]
    bubbles = "".join(f"""<div style="display:flex;justify-content:{'flex-end' if me else 'flex-start'};padding:4px 12px">
        <div style="max-width:250px;padding:10px 14px;border-radius:20px;font-size:15px;line-height:1.35;
        background:{'#3b5ba5' if me else '#2b2d33'};color:#f1f0f4">{t}</div></div>""" for me, t in msgs)
    return page(f"""<div style="display:flex;align-items:center;gap:12px;padding:10px 16px;border-bottom:1px solid #2a2b30">
        <div style="width:40px;height:40px;border-radius:20px;background:#6b8e5a"></div><div style="font-size:18px">Alex</div></div>
        <div style="padding-top:8px">{bubbles}</div>
        <div style="position:absolute;bottom:28px;left:12px;right:12px;height:48px;border-radius:24px;background:#2b2d33;
        padding:14px 18px;color:#9a9aa2">Text message</div>""", dark=True)


def code_dark(s):
    lines = ["fun classify(rows: RowSource): Choice {", "    val stats = Stats()", "    for (y in 0 until rows.height step STEP) {",
             "        rows.read(y, buffer)", "        stats.add(buffer)", "    }", "    return when {", "        stats.photoArea >= LOSSY -> Lossy",
             "        stats.colors <= FEW -> Png", "        else -> Lossless", "    }", "}", "", "private class Stats {", "    var pairs = 0",
             "    var equal = 0", "    val colors = ColorSet(4096)", "", "    fun add(row: IntArray) {", "        for (x in 1 until row.size) {",
             "            pairs++", "            if (row[x] == row[x - 1]) equal++", "            colors.add(row[x])", "        }", "    }", "}"]
    kw = ["fun ", "val ", "var ", "return ", "when ", "for ", "if ", "private ", "class "]
    html = ""
    for i, line in enumerate(lines):
        esc = line.replace("&", "&amp;").replace("<", "&lt;")
        for k in kw:
            esc = esc.replace(k, f'<span style="color:#cc7832">{k}</span>')
        html += f'<div><span style="color:#606366;display:inline-block;width:26px">{i + 1}</span>{esc}</div>'
    return page(f"""<div style="padding:12px 16px;background:#2b2d30;font-size:15px">AutoFormat.kt</div>
        <div style="font-family:'DejaVu Sans Mono',monospace;font-size:11.5px;line-height:1.75;padding:10px 6px;color:#a9b7c6;white-space:pre">{html}</div>""",
                dark=True, background="#1e1f22")


def inbox_light(s):
    people = [("Jordan Lee", "Trip photos", "#d65a5a"), ("Bank", "Your statement is ready", "#3a7bd5"), ("Sam Rivera", "Re: Saturday plans", "#4aa86a"),
              ("Newsletter", "Five tips for better sleep", "#b07ad6"), ("Kim Park", "Invoice #2291", "#e09a2c"), ("Team", "Weekly sync notes", "#2a9d8f"),
              ("Chris", "Lunch?", "#c0567b"), ("Delivery", "Your parcel is on its way", "#6d7f8f"), ("Taylor", "Draft for review", "#7c9a3a")]
    rows = "".join(f"""<div style="display:flex;gap:14px;padding:12px 16px">
        <div style="width:40px;height:40px;border-radius:20px;background:{c};color:#fff;display:flex;align-items:center;justify-content:center;font-size:17px">{n[0]}</div>
        <div style="flex:1;min-width:0"><div style="display:flex;justify-content:space-between;font-size:15px"><b>{n}</b><span class="muted" style="font-size:12px">{9 + i}:1{i}</span></div>
        <div style="font-size:14px;margin-top:2px">{t}</div><div class="muted" style="font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{lorem(12, i * 5)}</div></div></div>"""
                   for i, (n, t, c) in enumerate(people))
    return page(f"""<div style="margin:8px 12px;height:48px;border-radius:24px;background:#eceaf4;padding:14px 20px;color:#5d5e67">Search in mail</div>
        <div style="font-size:13px;padding:6px 18px" class="muted">Primary</div>{rows}
        <div style="position:absolute;right:16px;bottom:40px;width:120px;height:56px;border-radius:16px;background:#d8e2ff;
        display:flex;align-items:center;justify-content:center;font-size:15px">Compose</div>""")


def chart_light(s):
    bars = "".join(f'<div style="flex:1;margin:0 3px;height:{h}%;background:linear-gradient(#5b7fdc,#9fb6f0);border-radius:6px 6px 0 0"></div>'
                   for h in [35, 52, 44, 70, 62, 85, 58, 76, 90, 66, 48, 72])
    tiles = "".join(f"""<div style="flex:1;border-radius:16px;background:#fff;padding:14px;box-shadow:0 1px 3px rgba(0,0,0,.12)">
        <div class="muted" style="font-size:12px">{a}</div><div style="font-size:22px;margin-top:6px">{b}</div></div>""" for a, b in [("Steps", "8,412"), ("Sleep", "7h 12m")])
    return page(f"""<div style="font-size:26px;padding:20px 18px 10px">Activity</div><div style="display:flex;gap:12px;padding:0 16px">{tiles}</div>
        <div style="margin:16px;border-radius:16px;background:#fff;padding:16px;box-shadow:0 1px 3px rgba(0,0,0,.12)">
        <div style="font-size:15px">Last 12 weeks</div><div style="display:flex;align-items:flex-end;height:220px;margin-top:12px">{bars}</div></div>
        <svg width="360" height="200" style="display:block"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#3fa66b" stop-opacity=".55"/><stop offset="1" stop-color="#3fa66b" stop-opacity="0"/></linearGradient></defs>
        <path d="M16 150 C60 90 100 130 140 80 S220 40 260 90 S320 60 344 50 L344 190 L16 190 Z" fill="url(#g)"/>
        <path d="M16 150 C60 90 100 130 140 80 S220 40 260 90 S320 60 344 50" stroke="#2e8b57" stroke-width="3" fill="none"/></svg>""")


def viewer(photo):
    def build(s):
        return page(f"""<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center">
            {img(s.clic(photo), 'max-width:360px;max-height:800px')}</div>
            <div style="position:absolute;top:28px;left:0;right:0;height:52px;background:rgba(0,0,0,.35);display:flex;align-items:center;padding:0 16px;
            gap:22px;color:#fff;font-size:20px"><span>&#8592;</span><span style="flex:1"></span><span>&#9734;</span><span>&#8942;</span></div>
            <div style="position:absolute;bottom:24px;left:0;right:0;height:64px;background:rgba(0,0,0,.35);display:flex;align-items:center;
            justify-content:space-around;color:#fff;font-size:13px"><span>Share</span><span>Edit</span><span>Lens</span><span>Delete</span></div>""",
                    dark=True, background="#000")
    return build


def full_bleed(photo, overlay):
    def build(s):
        cover = img(s.clic(photo), "width:360px;height:800px;object-fit:cover")
        layer = {
            "lock": """<div style="position:absolute;top:120px;width:100%;text-align:center;color:#fff;text-shadow:0 1px 6px rgba(0,0,0,.4)">
                <div style="font-size:88px;font-weight:300">12:00</div><div style="font-size:16px">Monday, 30 November</div></div>""",
            "camera": """<div style="position:absolute;bottom:40px;width:100%;display:flex;justify-content:center;align-items:center;gap:60px">
                <div style="width:44px;height:44px;border-radius:10px;border:2px solid #fff"></div>
                <div style="width:76px;height:76px;border-radius:38px;border:5px solid #fff"></div>
                <div style="width:44px;height:44px;border-radius:22px;background:rgba(255,255,255,.3)"></div></div>
                <div style="position:absolute;top:44px;width:100%;display:flex;justify-content:center;gap:28px;color:#fff;font-size:13px">
                <span>0.5x</span><b>1x</b><span>2x</span></div>""",
            "none": "",
        }[overlay]
        return page(f'<div style="position:absolute;inset:0">{cover}</div><div style="position:absolute;inset:0">{layer}</div>',
                    dark=True, background="#000").replace(status_bar(True), f'<div style="position:relative;z-index:2">{status_bar(True)}</div>')
    return build


def feed(s):
    def post(name, photo, text, seed):
        return f"""<div style="padding:12px 0"><div style="display:flex;align-items:center;gap:10px;padding:0 14px 10px">
            <div style="width:34px;height:34px;border-radius:17px;background:#c97a4a"></div><b style="font-size:14px">{name}</b>
            <span class="muted" style="font-size:12px">2h</span></div>{img(photo, 'width:360px;height:300px;object-fit:cover')}
            <div style="padding:10px 14px;font-size:14px;line-height:1.4"><b>1,2{seed}4 likes</b><br>{text} {lorem(14, seed)}</div></div>"""
    return page(f"""<div style="display:flex;justify-content:space-between;padding:8px 14px;font-size:22px;font-weight:600"><span>Feed</span><span>&#9825;</span></div>
        {post('river.side', s.clic('orange_bridge'), 'Market day.', 3)}{post('anna.k', s.clic('beach_hut'), 'Summer is back.', 9)}""")


def article(s):
    paragraphs = "".join(f'<p style="font-size:15px;line-height:1.55;margin:0 18px 14px">{lorem(38, i * 7)}</p>' for i in range(4))
    return page(f"""<div style="padding:10px 18px;font-size:13px" class="muted">news.example</div>
        {img(s.clic('palms'), 'width:360px;height:240px;object-fit:cover')}
        <div style="font-size:24px;font-weight:700;line-height:1.25;margin:16px 18px 8px">City gardens open for the season with new evening hours</div>
        <div class="muted" style="font-size:13px;margin:0 18px 14px">By Staff Writer - 4 min read</div>{paragraphs}""")


def chat_photos(s):
    return page(f"""<div style="display:flex;align-items:center;gap:12px;padding:10px 16px;border-bottom:1px solid #2a2b30">
        <div style="width:40px;height:40px;border-radius:20px;background:#a8577a"></div><div style="font-size:18px">Family</div></div>
        <div style="padding:8px 12px"><div style="background:#2b2d33;color:#eee;border-radius:18px;padding:10px 14px;width:220px;font-size:15px">Look what I found today</div></div>
        <div style="padding:4px 12px">{img(s.clic('pepper'), 'width:230px;height:300px;object-fit:cover;border-radius:18px')}</div>
        <div style="display:flex;justify-content:flex-end;padding:8px 12px"><div style="background:#3b5ba5;color:#fff;border-radius:18px;padding:10px 14px;font-size:15px">So red! Cook it tonight?</div></div>
        <div style="display:flex;justify-content:flex-end;padding:4px 12px">{img(s.clic('portrait_smile'), 'width:230px;height:160px;object-fit:cover;border-radius:18px')}</div>
        <div style="display:flex;justify-content:flex-end;padding:8px 12px"><div style="background:#3b5ba5;color:#fff;border-radius:18px;padding:10px 14px;font-size:15px">And this one from the festival</div></div>
        <div style="position:absolute;bottom:28px;left:12px;right:12px;height:48px;border-radius:24px;background:#2b2d33;padding:14px 18px;color:#9a9aa2">Message</div>""",
                dark=True)


def gallery_grid(s):
    names = ["baby", "bulb", "city", "dog", "flowers", "girl", "grass", "guitar", "haze", "house", "mies", "night", "nyc", "path",
             "prudential", "rain", "reflect", "sand", "sumac", "sunset", "waves"]
    cells = "".join(img(s.gb82(n), "width:118px;height:118px;object-fit:cover") for n in names)
    return page(f"""<div style="font-size:26px;padding:14px 16px">Photos</div><div class="muted" style="font-size:13px;padding:0 16px 8px">Today</div>
        <div style="display:flex;flex-wrap:wrap;gap:3px;padding:0 0 0 0">{cells}</div>""")


def shop(s):
    items = [("crowd", "Concert ticket", "49.00"), ("van", "Toy van", "18.50"), ("portrait_smile", "Portrait print", "24.90"), ("pepper", "Red pepper 1 kg", "3.20")]
    cards = "".join(f"""<div style="width:164px;border-radius:14px;background:#fff;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.15)">
        {img(s.clic(p), 'width:164px;height:150px;object-fit:cover')}<div style="padding:8px 10px;font-size:14px">{t}<br><b>EUR {v}</b></div></div>""" for p, t, v in items)
    return page(f"""<div style="margin:8px 12px;height:46px;border-radius:23px;background:#eceaf4;padding:13px 20px;color:#5d5e67">Search products</div>
        <div style="display:flex;gap:8px;padding:6px 12px;font-size:13px">{''.join(f'<span style="border:1px solid #bbb;border-radius:8px;padding:6px 10px">{c}</span>' for c in ['All', 'Deals', 'Home', 'Food'])}</div>
        <div style="display:flex;flex-wrap:wrap;gap:12px;padding:10px 12px">{cards}</div>""")


def music(s):
    return page(f"""<div style="text-align:center;font-size:13px;padding:14px" class="muted">Playing from Evening mix</div>
        <div style="display:flex;justify-content:center">{img(s.clic('pavilion'), 'width:312px;height:312px;object-fit:cover;border-radius:12px')}</div>
        <div style="padding:24px 24px 0"><div style="font-size:22px;font-weight:600">Lanterns</div><div class="muted" style="font-size:15px">The Night Ferry</div>
        <div style="height:4px;background:#444;border-radius:2px;margin-top:24px"><div style="width:38%;height:4px;background:#fff;border-radius:2px"></div></div>
        <div style="display:flex;justify-content:space-between;font-size:12px;margin-top:6px" class="muted"><span>1:24</span><span>3:41</span></div>
        <div style="display:flex;justify-content:space-around;align-items:center;margin-top:22px;font-size:28px"><span>&#8676;</span>
        <span style="width:68px;height:68px;border-radius:34px;background:#fff;color:#111;display:flex;align-items:center;justify-content:center">&#10073;&#10073;</span><span>&#8677;</span></div></div>""",
                dark=True, background="linear-gradient(#3a2c22,#121212 70%)")


def home(s):
    icons = "".join(f"""<div style="width:72px;text-align:center;color:#fff;font-size:11px;text-shadow:0 1px 3px rgba(0,0,0,.6)">
        <div style="width:54px;height:54px;border-radius:27px;margin:0 auto 6px;background:{c}"></div>{n}</div>"""
                    for n, c in [("Phone", "#3fa66b"), ("Messages", "#4c7bd9"), ("Camera", "#555"), ("Photos", "#e0a03c"), ("Maps", "#2aa39a"),
                                 ("Clock", "#333"), ("Mail", "#d65a5a"), ("Music", "#b07ad6")])
    return page(f"""<div style="position:absolute;inset:0">{img(s.clic('tulips'), 'width:360px;height:800px;object-fit:cover')}</div>
        <div style="position:absolute;top:70px;width:100%;text-align:center;color:#fff;font-size:56px;font-weight:300;text-shadow:0 1px 6px rgba(0,0,0,.4)">12:00</div>
        <div style="position:absolute;bottom:110px;left:10px;right:10px;display:flex;flex-wrap:wrap;gap:16px 14px;justify-content:center">{icons}</div>
        <div style="position:absolute;bottom:40px;left:16px;right:16px;height:50px;border-radius:25px;background:rgba(255,255,255,.85);padding:15px 20px;color:#444">Search</div>""",
                dark=True, background="#000").replace(status_bar(True), f'<div style="position:relative;z-index:2">{status_bar(True)}</div>')


SYNTHETIC = {
    "static/settings-light": settings_light,
    "static/chat-dark": chat_dark,
    "static/code-dark": code_dark,
    "static/inbox-light": inbox_light,
    "static/chart-light": chart_light,
    "photo/viewer-portrait-dark": viewer("portrait_dark"),
    "photo/viewer-portrait-cap": viewer("portrait_cap"),
    "photo/viewer-landscape-carts": viewer("beach_carts"),
    "photo/viewer-landscape-van": viewer("van"),
    "photo/lockscreen-festival": full_bleed("festival_crowd", "lock"),
    "photo/camera-street-crowd": full_bleed("street_crowd", "camera"),
    "photo/camera-portrait": full_bleed("portrait_pink", "camera"),
    "photo/fullscreen-glitter": full_bleed("glitter", "none"),
    "mixed/feed": feed,
    "mixed/article": article,
    "mixed/chat-photos": chat_photos,
    "mixed/gallery-grid": gallery_grid,
    "mixed/shop": shop,
    "mixed/music": music,
    "mixed/home-wallpaper": home,
}

SYNTHETIC_SOURCES = {
    "photo/viewer-portrait-dark": ["clic"], "photo/viewer-portrait-cap": ["clic"], "photo/viewer-landscape-carts": ["clic"],
    "photo/viewer-landscape-van": ["clic"], "photo/lockscreen-festival": ["clic"], "photo/camera-street-crowd": ["clic"],
    "photo/camera-portrait": ["clic"], "photo/fullscreen-glitter": ["clic"], "mixed/feed": ["clic"], "mixed/article": ["clic"],
    "mixed/chat-photos": ["clic"], "mixed/gallery-grid": ["gb82"], "mixed/shop": ["clic"], "mixed/music": ["clic"],
    "mixed/home-wallpaper": ["clic"],
}


def copied(s):
    return {
        "static/gmessages": (s.gb82sc("gmessages"), "gb82sc", "gb82-sc/gmessages.png, unchanged (1440x3088 Android screenshot)"),
        "static/imessage": (s.gb82sc("imessage"), "gb82sc", "gb82-sc/imessage.png, unchanged (1206x2622 iOS screenshot)"),
        "static/wiki-crop": (s.gb82sc("codec_wiki").crop((0, 0, 1080, 1664)), "gb82sc", "gb82-sc/codec_wiki.png, left 1080x1664 crop"),
        "static/desktop-dark-crop": (s.gb82sc("imac_dark").crop((930, 0, 2010, 1912)), "gb82sc", "gb82-sc/imac_dark.png, 1080x1912 crop at x=930"),
        "static/app-editor": (Image.open(APP_SHOTS / "1 - editor.png").convert("RGB"), "app", "fastlane phoneScreenshots/1 - editor.png"),
        "static/app-draw": (Image.open(APP_SHOTS / "3 - draw.png").convert("RGB"), "app", "fastlane phoneScreenshots/3 - draw.png"),
        "static/app-setup": (Image.open(APP_SHOTS / "5 - setup.png").convert("RGB"), "app", "fastlane phoneScreenshots/5 - setup.png"),
    }


def save(image, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "WEBP", lossless=True, quality=100, method=6, exact=True)
    check = Image.open(path).convert("RGB")
    assert check.tobytes() == image.tobytes(), path


def main():
    sources = Sources(sys.argv[1])
    out = Path(sys.argv[2])
    rows = []
    for name, (image, license_key, note) in copied(sources).items():
        save(image, out / f"{name}.webp")
        rows.append((name, image.size, LICENSES[license_key], note))
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROMIUM)
        context = browser.new_context(viewport={"width": 360, "height": 800}, device_scale_factor=3)
        tab = context.new_page()
        for name, build in SYNTHETIC.items():
            tab.set_content(build(sources), wait_until="load")
            image = Image.open(io.BytesIO(tab.screenshot(type="png"))).convert("RGB")
            save(image, out / f"{name}.webp")
            used = [LICENSES[k] for k in SYNTHETIC_SOURCES.get(name, [])]
            rows.append((name, image.size, "; ".join([LICENSES["synthetic"]] + used), "rendered page"))
        browser.close()
    clic_lines = "\n".join(f"| {k} | `clic2025/training/{v}.png` |" for k, v in CLIC.items())
    table = "\n".join(f"| `{n}.webp` | {w}x{h} | {lic} | {note} |" for n, (w, h), lic, note in sorted(rows))
    digest = hashlib.sha256(b"".join((out / f"{n}.webp").read_bytes() for n, *_ in sorted(rows))).hexdigest()
    (out / "SOURCES.md").write_text(f"""# Benchmark corpus sources

Built by `benchmark/tools/build_corpus.py` from https://github.com/imazen/codec-corpus at commit `{CODEC_CORPUS_COMMIT}`.
Stored as lossless WebP; decoding gives the exact source pixels. Spec: `docs/auto-format.md`.

| File | Size | License | Source |
|---|---|---|---|
{table}

Photos used inside rendered pages (CLIC 2025, Unsplash License):

| Name | File |
|---|---|
{clic_lines}

Corpus digest (sha256 over all files in name order): `{digest}`
""")


if __name__ == "__main__":
    main()
