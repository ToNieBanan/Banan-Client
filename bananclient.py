#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Banan Client - czarno-zolty launcher Minecrafta (legalny, konto Microsoft).

Wyglad wg grafiki Mateusza: zachod slonca nad wioska, logo BANAN CLIENT
z korona i bananem, postac w czarno-zoltym stroju po lewej, przyciski
Graj / Wybor wersji / Dodaj konto / Skorki / Mody i dodatki / Wyjdz,
panel wersji po prawej i dolny pasek informacji.

Logowanie tylko przez konto Microsoft wlasciciela Minecrafta
(minecraft_launcher_lib). Bez konta Microsoft gra sie nie uruchomi.
"""
import json
import os
import subprocess
import sys
import threading
import time
import webbrowser

VERSION = "1.0.0"
APP_NAME = "Banan Client"
GITHUB_REPO = "ToNieBanan/Banan-Client"
REDIRECT_URI = "http://localhost:8765/callback"

VERSIONS_MAIN = ["1.21.10", "1.21.9", "1.21.8", "1.21.7", "1.21.6"]
VERSIONS_MORE = ["1.21.5", "1.21.4", "1.21.3", "1.21.1", "1.21", "1.20.6",
                 "1.20.4", "1.20.1", "1.19.4", "1.18.2", "1.16.5", "1.12.2", "1.8.9"]
ALL_VERSIONS = VERSIONS_MAIN + VERSIONS_MORE

THEMES = {
    "banan": {"name": "Banan (czarno-zolty)", "accent": "#FFD21F", "accent2": "#FFB300",
              "sky_top": "#3B1D6E", "sky_mid": "#B83280", "sky_low": "#FF8C42"},
    "fiolet": {"name": "Fioletowy zachod", "accent": "#C77DFF", "accent2": "#9D4EDD",
               "sky_top": "#1B1035", "sky_mid": "#5A189A", "sky_low": "#FF70A6"},
    "zielony": {"name": "Szmaragdowy", "accent": "#3DFF88", "accent2": "#00C853",
                "sky_top": "#06281D", "sky_mid": "#0E6B4A", "sky_low": "#FFD166"},
    "niebieski": {"name": "Lodowy blekit", "accent": "#4CC9F0", "accent2": "#4361EE",
                  "sky_top": "#0B1D4A", "sky_mid": "#3A0CA3", "sky_low": "#FF9E6D"},
    "czerwony": {"name": "Lawa", "accent": "#FF5964", "accent2": "#D90429",
                 "sky_top": "#2B0A12", "sky_mid": "#8D0801", "sky_low": "#FFBA08"},
}

SKINS = [
    {"id": "banan-king", "name": "Krol Bananow", "skin": "#F2C49B", "hair": "#4A2C14",
     "top": "#141414", "trim": "#FFD21F", "pants": "#1C1C22"},
    {"id": "banan-hoodie", "name": "Bananowa bluza", "skin": "#E8B48C", "hair": "#2B2B2B",
     "top": "#FFD21F", "trim": "#141414", "pants": "#26324A"},
    {"id": "creeper", "name": "Creeper", "skin": "#7BC96F", "hair": "#3E7A35",
     "top": "#4C9A45", "trim": "#2E5B28", "pants": "#3E7A35"},
    {"id": "ender", "name": "Ender", "skin": "#2A2438", "hair": "#14101F",
     "top": "#1B1626", "trim": "#C77DFF", "pants": "#14101F"},
    {"id": "diamond", "name": "Diamentowy", "skin": "#F2C49B", "hair": "#6B4423",
     "top": "#5FE3D0", "trim": "#1E8E7E", "pants": "#3AA79A"},
    {"id": "gold", "name": "Zloty rycerz", "skin": "#D9A066", "hair": "#8A6D1F",
     "top": "#F5C542", "trim": "#FFF3B0", "pants": "#C99700"},
    {"id": "nether", "name": "Netherowy", "skin": "#B5654D", "hair": "#3A0D0D",
     "top": "#7F1D1D", "trim": "#FF8C42", "pants": "#451111"},
    {"id": "snow", "name": "Sniezny", "skin": "#F6D7B8", "hair": "#E8E8E8",
     "top": "#F1FA8C", "trim": "#FFFFFF", "pants": "#8ECAE6"},
]

MODS = [
    {"id": "fabric", "name": "Fabric Loader", "desc": "Podstawa pod mody optymalizacyjne"},
    {"id": "fps", "name": "Optymalizacja FPS", "desc": "Lepsze argumenty Javy (G1GC) i ustawienia grafiki"},
    {"id": "hud", "name": "Custom HUD", "desc": "Wlasny HUD Banan Client w grze (ustawienie)"},
    {"id": "fullbright", "name": "Jasnosc max", "desc": "Gamma na maksimum w opcjach gry"},
    {"id": "fastload", "name": "Szybkie ladowanie", "desc": "Mniejszy dystans widzenia na starcie, wiecej FPS"},
]


def data_dir():
    if sys.platform.startswith("win"):
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
        return os.path.join(base, "BananClient")
    return os.path.join(os.path.expanduser("~"), ".banan-client")


def default_settings():
    return {
        "version": "1.21.10",
        "ram_gb": 4,
        "theme": "banan",
        "custom_bg": "",
        "animated_bg": True,
        "fps_opt": True,
        "mods": {"fabric": False, "fps": True, "hud": True,
                 "fullbright": False, "fastload": False},
        "skin": "banan-king",
        "client_id": os.environ.get("BANAN_CLIENT_ID", ""),
        "java_path": "",
        "game_dir": "",
        "accounts": [],          # [{name, uuid, refresh_token}]
        "active_account": -1,
        "check_updates": True,
        "stats": {"launches": 0, "play_seconds": 0, "last_played": ""},
    }


def settings_path():
    return os.path.join(data_dir(), "ustawienia.json")


def load_settings():
    s = default_settings()
    try:
        with open(settings_path(), "r", encoding="utf-8") as f:
            saved = json.load(f)
        if isinstance(saved, dict):
            for k, v in saved.items():
                if isinstance(v, dict) and isinstance(s.get(k), dict):
                    s[k].update(v)
                else:
                    s[k] = v
    except Exception:
        pass
    if s.get("version") not in ALL_VERSIONS:
        s["version"] = "1.21.10"
    if s.get("theme") not in THEMES:
        s["theme"] = "banan"
    try:
        s["ram_gb"] = max(1, min(32, int(s.get("ram_gb", 4))))
    except Exception:
        s["ram_gb"] = 4
    return s


def save_settings(s):
    os.makedirs(data_dir(), exist_ok=True)
    path = settings_path()
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)
    if not sys.platform.startswith("win"):
        try:
            os.chmod(path, 0o600)
        except Exception:
            pass


def jvm_arguments(ram_gb, fps_opt):
    args = ["-Xmx%dG" % ram_gb, "-Xms%dG" % max(1, ram_gb // 2)]
    if fps_opt:
        args += [
            "-XX:+UseG1GC", "-XX:MaxGCPauseMillis=50",
            "-XX:+UnlockExperimentalVMOptions", "-XX:+DisableExplicitGC",
            "-XX:G1NewSizePercent=30", "-XX:G1MaxNewSizePercent=40",
            "-XX:G1HeapRegionSize=8M", "-XX:G1ReservePercent=20",
            "-XX:G1HeapWastePercent=5", "-XX:G1MixedGCCountTarget=4",
            "-XX:InitiatingHeapOccupancyPercent=15",
            "-XX:G1MixedGCLiveThresholdPercent=90",
            "-XX:G1RSetUpdatingPauseTimePercent=5",
            "-XX:SurvivorRatio=32", "-XX:+PerfDisableSharedMem",
            "-XX:MaxTenuringThreshold=1",
        ]
    return args


def parse_version(v):
    parts = []
    for p in str(v).strip().lstrip("vV").split("."):
        num = ""
        for ch in p:
            if ch.isdigit():
                num += ch
            else:
                break
        parts.append(int(num) if num else 0)
    return tuple(parts)


def is_newer(remote, local=VERSION):
    return parse_version(remote) > parse_version(local)


def check_github_update():
    """Zwraca (tag, url) najnowszego wydania albo None. Bez sieci = None."""
    try:
        import urllib.request
        req = urllib.request.Request(
            "https://api.github.com/repos/%s/releases/latest" % GITHUB_REPO,
            headers={"User-Agent": "BananClient/" + VERSION,
                     "Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(req, timeout=8) as r:
            data = json.load(r)
        tag = data.get("tag_name", "")
        url = data.get("html_url", "https://github.com/%s/releases" % GITHUB_REPO)
        for asset in data.get("assets", []):
            if str(asset.get("name", "")).lower().endswith(".exe"):
                url = asset.get("browser_download_url", url)
                break
        if tag and is_newer(tag):
            return tag, url
    except Exception:
        return None
    return None


def minecraft_dir(settings):
    if settings.get("game_dir"):
        return settings["game_dir"]
    try:
        import minecraft_launcher_lib
        return minecraft_launcher_lib.utils.get_minecraft_directory()
    except Exception:
        if sys.platform.startswith("win"):
            return os.path.join(os.environ.get("APPDATA", "~"), ".minecraft")
        return os.path.join(os.path.expanduser("~"), ".minecraft")


def active_account(settings):
    accs = settings.get("accounts") or []
    i = settings.get("active_account", -1)
    if 0 <= i < len(accs):
        return accs[i]
    return accs[0] if accs else None


def apply_options_txt(game_dir, settings):
    """Optymalizacja FPS / jasnosc w options.txt gry (jesli istnieje)."""
    path = os.path.join(game_dir, "options.txt")
    if not os.path.isfile(path):
        return False
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.read().splitlines()
        opts = {}
        order = []
        for line in lines:
            if ":" in line:
                k, v = line.split(":", 1)
                opts[k] = v
                order.append(k)
        mods = settings.get("mods", {})
        if mods.get("fullbright"):
            opts["gamma"] = "1.0"
        if settings.get("fps_opt") or mods.get("fps"):
            opts.setdefault("renderDistance", "8")
            opts["particles"] = "1"
            opts["clouds"] = "false"
            opts["entityShadows"] = "false"
        if mods.get("fastload"):
            opts["renderDistance"] = "6"
            opts["simulationDistance"] = "6"
        with open(path, "w", encoding="utf-8") as f:
            for k in order:
                f.write("%s:%s\n" % (k, opts[k]))
            for k, v in opts.items():
                if k not in order:
                    f.write("%s:%s\n" % (k, v))
        return True
    except Exception:
        return False


# ---------------------------------------------------------------- tlo (PIL)
def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw_banana(draw, x, y, s, angle=0):
    """Prosty banan: zolty luk z ciemniejsza krawedzia."""
    import math
    pts_out, pts_in = [], []
    for i in range(25):
        t = i / 24.0
        a = math.radians(8 + 164 * t + angle)
        pts_out.append((x + math.cos(a) * s, y + math.sin(a) * s * 0.86))
        pts_in.append((x + math.cos(a) * s * 0.80, y + math.sin(a) * s * 0.52 - s * 0.30))
    draw.polygon(pts_out + pts_in[::-1], fill=(255, 210, 31), outline=(146, 96, 0))
    # ogonek przy prawym koncu
    draw.polygon([(x + s * 0.92, y - s * 0.06), (x + s * 1.10, y - s * 0.34),
                  (x + s * 1.20, y - s * 0.26), (x + s * 1.02, y + s * 0.08)],
                 fill=(90, 60, 20))


def draw_character(draw, x, y, s, skin):
    """Blockowa postac jak na grafice: korona, czarno-zolty stroj, peleryna."""
    u = s / 10.0  # jednostka
    # peleryna
    draw.polygon([(x + 0.6 * u, y + 3.0 * u), (x - 1.15 * u, y + 9.6 * u),
                  (x + 1.2 * u, y + 9.8 * u), (x + 1.6 * u, y + 3.4 * u)],
                 fill=(20, 20, 24), outline=_hex(skin["trim"]))
    draw.polygon([(x + 4.4 * u, y + 3.0 * u), (x + 5.65 * u, y + 9.4 * u),
                  (x + 3.8 * u, y + 9.8 * u), (x + 3.4 * u, y + 3.4 * u)],
                 fill=(20, 20, 24), outline=_hex(skin["trim"]))
    # nogi i buty
    draw.rectangle([x + 1.1 * u, y + 7.2 * u, x + 2.3 * u, y + 9.7 * u], fill=_hex(skin["pants"]))
    draw.rectangle([x + 2.7 * u, y + 7.2 * u, x + 3.9 * u, y + 9.7 * u], fill=_hex(skin["pants"]))
    draw.rectangle([x + 1.0 * u, y + 9.4 * u, x + 2.4 * u, y + 10 * u], fill=(245, 245, 245))
    draw.rectangle([x + 2.6 * u, y + 9.4 * u, x + 4.0 * u, y + 10 * u], fill=(245, 245, 245))
    draw.rectangle([x + 1.0 * u, y + 9.75 * u, x + 2.4 * u, y + 10 * u], fill=_hex(skin["trim"]))
    draw.rectangle([x + 2.6 * u, y + 9.75 * u, x + 4.0 * u, y + 10 * u], fill=_hex(skin["trim"]))
    # tulow
    draw.rectangle([x + 0.9 * u, y + 3.1 * u, x + 4.1 * u, y + 7.3 * u],
                   fill=_hex(skin["top"]), outline=(0, 0, 0))
    draw.rectangle([x + 0.9 * u, y + 3.1 * u, x + 4.1 * u, y + 3.45 * u], fill=_hex(skin["trim"]))
    draw.rectangle([x + 0.9 * u, y + 6.9 * u, x + 4.1 * u, y + 7.3 * u], fill=_hex(skin["trim"]))
    draw_banana(draw, x + 2.5 * u, y + 5.6 * u, 0.85 * u, angle=-25)
    # rece
    draw.rectangle([x - 0.15 * u, y + 3.2 * u, x + 0.9 * u, y + 6.6 * u], fill=_hex(skin["top"]))
    draw.rectangle([x + 4.1 * u, y + 3.2 * u, x + 5.15 * u, y + 6.6 * u], fill=_hex(skin["top"]))
    draw.rectangle([x - 0.15 * u, y + 6.1 * u, x + 0.9 * u, y + 6.6 * u], fill=_hex(skin["trim"]))
    draw.rectangle([x + 4.1 * u, y + 6.1 * u, x + 5.15 * u, y + 6.6 * u], fill=_hex(skin["trim"]))
    draw.rectangle([x - 0.1 * u, y + 6.6 * u, x + 0.85 * u, y + 7.4 * u], fill=_hex(skin["skin"]))
    draw.rectangle([x + 4.15 * u, y + 6.6 * u, x + 5.1 * u, y + 7.4 * u], fill=_hex(skin["skin"]))
    # glowa
    draw.rectangle([x + 1.0 * u, y + 0.9 * u, x + 4.0 * u, y + 3.2 * u],
                   fill=_hex(skin["skin"]), outline=(0, 0, 0))
    draw.rectangle([x + 1.0 * u, y + 0.9 * u, x + 4.0 * u, y + 1.75 * u], fill=_hex(skin["hair"]))
    draw.rectangle([x + 1.0 * u, y + 1.75 * u, x + 1.45 * u, y + 2.6 * u], fill=_hex(skin["hair"]))
    draw.rectangle([x + 3.55 * u, y + 1.75 * u, x + 4.0 * u, y + 2.6 * u], fill=_hex(skin["hair"]))
    for ex in (1.55, 3.0):
        draw.rectangle([x + ex * u, y + 2.05 * u, x + (ex + 0.5) * u, y + 2.45 * u],
                       fill=(255, 255, 255))
        draw.rectangle([x + (ex + 0.18) * u, y + 2.05 * u, x + (ex + 0.5) * u, y + 2.45 * u],
                       fill=(43, 108, 216))
    draw.rectangle([x + 2.15 * u, y + 2.75 * u, x + 2.85 * u, y + 2.9 * u], fill=(160, 90, 70))
    # korona
    cx, cy = x + 2.5 * u, y + 0.85 * u
    draw.polygon([(cx - 1.15 * u, cy), (cx - 1.15 * u, cy - 0.75 * u),
                  (cx - 0.55 * u, cy - 0.3 * u), (cx, cy - 0.95 * u),
                  (cx + 0.55 * u, cy - 0.3 * u), (cx + 1.15 * u, cy - 0.75 * u),
                  (cx + 1.15 * u, cy)], fill=(255, 210, 31), outline=(146, 96, 0))
    for dx in (-1.15, 0, 1.15):
        draw.ellipse([cx + dx * u - 0.13 * u, cy - 1.05 * u,
                      cx + dx * u + 0.13 * u, cy - 0.79 * u], fill=(255, 235, 130))


def render_background(w, h, theme_key, skin_id, custom_bg=""):
    """Tlo jak z grafiki: zachod, wioska, drzewa, trawa, postac, pszczola, banan."""
    from PIL import Image, ImageDraw, ImageFilter
    if custom_bg and os.path.isfile(custom_bg):
        try:
            img = Image.open(custom_bg).convert("RGB")
            scale = max(w / img.width, h / img.height)
            img = img.resize((int(img.width * scale) + 1, int(img.height * scale) + 1))
            x = (img.width - w) // 2
            y = (img.height - h) // 2
            img = img.crop((x, y, x + w, y + h))
            dark = Image.new("RGB", (w, h), (0, 0, 0))
            img = Image.blend(img, dark, 0.18)
            d = ImageDraw.Draw(img, "RGBA")
            skin = next((s for s in SKINS if s["id"] == skin_id), SKINS[0])
            draw_character(d, int(w * 0.115), int(h * 0.235), int(h * 0.62), skin)
            draw_banana(d, int(w * 0.925), int(h * 0.80), int(h * 0.075), angle=15)
            return img
        except Exception:
            pass
    th = THEMES.get(theme_key, THEMES["banan"])
    top, mid, low = _hex(th["sky_top"]), _hex(th["sky_mid"]), _hex(th["sky_low"])
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img, "RGBA")
    horizon = int(h * 0.72)
    for yy in range(horizon):
        t = yy / max(1, horizon)
        col = _mix(top, mid, t * 1.6) if t < 0.62 else _mix(mid, low, (t - 0.62) / 0.38)
        d.line([(0, yy), (w, yy)], fill=col)
    # slonce z poswiata
    sx, sy, sr = int(w * 0.50), int(h * 0.30), int(h * 0.20)
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([sx - sr * 2, sy - sr * 2, sx + sr * 2, sy + sr * 2], fill=(255, 190, 60, 110))
    img = Image.alpha_composite(img.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([sx - sr // 2, sy - sr // 2, sx + sr // 2, sy + sr // 2], fill=(255, 224, 130, 235))
    # gwiazdy / iskry
    import random
    rnd = random.Random(42)
    for _ in range(90):
        x, y = rnd.randrange(w), rnd.randrange(int(h * 0.45))
        r = rnd.choice([1, 1, 2])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 240, 190, rnd.randrange(90, 220)))
    # chmury blockowe
    for cx, cy, cw in [(0.16, 0.16, 0.16), (0.78, 0.13, 0.19), (0.62, 0.24, 0.12), (0.30, 0.09, 0.11)]:
        bx, by, bw = int(w * cx), int(h * cy), int(w * cw)
        for i in range(4):
            d.rectangle([bx + i * bw // 5, by + (i % 2) * 8, bx + i * bw // 5 + bw // 3, by + 22],
                        fill=(255, 205, 220, 95))
    # dalekie wzgorza i drzewa
    d.polygon([(0, horizon), (0, int(h * 0.52)), (int(w * 0.22), int(h * 0.60)),
               (int(w * 0.42), int(h * 0.55)), (int(w * 0.65), int(h * 0.62)),
               (int(w * 0.85), int(h * 0.54)), (w, int(h * 0.60)), (w, horizon)],
              fill=(46, 84, 52, 255))
    def tree(tx, ty, ts, col=(38, 110, 46)):
        d.rectangle([tx - ts * 0.06, ty, tx + ts * 0.06, ty + ts * 0.45], fill=(92, 60, 32))
        for i, (ox, oy, ow) in enumerate([(0, -0.55, 0.62), (-0.28, -0.32, 0.5), (0.28, -0.32, 0.5),
                                          (0, -0.12, 0.72)]):
            d.rectangle([tx + (ox - ow / 2) * ts, ty + oy * ts,
                         tx + (ox + ow / 2) * ts, ty + (oy + 0.34) * ts],
                        fill=col + (255,) if len(col) == 3 else col)
    for tx, ty, ts in [(0.045, 0.58, 0.34), (0.30, 0.62, 0.26), (0.70, 0.60, 0.30),
                       (0.955, 0.56, 0.38), (0.86, 0.64, 0.24)]:
        tree(int(w * tx), int(h * ty), int(h * ts))
    # domek wioski z zapalonymi oknami (lewy srodek, jak na grafice)
    hx, hy, hw, hh = int(w * 0.295), int(h * 0.40), int(w * 0.135), int(h * 0.30)
    d.rectangle([hx, hy, hx + hw, hy + hh], fill=(120, 92, 64))
    for i in range(6):
        d.line([(hx, hy + i * hh // 6), (hx + hw, hy + i * hh // 6)], fill=(92, 68, 44), width=2)
    d.polygon([(hx - 14, hy + 6), (hx + hw // 2, hy - int(h * 0.085)), (hx + hw + 14, hy + 6)],
              fill=(74, 48, 34))
    for wx, wy in [(0.16, 0.18), (0.62, 0.18), (0.16, 0.55), (0.62, 0.55)]:
        d.rectangle([hx + hw * wx, hy + hh * wy, hx + hw * wx + hw * 0.22, hy + hh * wy + hh * 0.2],
                    fill=(255, 196, 64), outline=(60, 40, 20), width=3)
    # drugi domek po prawej w tle
    hx2, hy2, hw2, hh2 = int(w * 0.735), int(h * 0.47), int(w * 0.085), int(h * 0.20)
    d.rectangle([hx2, hy2, hx2 + hw2, hy2 + hh2], fill=(104, 80, 58))
    d.polygon([(hx2 - 10, hy2 + 4), (hx2 + hw2 // 2, hy2 - int(h * 0.06)), (hx2 + hw2 + 10, hy2 + 4)],
              fill=(64, 42, 30))
    d.rectangle([hx2 + hw2 * 0.35, hy2 + hh2 * 0.3, hx2 + hw2 * 0.65, hy2 + hh2 * 0.6],
                fill=(255, 196, 64), outline=(60, 40, 20), width=3)
    # ziemia: trawa + bloki ziemi
    d.rectangle([0, horizon, w, h], fill=(74, 52, 34))
    bs = max(24, w // 36)
    for x in range(0, w, bs):
        for yy in range(horizon, h, bs):
            shade = 8 if ((x // bs) + (yy // bs)) % 2 else 0
            d.rectangle([x, yy, x + bs - 2, yy + bs - 2],
                        fill=(74 + shade, 52 + shade, 34 + shade))
    d.rectangle([0, horizon, w, horizon + bs], fill=(86, 176, 62))
    for x in range(0, w, bs):
        shade = 14 if (x // bs) % 2 else 0
        d.rectangle([x, horizon, x + bs - 2, horizon + bs - 2], fill=(86 + shade, 176 + shade, 62))
        d.polygon([(x, horizon + bs), (x + bs // 3, horizon + bs + 12), (x + 2 * bs // 3, horizon + bs)],
                  fill=(86 + shade, 176 + shade, 62))
    # kwiatki
    for _ in range(46):
        x, y = rnd.randrange(w), rnd.randrange(horizon + 6, int(h * 0.90))
        col = rnd.choice([(255, 90, 120), (255, 220, 80), (255, 255, 255), (200, 130, 255)])
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=col + (255,))
        d.line([(x, y + 3), (x, y + 10)], fill=(60, 140, 50), width=2)
    # kamienna platforma pod postacia
    px, py = int(w * 0.055), int(h * 0.855)
    d.rectangle([px, py, px + int(w * 0.24), py + int(h * 0.035)], fill=(128, 128, 134),
                outline=(70, 70, 78), width=3)
    for i in range(1, 5):
        d.line([(px + i * int(w * 0.24) // 5, py), (px + i * int(w * 0.24) // 5, py + int(h * 0.035))],
               fill=(90, 90, 98), width=2)
    skin = next((s for s in SKINS if s["id"] == skin_id), SKINS[0])
    draw_character(d, int(w * 0.115), int(h * 0.235), int(h * 0.62), skin)
    # pszczola
    bx, by, bs2 = int(w * 0.705), int(h * 0.50), int(h * 0.055)
    d.ellipse([bx - bs2, by - bs2 * 0.72, bx + bs2, by + bs2 * 0.72], fill=(250, 200, 40),
              outline=(60, 40, 0), width=3)
    for i, fx in enumerate((-0.35, 0.12)):
        d.rectangle([bx + fx * bs2, by - bs2 * 0.66, bx + (fx + 0.3) * bs2, by + bs2 * 0.66],
                    fill=(35, 28, 20))
    d.ellipse([bx - bs2 * 0.5, by - bs2 * 1.45, bx + bs2 * 0.25, by - bs2 * 0.55],
              fill=(220, 240, 255, 200), outline=(255, 255, 255))
    d.ellipse([bx + bs2 * 0.55, by - bs2 * 0.28, bx + bs2 * 0.78, by - bs2 * 0.05], fill=(20, 20, 20))
    # duzy banan w prawym dolnym rogu
    draw_banana(d, int(w * 0.925), int(h * 0.80), int(h * 0.075), angle=15)
    # winieta
    vig = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.rectangle([0, int(h * 0.86), w, h], fill=(0, 0, 0, 90))
    vd.rectangle([0, 0, w, int(h * 0.05)], fill=(0, 0, 0, 70))
    img = Image.alpha_composite(img, vig)
    return img.convert("RGB")


# ---------------------------------------------------------------- GUI
def resource_path(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    p = os.path.join(base, name)
    if os.path.isfile(p):
        return p
    p2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), name)
    return p2 if os.path.isfile(p2) else p


class BananClientApp:
    def __init__(self, root):
        import tkinter as tk
        self.tk = tk
        self.root = root
        self.settings = load_settings()
        self.busy = False
        self.hover = None
        self.show_versions = True
        self.show_more_versions = self.settings["version"] in VERSIONS_MORE
        self.anim_t = 0
        self._bg_cache = {}
        self._photo = None
        root.title(APP_NAME)
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        w, h = min(1280, max(1024, sw - 60)), min(720, max(600, sh - 90))
        root.geometry("%dx%d+%d+%d" % (w, h, max(0, (sw - w) // 2), max(0, (sh - h) // 2)))
        root.minsize(980, 580)
        root.configure(bg="#12081f")
        try:
            ico = resource_path("bananclient.ico")
            if sys.platform.startswith("win") and os.path.isfile(ico):
                root.iconbitmap(ico)
            png = resource_path("bananclient.png")
            if os.path.isfile(png):
                self._icon = tk.PhotoImage(file=png)
                root.iconphoto(True, self._icon)
        except Exception:
            pass
        self.canvas = tk.Canvas(root, highlightthickness=0, bg="#12081f")
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self.draw())
        self.canvas.bind("<Motion>", self._motion)
        self.canvas.bind("<Button-1>", self._click)
        root.bind("<Return>", lambda e: self.play())
        self.status = ""
        self.progress = -1
        self.draw()
        self._animate()
        if self.settings.get("check_updates"):
            threading.Thread(target=self._update_check, args=(False,), daemon=True).start()

    # ---------- pomocnicze
    @property
    def theme(self):
        return THEMES.get(self.settings["theme"], THEMES["banan"])

    def font(self, size, bold=True, italic=False, family=None):
        fams = [family] if family else []
        fams += ["Arial Black", "Segoe UI", "DejaVu Sans", "Arial"]
        import tkinter.font as tkfont
        avail = set(tkfont.families(self.root))
        fam = next((f for f in fams if f in avail), "TkDefaultFont")
        style = ("bold" if bold else "") + (" italic" if italic else "")
        return (fam, int(size), style.strip()) if style.strip() else (fam, int(size))

    def save(self):
        save_settings(self.settings)

    def set_status(self, text, progress=-1):
        self.status, self.progress = text, progress
        self.root.after(0, self.draw)

    def _update_check(self, manual):
        found = check_github_update()
        def show():
            from tkinter import messagebox
            if found:
                tag, url = found
                if messagebox.askyesno(APP_NAME,
                        "Jest nowa wersja Banan Client: %s\nPobrać ją teraz?" % tag):
                    webbrowser.open(url)
            elif manual:
                messagebox.showinfo(APP_NAME,
                    "Masz najnowszą wersję Banan Client v%s." % VERSION)
        self.root.after(0, show)

    # ---------- rysowanie
    def _background(self, w, h):
        key = (w, h, self.settings["theme"], self.settings["skin"],
               self.settings.get("custom_bg", ""))
        if key not in self._bg_cache:
            from PIL import ImageTk
            img = render_background(w, h, self.settings["theme"],
                                    self.settings["skin"],
                                    self.settings.get("custom_bg", ""))
            self._bg_cache = {key: ImageTk.PhotoImage(img)}
        return self._bg_cache[key]

    def _rr(self, x1, y1, x2, y2, r, **kw):
        c = self.canvas
        pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
               x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
        return c.create_polygon(pts, smooth=True, **kw)

    def draw(self):
        c = self.canvas
        w, h = max(640, c.winfo_width()), max(420, c.winfo_height())
        if w <= 1 or h <= 1:
            return
        self.W, self.H = w, h
        c.delete("all")
        self.buttons = []  # (id, x1, y1, x2, y2)
        try:
            self._photo = self._background(w, h)
            c.create_image(0, 0, image=self._photo, anchor="nw")
        except Exception:
            c.create_rectangle(0, 0, w, h, fill="#241038", outline="")
        accent = self.theme["accent"]
        self._draw_account(w, h, accent)
        self._draw_top_icons(w, h, accent)
        self._draw_logo(w, h, accent)
        self._draw_menu(w, h, accent)
        if self.show_versions:
            self._draw_versions(w, h, accent)
        self._draw_bottom(w, h, accent)
        if self.settings.get("animated_bg"):
            self._draw_sparkles(w, h)
        if self.status:
            self._rr(w * 0.30, h * 0.845, w * 0.70, h * 0.895, 12,
                     fill="#0d0d12", outline=accent, width=2)
            c.create_text(w * 0.50, h * 0.862, text=self.status, fill="#ffffff",
                          font=self.font(max(10, h * 0.018), bold=False))
            if self.progress >= 0:
                bw = w * 0.36
                x1 = w * 0.50 - bw / 2
                c.create_rectangle(x1, h * 0.878, x1 + bw, h * 0.886,
                                   fill="#333340", outline="")
                c.create_rectangle(x1, h * 0.878, x1 + bw * min(1, self.progress),
                                   h * 0.886, fill=accent, outline="")

    def _draw_sparkles(self, w, h):
        c = self.canvas
        import math
        for i in range(16):
            x = (i * 173 + self.anim_t * (6 + i % 5)) % w
            y = (i * 97) % int(h * 0.55) + 12 + math.sin(self.anim_t / 6.0 + i) * 6
            r = 2 + (i % 3)
            c.create_oval(x - r, y - r, x + r, y + r, fill="#ffe98a", outline="")

    def _animate(self):
        if self.settings.get("animated_bg"):
            self.anim_t += 1
            if self.anim_t % 3 == 0:
                self.draw()
        self.root.after(90, self._animate)

    def _draw_account(self, w, h, accent):
        c = self.canvas
        acc = active_account(self.settings)
        name = acc["name"] if acc else "Gość"
        x1, y1, x2, y2 = 16, 14, 16 + w * 0.235, 14 + h * 0.105
        hov = self.hover == "account"
        self._rr(x1, y1, x2, y2, 16, fill="#101016",
                 outline=accent if hov else "#3a3a48", width=3 if hov else 2)
        # awatar
        ax, ay, asz = x1 + 12, y1 + 10, y2 - y1 - 20
        skin = next((s for s in SKINS if s["id"] == self.settings["skin"]), SKINS[0])
        c.create_rectangle(ax, ay, ax + asz, ay + asz, fill=skin["skin"], outline="#000")
        c.create_rectangle(ax, ay, ax + asz, ay + asz * 0.34, fill=skin["hair"], outline="")
        for fx in (0.22, 0.62):
            c.create_rectangle(ax + asz * fx, ay + asz * 0.48,
                               ax + asz * (fx + 0.16), ay + asz * 0.64, fill="#2b6cd8", outline="")
        c.create_text(ax + asz + 14, y1 + (y2 - y1) * 0.34, text=name, anchor="w",
                      fill="#ffffff", font=self.font(max(13, h * 0.026)))
        online = bool(acc)
        c.create_oval(ax + asz + 14, y1 + (y2 - y1) * 0.60, ax + asz + 26,
                      y1 + (y2 - y1) * 0.60 + 12,
                      fill="#2ee66b" if online else "#ff5964", outline="")
        c.create_text(ax + asz + 32, y1 + (y2 - y1) * 0.68,
                      text="Online" if online else "Zaloguj się", anchor="w",
                      fill="#2ee66b" if online else "#ffb3ba",
                      font=self.font(max(11, h * 0.021), bold=False))
        c.create_text(x2 - 24, (y1 + y2) / 2, text="⌄", fill="#ffffff",
                      font=self.font(max(16, h * 0.032)))
        self.buttons.append(("account", x1, y1, x2, y2))

    def _draw_top_icons(self, w, h, accent):
        c = self.canvas
        icons = [("settings", "⚙"), ("themes", "🎨"), ("stats", "📊"), ("help", "?")]
        sz = h * 0.075
        x = w - 16 - len(icons) * (sz + 10)
        for bid, glyph in icons:
            hov = self.hover == bid
            self._rr(x, 14, x + sz, 14 + sz, 14, fill="#101016",
                     outline=accent if hov else "#3a3a48", width=3 if hov else 2)
            c.create_text(x + sz / 2, 14 + sz / 2, text=glyph,
                          fill=accent if hov else "#ffffff",
                          font=self.font(max(15, h * 0.030)))
            self.buttons.append((bid, x, 14, x + sz, 14 + sz))
            x += sz + 10

    def _draw_logo(self, w, h, accent):
        c = self.canvas
        cx, cy = w * 0.50, h * 0.155
        size = max(30, h * 0.082)
        # korona nad B
        kx, ky = cx - w * 0.155, cy - size * 0.95
        c.create_polygon(kx - 26, ky + 14, kx - 26, ky - 14, kx - 10, ky + 2,
                         kx, ky - 22, kx + 12, ky + 2, kx + 27, ky - 14,
                         kx + 27, ky + 14, fill="#ffd21f", outline="#926000", width=2)
        for dx, dy in [(-26, -18), (0, -26), (27, -18)]:
            c.create_oval(kx + dx - 5, ky + dy - 5, kx + dx + 5, ky + dy + 5,
                          fill="#ffeb82", outline="#926000")
        for dx, dy, col in [(4, 5, "#000000"), (0, 0, accent)]:
            c.create_text(cx + dx, cy + dy, text="BANAN", fill=col,
                          font=self.font(size, italic=True))
        for dx, dy, col in [(4, 5, "#000000"), (0, 0, "#ffffff")]:
            c.create_text(cx + dx, cy + size * 0.92 + dy, text="CLIENT", fill=col,
                          font=self.font(size * 0.92, italic=True))
        c.create_text(cx + w * 0.145, cy - size * 0.25, text="🍌",
                      font=self.font(size * 0.95))
        c.create_text(cx, cy + size * 1.62, text="—  Gra bez ograniczeń!  —",
                      fill="#ffffff", font=self.font(max(13, h * 0.026), italic=True))

    def _menu_button(self, bid, x1, y1, x2, y2, label, icon, fill, fg="#ffffff",
                     outline=None, big=False):
        c = self.canvas
        hov = self.hover == bid
        grow = 3 if hov else 0
        if hov:
            self._rr(x1 - 5, y1 - 5, x2 + 5, y2 + 5, 18, fill="",
                     outline=self.theme["accent"], width=3)
        self._rr(x1 - grow, y1 - grow, x2 + grow, y2 + grow, 16, fill=fill,
                 outline=outline or ("#000000" if not hov else self.theme["accent"]),
                 width=3 if hov else 2)
        h = self.H
        c.create_text(x1 + (x2 - x1) * 0.16, (y1 + y2) / 2, text=icon, fill=fg,
                      font=self.font(max(16, h * (0.038 if big else 0.030))))
        c.create_text((x1 + x2) / 2 + 14, (y1 + y2) / 2, text=label, fill=fg,
                      font=self.font(max(16, h * (0.040 if big else 0.031)), italic=big))
        if not big and bid != "exit":
            c.create_text(x2 - 26, (y1 + y2) / 2, text="›", fill=fg,
                          font=self.font(max(18, h * 0.036)))
        self.buttons.append((bid, x1, y1, x2, y2))

    def _draw_menu(self, w, h, accent):
        cx = w * 0.50
        bw = w * 0.315
        x1, x2 = cx - bw / 2, cx + bw / 2
        y = h * 0.352
        bh = h * 0.071
        gap = h * 0.012
        label = "Graj" if not self.busy else "Ładowanie…"
        self._menu_button("play", x1, y, x2, y + bh * 1.08, label, "▶",
                          accent, fg="#141414", big=True)
        y += bh * 1.08 + gap
        items = [("versions", "Wybór wersji", "📶"),
                 ("account_add", "Dodaj konto", "👤"),
                 ("skins", "Skórki", "👕"),
                 ("mods", "Mody i dodatki", "🧩")]
        for bid, lab, icon in items:
            self._menu_button(bid, x1, y, x2, y + bh, lab, icon, "#14141c",
                              outline="#3a3a48")
            y += bh + gap
        ew = bw * 0.52
        self._menu_button("exit", cx - ew / 2, y + gap * 0.4, cx + ew / 2,
                          y + gap * 0.4 + bh * 0.82, "Wyjdź", "⏻", "#d90429")

    def _draw_versions(self, w, h, accent):
        c = self.canvas
        versions = list(VERSIONS_MAIN) + (VERSIONS_MORE if self.show_more_versions else [])
        x2 = w - 16
        x1 = x2 - w * 0.205
        y1 = h * 0.205
        row = h * 0.058
        y2 = y1 + row * (len(versions) + 2) + 16
        y2 = min(y2, h * 0.90)
        self._rr(x1, y1, x2, y2, 16, fill="#101016", outline="#3a3a48", width=2)
        c.create_text(x1 + 18, y1 + row * 0.55, text="🧊  Wersje gry", anchor="w",
                      fill="#ffffff", font=self.font(max(14, h * 0.027)))
        y = y1 + row + 6
        for v in versions:
            if y + row > y2 - row - 8:
                break
            sel = v == self.settings["version"]
            hov = self.hover == "ver:" + v
            self._rr(x1 + 10, y, x2 - 10, y + row - 7, 10,
                     fill=accent if sel else ("#262633" if hov else "#1a1a24"),
                     outline=accent if hov else "")
            c.create_text(x1 + 24, y + (row - 7) / 2, text=v, anchor="w",
                          fill="#141414" if sel else "#ffffff",
                          font=self.font(max(13, h * 0.025)))
            if v == VERSIONS_MAIN[0]:
                bx2 = x2 - 20
                self._rr(bx2 - 92, y + 7, bx2, y + row - 14, 8, fill="#2ee66b", outline="")
                c.create_text(bx2 - 46, y + (row - 7) / 2, text="Najnowsza",
                              fill="#062b12", font=self.font(max(10, h * 0.017)))
            self.buttons.append(("ver:" + v, x1 + 10, y, x2 - 10, y + row - 7))
            y += row
        lab = "Mniej wersji ⌃" if self.show_more_versions else "Więcej wersji…  ⌄"
        c.create_text(x1 + 24, y2 - row * 0.48, text=lab, anchor="w",
                      fill="#cfcfe0", font=self.font(max(12, h * 0.022), bold=False))
        self.buttons.append(("ver_more", x1 + 10, y2 - row, x2 - 10, y2 - 6))

    def _draw_bottom(self, w, h, accent):
        c = self.canvas
        y1, y2 = h * 0.905, h - 8
        acc = active_account(self.settings)
        cells = [
            ("👑", "Twoje konto", (acc["name"] if acc else "Gość") + "  ●"),
            ("⚡", "Wersja klienta", "v" + VERSION),
            ("🚀", "Optymalizacja", "+ FPS" if self.settings.get("fps_opt") else "wyłączona"),
            ("⭐", "Dodatkowe funkcje", "Custom HUD, motywy i więcej!"),
        ]
        cw = w * 0.172
        x = 12
        for icon, title, sub in cells:
            self._rr(x, y1, x + cw, y2, 12, fill="#0d0d12", outline="#2c2c38", width=1)
            c.create_text(x + 24, (y1 + y2) / 2, text=icon, fill=accent,
                          font=self.font(max(15, h * 0.030)))
            c.create_text(x + 48, y1 + (y2 - y1) * 0.34, text=title, anchor="w",
                          fill="#ffffff", font=self.font(max(11, h * 0.020)))
            c.create_text(x + 48, y1 + (y2 - y1) * 0.70, text=sub, anchor="w",
                          fill="#b9b9cc", font=self.font(max(10, h * 0.018), bold=False))
            x += cw + 8
        c.create_text(w - 18, (y1 + y2) / 2, text="Banan Client 🍌", anchor="e",
                      fill=accent, font=self.font(max(14, h * 0.027), italic=True))

    # ---------- mysz
    def _hit(self, x, y):
        for bid, x1, y1, x2, y2 in reversed(self.buttons):
            if x1 <= x <= x2 and y1 <= y <= y2:
                return bid
        return None

    def _motion(self, e):
        bid = self._hit(e.x, e.y)
        if bid != self.hover:
            self.hover = bid
            self.canvas.configure(cursor="hand2" if bid else "")
            self.draw()

    def _click(self, e):
        bid = self._hit(e.x, e.y)
        if not bid:
            return
        if bid == "play":
            self.play()
        elif bid == "exit":
            self.save()
            self.root.destroy()
        elif bid == "versions":
            self.show_versions = not self.show_versions
            self.draw()
        elif bid == "ver_more":
            self.show_more_versions = not self.show_more_versions
            self.draw()
        elif bid.startswith("ver:"):
            self.settings["version"] = bid[4:]
            self.save()
            self.set_status("Wybrana wersja: %s" % bid[4:])
            self.root.after(1600, lambda: self.set_status(""))
        elif bid in ("account", "account_add"):
            self.account_dialog()
        elif bid == "skins":
            self.skins_dialog()
        elif bid == "mods":
            self.mods_dialog()
        elif bid == "settings":
            self.settings_dialog()
        elif bid == "themes":
            self.themes_dialog()
        elif bid == "stats":
            self.stats_dialog()
        elif bid == "help":
            self.help_dialog()


    # ---------- okna
    def _dialog(self, title, w=560, h=520):
        tk = self.tk
        win = tk.Toplevel(self.root)
        win.title(title)
        win.configure(bg="#14141c")
        win.transient(self.root)
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        h = min(h, sh - 90)
        win.geometry("%dx%d+%d+%d" % (w, h, (sw - w) // 2, max(10, (sh - h) // 2)))
        tk.Label(win, text=title, bg="#14141c", fg=self.theme["accent"],
                 font=self.font(18, italic=True)).pack(pady=(14, 8))
        body = tk.Frame(win, bg="#14141c")
        body.pack(fill="both", expand=True, padx=20)
        return win, body

    def _btn(self, parent, text, cmd, primary=False):
        tk = self.tk
        b = tk.Button(parent, text=text, command=cmd, relief="flat", cursor="hand2",
                      font=self.font(12), padx=14, pady=8,
                      bg=self.theme["accent"] if primary else "#262633",
                      fg="#141414" if primary else "#ffffff",
                      activebackground="#ffe14d" if primary else "#34344a",
                      activeforeground="#141414" if primary else "#ffffff")
        return b

    def _label(self, parent, text, size=11, color="#e8e8f2", bold=False, wrap=500):
        return self.tk.Label(parent, text=text, bg="#14141c", fg=color,
                             font=self.font(size, bold=bold), wraplength=wrap,
                             justify="left", anchor="w")

    def settings_dialog(self):
        tk = self.tk
        win, body = self._dialog("⚙  Ustawienia", 600, 640)
        s = self.settings
        self._label(body, "Pamięć RAM dla Minecrafta:  %d GB" % s["ram_gb"],
                    13, bold=True).pack(anchor="w", pady=(6, 0))
        ram = tk.IntVar(value=s["ram_gb"])
        ram_lab = self._label(body, "", 11, "#b9b9cc")
        def ram_changed(v):
            s["ram_gb"] = int(float(v))
            ram_lab.configure(text="%d GB — więcej RAM = płynniejsza gra przy modach, "
                                   "ale nie dawaj więcej niż połowę pamięci komputera."
                              % s["ram_gb"])
            self.save()
        tk.Scale(body, from_=1, to=16, orient="horizontal", variable=ram,
                 command=ram_changed, bg="#14141c", fg="#ffffff",
                 highlightthickness=0, troughcolor="#262633",
                 activebackground=self.theme["accent"], length=520).pack(fill="x")
        ram_lab.pack(anchor="w")
        ram_changed(s["ram_gb"])

        checks = [
            ("fps_opt", "Optymalizacja FPS (lepsze ustawienia Javy i grafiki)"),
            ("animated_bg", "Animowane tło (iskry i ruch)"),
            ("check_updates", "Automatycznie sprawdzaj aktualizacje klienta"),
        ]
        for key, lab in checks:
            var = tk.BooleanVar(value=bool(s.get(key)))
            def toggled(k=key, v=var):
                s[k] = bool(v.get())
                if k == "fps_opt":
                    s["mods"]["fps"] = bool(v.get())
                self.save()
                self.draw()
            tk.Checkbutton(body, text=lab, variable=var, command=toggled,
                           bg="#14141c", fg="#ffffff", selectcolor="#262633",
                           activebackground="#14141c", activeforeground="#ffffff",
                           font=self.font(11, bold=False), anchor="w").pack(fill="x", pady=3)

        self._label(body, "Własne tło (obrazek zamiast zachodu słońca):",
                    12, bold=True).pack(anchor="w", pady=(14, 4))
        bg_lab = self._label(body, s.get("custom_bg") or "brak — tło Banan Client",
                             10, "#b9b9cc")
        bg_lab.pack(anchor="w")
        row = tk.Frame(body, bg="#14141c")
        row.pack(anchor="w", pady=6)
        def pick_bg():
            from tkinter import filedialog
            p = filedialog.askopenfilename(
                title="Wybierz tło", filetypes=[("Obrazy", "*.png *.jpg *.jpeg *.bmp")])
            if p:
                s["custom_bg"] = p
                self._bg_cache = {}
                bg_lab.configure(text=p)
                self.save()
                self.draw()
        def clear_bg():
            s["custom_bg"] = ""
            self._bg_cache = {}
            bg_lab.configure(text="brak — tło Banan Client")
            self.save()
            self.draw()
        self._btn(row, "Wybierz obrazek…", pick_bg).pack(side="left", padx=(0, 8))
        self._btn(row, "Usuń tło", clear_bg).pack(side="left")

        self._label(body, "Motyw kolorystyczny:", 12, bold=True).pack(anchor="w", pady=(12, 4))
        trow = tk.Frame(body, bg="#14141c")
        trow.pack(anchor="w")
        for key, th in THEMES.items():
            tk.Button(trow, text="●", command=lambda k=key: self._set_theme(k),
                      bg="#14141c", fg=th["accent"], relief="flat", cursor="hand2",
                      font=self.font(20), activebackground="#14141c").pack(side="left", padx=4)

        brow = tk.Frame(body, bg="#14141c")
        brow.pack(pady=18)
        self._btn(brow, "Sprawdź aktualizacje", lambda: self._update_check(True)).pack(
            side="left", padx=6)
        self._btn(brow, "Gotowe", win.destroy, primary=True).pack(side="left", padx=6)

    def _set_theme(self, key):
        self.settings["theme"] = key
        self._bg_cache = {}
        self.save()
        self.draw()

    def themes_dialog(self):
        tk = self.tk
        win, body = self._dialog("🎨  Motywy", 460, 420)
        for key, th in THEMES.items():
            sel = self.settings["theme"] == key
            b = tk.Button(body, text=("✔ " if sel else "") + th["name"],
                          command=lambda k=key: (self._set_theme(k), win.destroy()),
                          bg=th["accent"] if sel else "#262633",
                          fg="#141414" if sel else "#ffffff", relief="flat",
                          cursor="hand2", font=self.font(13), pady=10)
            b.pack(fill="x", pady=5)
        self._btn(body, "Zamknij", win.destroy).pack(pady=12)

    def stats_dialog(self):
        s = self.settings["stats"]
        win, body = self._dialog("📊  Statystyki", 460, 380)
        mins = int(s.get("play_seconds", 0)) // 60
        acc = active_account(self.settings)
        lines = [
            "Konto: %s" % (acc["name"] if acc else "brak (zaloguj się)"),
            "Wybrana wersja gry: %s" % self.settings["version"],
            "Uruchomień gry: %d" % s.get("launches", 0),
            "Czas w grze: %d godz. %d min" % (mins // 60, mins % 60),
            "Ostatnia gra: %s" % (s.get("last_played") or "jeszcze nie grano"),
            "Wersja klienta: v%s" % VERSION,
        ]
        for line in lines:
            self._label(body, line, 13).pack(anchor="w", pady=5)
        self._btn(body, "Zamknij", win.destroy, primary=True).pack(pady=16)

    def help_dialog(self):
        win, body = self._dialog("?  Pomoc", 600, 560)
        texts = [
            ("Jak grać?", "Kliknij Dodaj konto i zaloguj się kontem Microsoft, "
             "które ma kupionego Minecrafta Java. Potem wybierz wersję gry "
             "i kliknij Graj — klient sam pobierze grę i ją uruchomi."),
            ("Czy to legalne?", "Tak. Banan Client loguje tylko przez Microsoft "
             "i uruchamia oryginalnego Minecrafta z Twojego konta. Bez konta "
             "z grą gra się nie uruchomi."),
            ("Więcej FPS", "Włącz Optymalizację FPS w ustawieniach (⚙), ustaw "
             "RAM na 4–8 GB i w Modach włącz Fabric."),
            ("Skórki", "Wybierz skórkę z galerii. Po zalogowaniu kontem "
             "Microsoft skórka ustawi się też na Twoim koncie Minecraft."),
            ("Aktualizacje", "Klient sam sprawdza nowe wersje na GitHubie "
             "(%s) i pyta, czy pobrać." % GITHUB_REPO),
        ]
        for title, text in texts:
            self._label(body, title, 13, self.theme["accent"], bold=True).pack(
                anchor="w", pady=(10, 2))
            self._label(body, text, 11).pack(anchor="w")
        self._btn(body, "Zamknij", win.destroy, primary=True).pack(pady=16)

    def skins_dialog(self):
        tk = self.tk
        win, body = self._dialog("👕  Galeria skórek", 640, 560)
        self._label(body, "Kliknij skórkę, żeby ją wybrać. Postać na ekranie "
                          "głównym zmieni się od razu.", 11, "#b9b9cc").pack(anchor="w", pady=(0, 10))
        grid = tk.Frame(body, bg="#14141c")
        grid.pack()
        for i, skin in enumerate(SKINS):
            cell = tk.Frame(grid, bg="#1d1d28", padx=8, pady=8)
            cell.grid(row=i // 4, column=i % 4, padx=6, pady=6)
            cv = tk.Canvas(cell, width=92, height=132, bg="#2a1a3e", highlightthickness=0)
            cv.pack()
            self._draw_mini_skin(cv, skin)
            sel = self.settings["skin"] == skin["id"]
            tk.Label(cell, text=("✔ " if sel else "") + skin["name"], bg="#1d1d28",
                     fg=self.theme["accent"] if sel else "#ffffff",
                     font=self.font(10)).pack(pady=(6, 2))
            self._btn(cell, "Wybierz", lambda sk=skin: self._pick_skin(sk, win),
                      primary=sel).pack()
        self._btn(body, "Zamknij", win.destroy).pack(pady=14)

    def _draw_mini_skin(self, cv, skin):
        # mala postac 92x132
        cv.create_rectangle(28, 8, 64, 44, fill=skin["skin"], outline="#000")
        cv.create_rectangle(28, 8, 64, 22, fill=skin["hair"], outline="")
        cv.create_rectangle(34, 30, 42, 37, fill="#2b6cd8", outline="")
        cv.create_rectangle(50, 30, 58, 37, fill="#2b6cd8", outline="")
        cv.create_rectangle(24, 44, 68, 86, fill=skin["top"], outline="#000")
        cv.create_rectangle(24, 44, 68, 50, fill=skin["trim"], outline="")
        cv.create_text(46, 68, text="🍌", font=self.font(15))
        cv.create_rectangle(12, 44, 24, 80, fill=skin["top"], outline="#000")
        cv.create_rectangle(68, 44, 80, 80, fill=skin["top"], outline="#000")
        cv.create_rectangle(28, 86, 44, 124, fill=skin["pants"], outline="#000")
        cv.create_rectangle(48, 86, 64, 124, fill=skin["pants"], outline="#000")

    def _pick_skin(self, skin, win):
        self.settings["skin"] = skin["id"]
        self._bg_cache = {}
        self.save()
        self.draw()
        win.destroy()
        acc = active_account(self.settings)
        if acc and acc.get("refresh_token"):
            self.set_status("Ustawiam skórkę %s na koncie…" % skin["name"])
            threading.Thread(target=self._apply_skin_online, args=(skin,),
                             daemon=True).start()
        else:
            self.set_status("Skórka: %s (zaloguj się, żeby ustawić na koncie)" % skin["name"])
            self.root.after(2600, lambda: self.set_status(""))

    def _apply_skin_online(self, skin):
        # Generuje PNG skina 64x64 i wysyla na konto Minecraft (API Mojang).
        try:
            from PIL import Image
            img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
            px = img.load()
            def fill(x1, y1, x2, y2, col):
                r, g, b = _hex(col)
                for yy in range(y1, y2):
                    for xx in range(x1, x2):
                        px[xx, yy] = (r, g, b, 255)
            fill(8, 8, 16, 16, skin["skin"]); fill(16, 8, 24, 16, skin["skin"])
            fill(0, 8, 8, 16, skin["skin"]); fill(24, 8, 32, 16, skin["skin"])
            fill(8, 0, 16, 8, skin["hair"]); fill(16, 0, 24, 8, skin["hair"])
            fill(40, 8, 48, 16, skin["hair"]); fill(32, 8, 40, 16, skin["hair"])
            fill(20, 20, 28, 32, skin["top"]); fill(28, 20, 36, 32, skin["top"])
            fill(16, 20, 20, 32, skin["top"]); fill(32, 20, 40, 32, skin["top"])
            fill(44, 20, 48, 32, skin["top"]); fill(48, 20, 52, 32, skin["top"])
            fill(4, 20, 8, 32, skin["pants"]); fill(8, 20, 12, 32, skin["pants"])
            path = os.path.join(data_dir(), "skin-%s.png" % skin["id"])
            os.makedirs(data_dir(), exist_ok=True)
            img.save(path)
            token = self._refresh_token()
            if not token:
                raise RuntimeError("brak tokenu")
            import urllib.request
            boundary = "----BananClientBoundary"
            with open(path, "rb") as f:
                png = f.read()
            body = (("--%s\r\nContent-Disposition: form-data; name=\"variant\"\r\n\r\nclassic\r\n"
                     "--%s\r\nContent-Disposition: form-data; name=\"file\"; "
                     "filename=\"skin.png\"\r\nContent-Type: image/png\r\n\r\n"
                     % (boundary, boundary)).encode() + png +
                    ("\r\n--%s--\r\n" % boundary).encode())
            req = urllib.request.Request(
                "https://api.minecraftservices.com/minecraft/profile/skins",
                data=body, method="POST",
                headers={"Authorization": "Bearer " + token,
                         "Content-Type": "multipart/form-data; boundary=" + boundary})
            with urllib.request.urlopen(req, timeout=20) as r:
                ok = r.status in (200, 204)
            self.set_status("Skórka %s ustawiona na koncie ✔" % skin["name"] if ok
                            else "Nie udało się ustawić skórki na koncie")
        except Exception:
            self.set_status("Skórka wybrana lokalnie (konto: nie udało się wysłać)")
        self.root.after(3000, lambda: self.set_status(""))

    def mods_dialog(self):
        tk = self.tk
        win, body = self._dialog("🧩  Mody i dodatki", 600, 560)
        for mod in MODS:
            var = tk.BooleanVar(value=bool(self.settings["mods"].get(mod["id"])))
            def toggled(mid=mod["id"], v=var):
                self.settings["mods"][mid] = bool(v.get())
                if mid == "fps":
                    self.settings["fps_opt"] = bool(v.get())
                self.save()
                self.draw()
            row = tk.Frame(body, bg="#1d1d28", padx=12, pady=8)
            row.pack(fill="x", pady=5)
            tk.Checkbutton(row, text=mod["name"], variable=var, command=toggled,
                           bg="#1d1d28", fg="#ffffff", selectcolor="#262633",
                           activebackground="#1d1d28", activeforeground="#ffffff",
                           font=self.font(13), anchor="w").pack(anchor="w")
            self._label(row, mod["desc"], 10, "#b9b9cc").pack(anchor="w", padx=26)
        self._label(body, "Fabric instaluje się sam przy pierwszym kliknięciu Graj. "
                          "Własne mody .jar wrzuć do folderu mods w .minecraft.",
                    10, "#b9b9cc").pack(anchor="w", pady=(10, 4))
        row = tk.Frame(body, bg="#14141c")
        row.pack(pady=10)
        def open_mods():
            d = os.path.join(minecraft_dir(self.settings), "mods")
            os.makedirs(d, exist_ok=True)
            try:
                if sys.platform.startswith("win"):
                    os.startfile(d)
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", d])
                else:
                    subprocess.Popen(["xdg-open", d])
            except Exception:
                pass
        self._btn(row, "Otwórz folder mods", open_mods).pack(side="left", padx=6)
        self._btn(row, "Gotowe", win.destroy, primary=True).pack(side="left", padx=6)

    def account_dialog(self):
        tk = self.tk
        win, body = self._dialog("👤  Konto Microsoft", 600, 580)
        accs = self.settings.get("accounts") or []
        if accs:
            self._label(body, "Twoje konta:", 13, bold=True).pack(anchor="w", pady=(4, 6))
            for i, acc in enumerate(accs):
                row = tk.Frame(body, bg="#1d1d28", padx=12, pady=8)
                row.pack(fill="x", pady=4)
                active = i == self.settings.get("active_account", -1)
                tk.Label(row, text=("● " if active else "○ ") + acc.get("name", "?"),
                         bg="#1d1d28", fg=self.theme["accent"] if active else "#ffffff",
                         font=self.font(13)).pack(side="left")
                def use(idx=i):
                    self.settings["active_account"] = idx
                    self.save(); self.draw(); win.destroy()
                def remove(idx=i):
                    del self.settings["accounts"][idx]
                    if self.settings["active_account"] >= len(self.settings["accounts"]):
                        self.settings["active_account"] = len(self.settings["accounts"]) - 1
                    self.save(); self.draw(); win.destroy(); self.account_dialog()
                self._btn(row, "Usuń", remove).pack(side="right", padx=4)
                if not active:
                    self._btn(row, "Użyj", use).pack(side="right", padx=4)
        self._label(body, "Zaloguj się kontem Microsoft, które ma kupionego "
                          "Minecrafta Java. Otworzy się przeglądarka — wpisz tam "
                          "swój email i hasło Microsoft (klient ich nie widzi).",
                    11).pack(anchor="w", pady=(14, 8))
        cid = tk.StringVar(value=self.settings.get("client_id", ""))
        if not self.settings.get("client_id"):
            self._label(body, "Jednorazowo: wklej Client ID aplikacji Azure "
                              "(portal.azure.com → App registrations, redirect URI: "
                              + REDIRECT_URI + "). Bez tego Microsoft nie pozwoli "
                              "się zalogować żadnemu launcherowi.", 10, "#ffb3ba").pack(anchor="w", pady=(0, 6))
            tk.Entry(body, textvariable=cid, bg="#262633", fg="#ffffff",
                     insertbackground="#ffffff", font=self.font(11, bold=False),
                     relief="flat").pack(fill="x", pady=(0, 10), ipady=6)
        status = self._label(body, "", 11, "#b9b9cc")
        status.pack(anchor="w", pady=6)
        def login():
            self.settings["client_id"] = cid.get().strip()
            self.save()
            if not self.settings["client_id"]:
                status.configure(text="Najpierw wklej Client ID aplikacji Azure.")
                return
            status.configure(text="Otwieram przeglądarkę Microsoft…")
            threading.Thread(target=self._microsoft_login,
                             args=(win, status), daemon=True).start()
        row = tk.Frame(body, bg="#14141c")
        row.pack(pady=10)
        self._btn(row, "Zaloguj przez Microsoft", login, primary=True).pack(side="left", padx=6)
        self._btn(row, "Zamknij", win.destroy).pack(side="left", padx=6)

    def _microsoft_login(self, win, status_label):
        def say(text):
            self.root.after(0, lambda: status_label.configure(text=text))
        try:
            import minecraft_launcher_lib as mll
            from http.server import BaseHTTPRequestHandler, HTTPServer
            from urllib.parse import urlparse, parse_qs
            client_id = self.settings["client_id"]
            url, state, verifier = mll.microsoft_account.get_secure_login_data(
                client_id, REDIRECT_URI)
            result = {}
            class Handler(BaseHTTPRequestHandler):
                def do_GET(self):
                    q = parse_qs(urlparse(self.path).query)
                    result["code"] = (q.get("code") or [""])[0]
                    result["state"] = (q.get("state") or [""])[0]
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.end_headers()
                    self.wfile.write("<h2>Banan Client: zalogowano. "
                                     "Możesz zamknąć tę kartę.</h2>".encode("utf-8"))
                def log_message(self, *a):
                    pass
            server = HTTPServer(("127.0.0.1", 8765), Handler)
            server.timeout = 300
            webbrowser.open(url)
            say("Czekam na zalogowanie w przeglądarce…")
            server.handle_request()
            server.server_close()
            if not result.get("code") or result.get("state") != state:
                say("Logowanie przerwane albo kod się nie zgadza. Spróbuj jeszcze raz.")
                return
            say("Sprawdzam konto Minecraft…")
            data = mll.microsoft_account.complete_login(
                client_id, None, REDIRECT_URI, result["code"], verifier)
            name = data["name"]
            acc = {"name": name, "uuid": data["id"],
                   "refresh_token": data.get("refresh_token", "")}
            accs = [a for a in self.settings.get("accounts", []) if a.get("uuid") != acc["uuid"]]
            accs.append(acc)
            self.settings["accounts"] = accs
            self.settings["active_account"] = len(accs) - 1
            self.save()
            say("Zalogowano jako %s ✔" % name)
            self.root.after(0, self.draw)
            self.root.after(1200, win.destroy)
        except Exception as e:
            name = type(e).__name__
            if "AccountNotOwnMinecraft" in name:
                say("To konto Microsoft nie ma kupionego Minecrafta Java.")
            elif "AzureAppNotPermitted" in name:
                say("Aplikacja Azure nie ma zgody na logowanie do Minecrafta "
                    "(trzeba ją zgłosić do Mojanga).")
            else:
                say("Nie udało się zalogować (%s). Sprawdź internet i Client ID." % name)

    def _refresh_token(self):
        """Odswieza token konta; zwraca access token Minecrafta albo None."""
        acc = active_account(self.settings)
        if not acc or not acc.get("refresh_token") or not self.settings.get("client_id"):
            return None
        try:
            import minecraft_launcher_lib as mll
            data = mll.microsoft_account.complete_refresh(
                self.settings["client_id"], None, REDIRECT_URI, acc["refresh_token"])
            acc["name"] = data.get("name", acc["name"])
            acc["uuid"] = data.get("id", acc["uuid"])
            if data.get("refresh_token"):
                acc["refresh_token"] = data["refresh_token"]
            self.save()
            return data.get("access_token")
        except Exception:
            return None


    # ---------- gra
    def play(self):
        if self.busy:
            return
        acc = active_account(self.settings)
        if not acc:
            self.set_status("Najpierw zaloguj się kontem Microsoft z Minecraftem")
            self.root.after(400, self.account_dialog)
            self.root.after(3000, lambda: self.set_status(""))
            return
        self.busy = True
        self.draw()
        threading.Thread(target=self._play_thread, daemon=True).start()

    def _play_thread(self):
        version = self.settings["version"]
        try:
            import minecraft_launcher_lib as mll
        except Exception:
            self.set_status("Brak biblioteki minecraft_launcher_lib w programie")
            self.busy = False
            self.root.after(0, self.draw)
            return
        try:
            self.set_status("Odświeżam logowanie Microsoft…", 0.05)
            token = self._refresh_token()
            acc = active_account(self.settings)
            if not token:
                self.set_status("Sesja wygasła — zaloguj się jeszcze raz")
                self.root.after(600, self.account_dialog)
                return
            mc_dir = minecraft_dir(self.settings)
            os.makedirs(mc_dir, exist_ok=True)
            progress = {"max": 1, "value": 0}
            def cb_set_status(t):
                self.set_status(str(t), progress["value"] / max(1, progress["max"]))
            def cb_set_max(m):
                progress["max"] = max(1, m)
            def cb_set_progress(v):
                progress["value"] = v
                self.set_status("Pobieram Minecrafta %s…" % version,
                                v / max(1, progress["max"]))
            callback = {"setStatus": cb_set_status, "setMax": cb_set_max,
                        "setProgress": cb_set_progress}
            java = self.settings.get("java_path") or ""
            if not java:
                try:
                    java = mll.utils.get_java_executable() or ""
                except Exception:
                    java = ""
            launch_version = version
            if self.settings["mods"].get("fabric"):
                self.set_status("Instaluję Fabric dla %s…" % version, 0.15)
                mll.fabric.install_fabric(version, mc_dir, callback=callback,
                                          java=java or None)
                installed = mll.utils.get_installed_versions(mc_dir)
                fabric_ids = [v["id"] for v in installed
                              if "fabric" in v["id"] and version in v["id"]]
                if fabric_ids:
                    launch_version = sorted(fabric_ids)[-1]
            else:
                self.set_status("Sprawdzam pliki Minecrafta %s…" % version, 0.15)
                mll.install.install_minecraft_version(version, mc_dir, callback=callback)
            if not java:
                self.set_status("Pobieram Javę dla gry…", 0.8)
                try:
                    mll.install.install_jvm_runtime(version, mc_dir, callback=callback)
                    java = mll.runtime.get_executable_path(
                        mll.runtime.get_version_runtime_information(version, mc_dir)["name"]
                        if False else "java-runtime-delta", mc_dir) or ""
                except Exception:
                    java = ""
            apply_options_txt(mc_dir, self.settings)
            options = {
                "username": acc["name"],
                "uuid": acc["uuid"],
                "token": token,
                "jvmArguments": jvm_arguments(self.settings["ram_gb"],
                                              self.settings.get("fps_opt")),
                "launcherName": "BananClient",
                "launcherVersion": VERSION,
                "gameDirectory": mc_dir,
            }
            if java:
                options["executablePath"] = java
            cmd = mll.command.get_minecraft_command(launch_version, mc_dir, options)
            self.set_status("Uruchamiam Minecrafta %s… 🍌" % version, 1.0)
            start = time.time()
            proc = subprocess.Popen(cmd, cwd=mc_dir)
            stats = self.settings["stats"]
            stats["launches"] = stats.get("launches", 0) + 1
            stats["last_played"] = time.strftime("%Y-%m-%d %H:%M")
            self.save()
            self.root.after(2500, lambda: self.set_status(""))
            proc.wait()
            stats["play_seconds"] = stats.get("play_seconds", 0) + int(time.time() - start)
            self.save()
            self.set_status("Gra zamknięta. Dzięki za granie! 🍌")
            self.root.after(3000, lambda: self.set_status(""))
        except Exception as e:
            self.set_status("Błąd uruchamiania: %s" % type(e).__name__)
            self.root.after(5000, lambda: self.set_status(""))
        finally:
            self.busy = False
            self.root.after(0, self.draw)


def self_test():
    # ASCII-only output: konsola Windows w CI (cp1252) wywala polskie znaki.
    s = default_settings()
    assert s["version"] == "1.21.10" and VERSIONS_MAIN[0] == "1.21.10"
    assert VERSIONS_MAIN == ["1.21.10", "1.21.9", "1.21.8", "1.21.7", "1.21.6"]
    assert set(THEMES) >= {"banan"} and THEMES["banan"]["accent"] == "#FFD21F"
    assert len(SKINS) == 8 and len(MODS) == 5
    args = jvm_arguments(4, True)
    assert "-Xmx4G" in args and "-XX:+UseG1GC" in args
    assert jvm_arguments(8, False) == ["-Xmx8G", "-Xms4G"]
    assert is_newer("v1.0.1") and is_newer("1.1.0") and not is_newer("v1.0.0")
    assert parse_version("v2.10.3") == (2, 10, 3)
    assert active_account(s) is None
    s["accounts"] = [{"name": "Mateoo1233", "uuid": "x", "refresh_token": "r"}]
    s["active_account"] = 0
    assert active_account(s)["name"] == "Mateoo1233"
    # zapis/odczyt ustawien w katalogu tymczasowym
    import tempfile
    old = globals()["data_dir"]
    tmp = tempfile.mkdtemp()
    globals()["data_dir"] = lambda: tmp
    try:
        s["version"] = "1.21.8"
        s["ram_gb"] = 6
        save_settings(s)
        loaded = load_settings()
        assert loaded["version"] == "1.21.8" and loaded["ram_gb"] == 6
        assert loaded["accounts"][0]["name"] == "Mateoo1233"
    finally:
        globals()["data_dir"] = old
    # tlo renderuje sie i ma postac/niebo (rozne kolory)
    img = render_background(640, 360, "banan", "banan-king")
    assert img.size == (640, 360)
    colors = img.getcolors(maxcolors=1000000)
    assert colors and len(colors) > 200
    img2 = render_background(320, 200, "fiolet", "creeper")
    assert img2.size == (320, 200)
    # options.txt
    import tempfile as tf
    d = tf.mkdtemp()
    with open(os.path.join(d, "options.txt"), "w", encoding="utf-8") as f:
        f.write("gamma:0.5\nrenderDistance:12\n")
    st = default_settings()
    st["mods"]["fullbright"] = True
    assert apply_options_txt(d, st)
    txt = open(os.path.join(d, "options.txt"), encoding="utf-8").read()
    assert "gamma:1.0" in txt and "clouds:false" in txt
    try:
        import minecraft_launcher_lib  # noqa
        mll_ok = "yes"
    except Exception:
        mll_ok = "missing (ok poza exe)"
    print("Banan Client self-test OK: wersje, motywy, skorki, RAM/JVM, "
          "aktualizacje, ustawienia, tlo, options.txt; "
          "minecraft_launcher_lib=%s" % mll_ok)
    return 0


def main():
    if "--self-test" in sys.argv:
        return self_test()
    import tkinter as tk
    root = tk.Tk()
    app = BananClientApp(root)
    if "--screenshot" in sys.argv:
        # zrzut GUI do pliku (test wygladu): bananclient.py --screenshot plik.png
        idx = sys.argv.index("--screenshot")
        path = sys.argv[idx + 1] if idx + 1 < len(sys.argv) else "podglad-gui.png"
        def shot():
            root.update_idletasks()
            root.update()
            x, y = root.winfo_rootx(), root.winfo_rooty()
            w, h = root.winfo_width(), root.winfo_height()
            try:
                from PIL import ImageGrab
                ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(path)
            except Exception:
                # fallback: samo tlo w rozmiarze okna
                render_background(w, h, app.settings["theme"],
                                  app.settings["skin"]).save(path)
            print("screenshot:", path)
            root.destroy()
        root.after(900, shot)
    root.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
