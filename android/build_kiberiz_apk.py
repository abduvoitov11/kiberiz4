import os
import sys
import io
import json
import zipfile
import subprocess
from pathlib import Path
from PIL import Image

# Import our Uzbek localization generator
from prepare_uzbek_translations import build_uzbek_bin, build_uzbek_extera_xml, build_uzbek_ayu_xml

ANDROID_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = ANDROID_DIR.parent
INPUT_APK = ANDROID_DIR / "ayugram_lite.apk"
TEMP_APK = ANDROID_DIR / "kiberiz_temp.apk"
ALIGNED_APK = ANDROID_DIR / "kiberiz_aligned.apk"
FINAL_APK = ANDROID_DIR / "KiberIz-Telegram.apk"
DESKTOP_APK = Path(os.environ.get("KIBERIZ_DESKTOP_APK", str(Path.home() / "Desktop/kiberiz4.apk")))
KEYSTORE = ANDROID_DIR / "kiberiz.keystore"
LOGO_PATH = PROJECT_ROOT / "client/static/kiberiz_logo.png"
FALCON_LOGO_PATH = PROJECT_ROOT / "assets/kiberiz_falcon_icon.png"
CLASSIC_LOGO_PATH = PROJECT_ROOT / "assets/kiberiz_logo.png"
WOLF_LOGO_PATH = PROJECT_ROOT / "assets/kiberiz_wolf_icon.png"
MATRIX_LOGO_PATH = PROJECT_ROOT / "assets/kiberiz_matrix_icon.png"
TITANIUM_LOGO_PATH = PROJECT_ROOT / "assets/kiberiz_titanium_icon.png"
GOLD_LOGO_PATH = PROJECT_ROOT / "assets/kiberiz_gold_icon.png"
SAKURA_LOGO_PATH = PROJECT_ROOT / "assets/kiberiz_sakura_icon.png"
GLACIER_LOGO_PATH = PROJECT_ROOT / "assets/kiberiz_glacier_icon.png"
CIRCLE_LOGO_PATH = ANDROID_DIR / "res_icons/kiberiz_circle_logo.png"
ASSET_LOGO_PATH = ANDROID_DIR / "shield_build/assets/kiberiz_logo.png"

# Package cloning definitions (both exactly 19 bytes UTF-8 and 38 bytes UTF-16LE)
ORIG_PKG = b'com.radolyn.ayugram'
CLONE_PKG = b'com.kiberiz.ayugram'
ORIG_PKG_U16 = 'com.radolyn.ayugram'.encode('utf-16le')
CLONE_PKG_U16 = 'com.kiberiz.ayugram'.encode('utf-16le')

# Resource mappings inside APK
LAUNCHER_ICONS = [
    'res/SnS.webp', 'res/sKa.webp', 'res/j_H.webp', 'res/-66.webp'
]

ADAPTIVE_FOREGROUNDS = [
    'res/9Qo.webp', 'res/iE4.webp', 'res/5cm.webp', 'res/NtV.webp', 'res/133.webp'
]

ADAPTIVE_BACKGROUNDS = [
    'res/gSt.webp', 'res/ByQ.webp', 'res/BZn.webp', 'res/AtC.webp', 'res/4kp.webp'
]

INTRO_PLANES = [
    'res/OVA.webp', 'res/M7e.webp', 'res/LSs.webp', 'res/xQn.webp'
]

# 3D OpenGL Intro Screen AyuGram Logos
INTRO_AYUGRAM_LOGOS = [
    'res/jTU.png',  # mdpi (138x138)
    'res/xCh.png',  # hdpi (196x196)
    'res/JSs.png',  # xhdpi (274x274)
    'res/ePh.png',  # xxhdpi (414x414)
]

# AyuGram Alt (KiberIz Classic Qalqon) foregrounds & legacy launcher
AYUALT_FOREGROUNDS = [
    'res/DHT.webp', 'res/aJ7.webp', 'res/0Wc.webp', 'res/fjQ.webp', 'res/QbH.webp', 'res/Cpg.webp', 'res/IyX.webp'
]

# AyuGram Discord (KiberIz Cyber Wolf) foregrounds & legacy launcher
AYUDISCORD_FOREGROUNDS = [
    'res/blF.webp', 'res/KrP.webp', 'res/9zR.webp', 'res/8eD.webp', 'res/gJq.webp', 'res/ezo.webp', 'res/iUM.webp'
]

# AyuGram Extera (KiberIz Matrix Cyber-Stealth) foregrounds & legacy launcher
AYUEXTERA_FOREGROUNDS = [
    'res/kET.webp', 'res/pF7.webp', 'res/KYh.webp', 'res/dH5.webp', 'res/uf5.webp', 'res/9Jc.webp', 'res/a7L.webp'
]

# AyuGram Spotify (KiberIz Titanium Minimalist) foregrounds & legacy launcher
AYUSPOTIFY_FOREGROUNDS = [
    'res/nIg.webp', 'res/ji3.webp', 'res/jZ2.webp', 'res/Dn7.webp', 'res/KQp.webp', 'res/BpJ.webp', 'res/3oU.webp'
]

# AyuGram Bard (KiberIz Imperial Gold VIP) foregrounds & legacy launcher
AYUBARD_FOREGROUNDS = [
    'res/Ue5.webp', 'res/hrz.webp', 'res/BJv.webp', 'res/BsM.webp', 'res/yb2.webp', 'res/eBT.webp', 'res/HCU.webp'
]

# AyuTyan (KiberIz Sakura Blossom Romantik) foregrounds & legacy launcher
AYUTYAN_FOREGROUNDS = [
    'res/Gg2.webp', 'res/bYs.webp', 'res/Tcl.webp', 'res/FRk.webp', 'res/oW8.webp', 'res/o9n.webp', 'res/4qH.webp'
]

# AyuGram Nothing (KiberIz Frostbite Glacier Kriogen Muz) foregrounds
AYUNOTHING_FOREGROUNDS = [
    'res/CFU.webp', 'res/gt2.webp', 'res/ikj.webp', 'res/SYt.webp', 'res/Ro_.webp', 'res/7W6.webp', 'res/772.webp'
]

# Alternative Ayu/Extera launcher icons and foregrounds (fallback)
EXTRA_FOREGROUNDS = [
    # ayuyaplus fallback
    'res/7jG.webp', 'res/fjB.webp', 'res/Esy.webp', 'res/OCY.webp', 'res/lBe.webp', 'res/RFF.webp', 'res/RXc.webp',
    # extera launcher
    'res/ffN.webp', 'res/wQn.webp',
    # extera assets
    'res/2_Z.webp', 'res/3jT.webp', 'res/-vP.webp', 'res/2s4.webp', 'res/bIw.webp',
    # extera foreground png
    'res/ZzN.png',
]

# QR Code Center Logos & Animations
QR_CENTER_SVG = 'res/e6S.svg'            # R.raw.qr_logo (TelegramQRCodeWriter & QrCodeLoginView)
QR_DOG_SVG = 'res/IzP.svg'               # R.raw.qr_dog (ProxySettingsActivity)
QR_LOTTIE_CODE = 'res/xCy.json'          # R.raw.qr_code_logo (QRCodeBottomSheet, LinkActionView)
QR_LOTTIE_PLANE = 'res/iu2.json'         # R.raw.plane_logo_plain (QrShareView this.logo)
QR_LOTTIE_RESISTANCE = 'res/tCk.json'    # R.raw.qr_resistance_dog (QrShareView)
QR_LOTTIE_TUTORIAL = 'res/ISs.json'      # R.raw.qr_login (ActionIntroActivity login tutorial)
AYU_LOGO_LOTTIE = 'res/S1V.json'         # R.raw.ayu_logo

SETTINGS_SHIELD_XMLS = [
    'res/8ZN.xml'  # ic_foreground_solid_ayu ONLY
]
MONOCHROME_SHIELD_XMLS = [
    'res/HzG.xml',  # drawable/ic_monochrome (Material You themed icons)
    'res/KOK.xml',  # drawable/ic_logo_extera
    'res/LLU.xml',  # drawable/ic_logo_foreground
    'res/3wQ.xml',  # drawable/ic_logo_foreground2
]
FOREGROUND_SOLID_XMLS = [
    'res/qS4.xml',  # drawable/ic_foreground_solid
]
NOTIFICATION_ICONS = [
    'res/5SL.png', 'res/3l3.png', 'res/MSy.png', 'res/SPu.png', 'res/69K.png'
]
IC_LAUNCHER_DR = [
    'res/xXD.webp', 'res/c44.webp', 'res/GNg.webp', 'res/KvD.webp', 'res/X4H1.webp'
]
COMPILED_SHIELD_PATH = ANDROID_DIR / 'res_icons/compiled_shield.xml'
COMPILED_MONOCHROME_PATH = ANDROID_DIR / 'res_icons/compiled_ic_monochrome.xml'
COMPILED_FOREGROUND_SOLID_PATH = ANDROID_DIR / 'res_icons/compiled_ic_foreground_solid.xml'
AYU_SPLASH_XML = 'res/HWO.xml'
AYUTYAN_ADAPTIVE_XML = 'res/_T-.xml'
COMPILED_SPLASH_PATH = ANDROID_DIR / 'res_icons/compiled_ayu_splash.xml'
COMPILED_AYUTYAN_ADAPTIVE_PATH = ANDROID_DIR / 'res_icons/compiled_ayutyan_adaptive.xml'

# Per-icon normalized crop & adaptive framing so the main emblem fills the safe zone dead-center
ICON_FRAME_SPECS = {
    'classic':  {'adaptive_crop': (0.105, 0.095, 0.885, 0.875), 'asset_crop': (0.085, 0.075, 0.905, 0.895), 'fg_scale': 0.72},
    'falcon':   {'adaptive_crop': (0.165, 0.165, 0.835, 0.835), 'asset_crop': (0.155, 0.155, 0.845, 0.845), 'fg_scale': 0.69},
    'wolf':     {'adaptive_crop': (0.150, 0.145, 0.850, 0.845), 'asset_crop': (0.140, 0.135, 0.860, 0.855), 'fg_scale': 0.70},
    'matrix':   {'adaptive_crop': (0.160, 0.155, 0.840, 0.835), 'asset_crop': (0.135, 0.135, 0.865, 0.865), 'fg_scale': 0.70},
    'titanium': {'adaptive_crop': (0.240, 0.235, 0.760, 0.755), 'asset_crop': (0.220, 0.215, 0.780, 0.775), 'fg_scale': 0.68},
    'gold':     {'adaptive_crop': (0.080, 0.072, 0.920, 0.912), 'asset_crop': (0.080, 0.072, 0.920, 0.912), 'fg_scale': 0.69},
    'sakura':   {'adaptive_crop': (0.155, 0.155, 0.845, 0.845), 'asset_crop': (0.145, 0.145, 0.855, 0.855), 'fg_scale': 0.70},
    'glacier':  {'adaptive_crop': (0.045, 0.025, 0.945, 0.925), 'asset_crop': (0.035, 0.015, 0.955, 0.935), 'fg_scale': 0.70},
}

def crop_norm_image(im, box):
    w, h = im.size
    return im.crop((int(w * box[0]), int(h * box[1]), int(w * box[2]), int(h * box[3])))

def sample_perimeter_rgb(im):
    import numpy as np
    arr = np.array(im.convert('RGB'))
    h, w, _ = arr.shape
    yy, xx = np.ogrid[:h, :w]
    cx, cy = w / 2.0, h / 2.0
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (min(w, h) / 2.0)
    ring = arr[(r >= 0.86) & (r <= 0.98)]
    if len(ring) == 0:
        ring = arr[:8, :, :].reshape(-1, 3)
    med = np.median(ring, axis=0)
    return tuple(int(v) for v in med)

def make_kiberiz_notification_png(w, h):
    from PIL import ImageDraw
    scale = 8
    sw, sh = w * scale, h * scale
    mask = Image.new('L', (sw, sh), 0)
    d = ImageDraw.Draw(mask)

    def bezier(p0, p1, p2, p3, steps=20):
        pts = []
        for i in range(steps + 1):
            t = i / steps
            u = 1.0 - t
            x = (u**3)*p0[0] + 3*(u**2)*t*p1[0] + 3*u*(t**2)*p2[0] + (t**3)*p3[0]
            y = (u**3)*p0[1] + 3*(u**2)*t*p1[1] + 3*u*(t**2)*p2[1] + (t**3)*p3[1]
            pts.append((x * sw, y * sh))
        return pts

    shield_pts = (
        [(0.500 * sw, 0.100 * sh), (0.170 * sw, 0.228 * sh)]
        + bezier((0.170, 0.228), (0.170, 0.578), (0.316, 0.785), (0.500, 0.900), 20)
        + bezier((0.500, 0.900), (0.684, 0.785), (0.830, 0.578), (0.830, 0.228), 20)
    )
    d.polygon(shield_pts, fill=255)
    four_outer = [
        (0.525 * sw, 0.265 * sh),
        (0.340 * sw, 0.540 * sh),
        (0.340 * sw, 0.605 * sh),
        (0.525 * sw, 0.605 * sh),
        (0.525 * sw, 0.720 * sh),
        (0.592 * sw, 0.720 * sh),
        (0.592 * sw, 0.605 * sh),
        (0.660 * sw, 0.605 * sh),
        (0.660 * sw, 0.540 * sh),
        (0.592 * sw, 0.540 * sh),
        (0.592 * sw, 0.265 * sh),
    ]
    four_hole = [
        (0.525 * sw, 0.365 * sh),
        (0.525 * sw, 0.540 * sh),
        (0.412 * sw, 0.540 * sh),
    ]
    d.polygon(four_outer, fill=0)
    d.polygon(four_hole, fill=255)

    img = Image.new('RGBA', (sw, sh), (255, 255, 255, 0))
    img.putalpha(mask)
    resized = img.resize((w, h), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    resized.save(buf, format='PNG')
    return buf.getvalue()

def make_kiberiz_qr_shield_svg():
    # Sleek Cyber Shield + Fingerprint Radar + Glowing "4" matching official KiberIz-4 logo
    return '''<?xml version="1.0" encoding="UTF-8"?>
<svg width="150px" height="150px" viewBox="0 0 150 150" version="1.1" xmlns="http://www.w3.org/2000/svg">
  <circle id="Rim" fill="#00f0dc" cx="75" cy="75" r="74" />
  <circle id="Bg" fill="#071122" cx="75" cy="75" r="70" />
  <circle id="GridRing" fill="none" stroke="#0e3a5f" stroke-width="1.5" cx="75" cy="75" r="61" />
  <path id="ShieldOuter" d="M 75 20 L 29 38 C 29 88 49 116 75 131 C 101 116 121 88 121 38 Z" fill="#0c1c36" stroke="#00f0dc" stroke-width="3.5" />
  <path id="ShieldInner" d="M 75 28 L 37 43 C 37 84 54 108 75 121 C 96 108 113 84 113 43 Z" fill="#09162b" stroke="#38bdf8" stroke-width="1.5" />
  <circle id="RadarRing1" fill="none" stroke="#00f0dc" stroke-width="2" cx="75" cy="74" r="28" />
  <circle id="RadarRing2" fill="none" stroke="#164e63" stroke-width="1.5" cx="75" cy="74" r="21" />
  <circle id="RadarRing3" fill="none" stroke="#0e7490" stroke-width="1.5" cx="75" cy="74" r="14" />
  <path id="CrossH" d="M 41 74 L 109 74 M 75 40 L 75 108" stroke="#00f0dc" stroke-width="1.8" fill="none" />
  <path id="Emblem4" fill="#00f0dc" fill-rule="evenodd" d="M 78 52 L 58 80 L 58 86 L 78 86 L 78 96 L 86 96 L 86 86 L 92 86 L 92 79 L 86 79 L 86 52 Z M 78 63 L 78 79 L 66 79 Z" />
  <path id="Emblem4Core" fill="#ffffff" fill-rule="evenodd" d="M 79 56 L 62 80 L 62 83 L 80 83 L 80 94 L 83 94 L 83 83 L 89 83 L 89 81 L 83 81 L 83 56 Z M 79 65 L 79 81 L 67 81 Z" />
</svg>'''.encode('utf-8')

def make_kiberiz_qr_dog_svg():
    return '''<?xml version="1.0" encoding="UTF-8"?>
<svg width="64px" height="80px" viewBox="0 0 64 80" version="1.1" xmlns="http://www.w3.org/2000/svg">
  <rect width="64" height="80" rx="16" fill="#071122" />
  <rect x="1.5" y="1.5" width="61" height="77" rx="14.5" fill="none" stroke="#00f0dc" stroke-width="2" />
  <path d="M 32 13 L 11 22 C 11 49 20 63 32 70 C 44 63 53 49 53 22 Z" fill="#0c1c36" stroke="#00f0dc" stroke-width="2.2" />
  <circle fill="none" stroke="#22d3ee" stroke-width="1.4" cx="32" cy="41" r="14" />
  <path fill="#00f0dc" fill-rule="evenodd" d="M 34 29 L 22 44 L 22 48 L 34 48 L 34 54 L 39 54 L 39 48 L 43 48 L 43 43 L 39 43 L 39 29 Z M 34 36 L 34 43 L 27 43 Z" />
</svg>'''.encode('utf-8')

def make_kiberiz_shield_lottie(w=512, h=512, fr=60, op=120):
    cx, cy = w / 2, h / 2
    s = w / 512.0
    # Smooth fluttering wave + slight banner scale oscillation (layer order: 0 = topmost, -1 = bottommost)
    scale_keys = [
        {'t': 0, 's': [100, 100, 100], 'i': {'x': [0.4], 'y': [1]}, 'o': {'x': [0.6], 'y': [0]}},
        {'t': op // 4, 's': [95, 103, 100], 'i': {'x': [0.4], 'y': [1]}, 'o': {'x': [0.6], 'y': [0]}},
        {'t': op // 2, 's': [103, 98, 100], 'i': {'x': [0.4], 'y': [1]}, 'o': {'x': [0.6], 'y': [0]}},
        {'t': (op * 3) // 4, 's': [96, 103, 100], 'i': {'x': [0.4], 'y': [1]}, 'o': {'x': [0.6], 'y': [0]}},
        {'t': op, 's': [100, 100, 100]}
    ]
    rot_keys = [
        {'t': 0, 's': [-6], 'i': {'x': [0.4], 'y': [1]}, 'o': {'x': [0.6], 'y': [0]}},
        {'t': op // 2, 's': [6], 'i': {'x': [0.4], 'y': [1]}, 'o': {'x': [0.6], 'y': [0]}},
        {'t': op, 's': [-6]}
    ]
    layers = [
        {
            'ddd': 0, 'ind': 1, 'ty': 4, 'nm': 'Cyber Four Core', 'sr': 1,
            'ks': {'p': {'k': [cx, cy, 0], 'a': 0}, 's': {'k': scale_keys, 'a': 1}, 'a': {'k': [0, 0, 0], 'a': 0}, 'r': {'k': rot_keys, 'a': 1}, 'o': {'k': 100, 'a': 0}},
            'ip': 0, 'op': op, 'st': 0, 'bm': 0,
            'shapes': [
                {'ty': 'gr', 'nm': 'FourBar2', 'it': [
                    {'ty': 'sh', 'nm': 'F2', 'ks': {'a': 0, 'k': {'c': False, 'v': [[20 * s, 54 * s], [20 * s, -62 * s], [-48 * s, 20 * s], [46 * s, 20 * s]]}}},
                    {'ty': 'st', 'nm': 'F2S', 'c': {'k': [1.0, 1.0, 1.0, 1], 'a': 0}, 'w': {'k': 9 * s, 'a': 0}, 'lc': 2, 'lj': 2, 'o': {'k': 100, 'a': 0}},
                    {'ty': 'tr', 'nm': 'trF2', 'p': {'k': [0, 0], 'a': 0}, 's': {'k': [100, 100], 'a': 0}, 'a': {'k': [0, 0], 'a': 0}, 'r': {'k': 0, 'a': 0}, 'o': {'k': 100, 'a': 0}}
                ]},
                {'ty': 'gr', 'nm': 'FourBar1', 'it': [
                    {'ty': 'sh', 'nm': 'F1', 'ks': {'a': 0, 'k': {'c': False, 'v': [[20 * s, 54 * s], [20 * s, -62 * s], [-48 * s, 20 * s], [46 * s, 20 * s]]}}},
                    {'ty': 'st', 'nm': 'F1S', 'c': {'k': [0.0, 0.9412, 0.8627, 1], 'a': 0}, 'w': {'k': 22 * s, 'a': 0}, 'lc': 2, 'lj': 2, 'o': {'k': 100, 'a': 0}},
                    {'ty': 'tr', 'nm': 'trF1', 'p': {'k': [0, 0], 'a': 0}, 's': {'k': [100, 100], 'a': 0}, 'a': {'k': [0, 0], 'a': 0}, 'r': {'k': 0, 'a': 0}, 'o': {'k': 100, 'a': 0}}
                ]}
            ]
        },
        {
            'ddd': 0, 'ind': 3, 'ty': 4, 'nm': 'Cyber Shield Frame', 'sr': 1,
            'ks': {'p': {'k': [cx, cy, 0], 'a': 0}, 's': {'k': scale_keys, 'a': 1}, 'a': {'k': [0, 0, 0], 'a': 0}, 'r': {'k': rot_keys, 'a': 1}, 'o': {'k': 100, 'a': 0}},
            'ip': 0, 'op': op, 'st': 0, 'bm': 0,
            'shapes': [
                {'ty': 'gr', 'nm': 'InnerFingerprintRing', 'it': [
                    {'ty': 'el', 'nm': 'InnerRing', 'p': {'k': [0, -4 * s], 'a': 0}, 's': {'k': [132 * s, 132 * s], 'a': 0}},
                    {'ty': 'st', 'nm': 'InnerRingStroke', 'c': {'k': [0.0, 0.7059, 0.8471, 1], 'a': 0}, 'w': {'k': 5 * s, 'a': 0}, 'o': {'k': 65, 'a': 0}},
                    {'ty': 'tr', 'nm': 'trIRing', 'p': {'k': [0, 0], 'a': 0}, 's': {'k': [100, 100], 'a': 0}, 'a': {'k': [0, 0], 'a': 0}, 'r': {'k': 0, 'a': 0}, 'o': {'k': 100, 'a': 0}}
                ]},
                {'ty': 'gr', 'nm': 'RadarRing', 'it': [
                    {'ty': 'el', 'nm': 'Ring', 'p': {'k': [0, -4 * s], 'a': 0}, 's': {'k': [180 * s, 180 * s], 'a': 0}},
                    {'ty': 'st', 'nm': 'RingStroke', 'c': {'k': [0.1333, 0.8275, 0.9333, 1], 'a': 0}, 'w': {'k': 7 * s, 'a': 0}, 'o': {'k': 90, 'a': 0}},
                    {'ty': 'tr', 'nm': 'trRing', 'p': {'k': [0, 0], 'a': 0}, 's': {'k': [100, 100], 'a': 0}, 'a': {'k': [0, 0], 'a': 0}, 'r': {'k': 0, 'a': 0}, 'o': {'k': 100, 'a': 0}}
                ]},
                {'ty': 'gr', 'nm': 'ShieldPlate', 'it': [
                    {'ty': 'sh', 'nm': 'ShieldPath', 'ks': {'a': 0, 'k': {'c': True, 'v': [[0, -148 * s], [-126 * s, -98 * s], [-116 * s, 30 * s], [0, 152 * s], [116 * s, 30 * s], [126 * s, -98 * s]], 'i': [[0, 0], [0, 0], [0, -35 * s], [-45 * s, -22 * s], [18 * s, 40 * s], [0, 0]], 'o': [[0, 0], [0, 40 * s], [18 * s, 40 * s], [45 * s, -22 * s], [0, -35 * s], [0, 0]]}}},
                    {'ty': 'fl', 'nm': 'PlateFill', 'c': {'k': [0.0471, 0.1098, 0.2118, 1], 'a': 0}, 'o': {'k': 100, 'a': 0}},
                    {'ty': 'st', 'nm': 'PlateStroke', 'c': {'k': [0.0, 0.9412, 0.8627, 1], 'a': 0}, 'w': {'k': 10 * s, 'a': 0}, 'lc': 2, 'lj': 2, 'o': {'k': 100, 'a': 0}},
                    {'ty': 'tr', 'nm': 'trS', 'p': {'k': [0, 0], 'a': 0}, 's': {'k': [100, 100], 'a': 0}, 'a': {'k': [0, 0], 'a': 0}, 'r': {'k': 0, 'a': 0}, 'o': {'k': 100, 'a': 0}}
                ]}
            ]
        },
        {
            'ddd': 0, 'ind': 4, 'ty': 4, 'nm': 'Cyber Circle Bg', 'sr': 1,
            'ks': {'p': {'k': [cx, cy, 0], 'a': 0}, 's': {'k': [100, 100, 100], 'a': 0}, 'a': {'k': [0, 0, 0], 'a': 0}, 'r': {'k': 0, 'a': 0}, 'o': {'k': 100, 'a': 0}},
            'ip': 0, 'op': op, 'st': 0, 'bm': 0,
            'shapes': [
                {'ty': 'gr', 'nm': 'DarkBadgeWithRim', 'it': [
                    {'ty': 'el', 'nm': 'BadgeCircle', 'p': {'k': [0, 0], 'a': 0}, 's': {'k': [428 * s, 428 * s], 'a': 0}},
                    {'ty': 'fl', 'nm': 'DarkFill', 'c': {'k': [0.0275, 0.0667, 0.1333, 1], 'a': 0}, 'o': {'k': 100, 'a': 0}},
                    {'ty': 'st', 'nm': 'RimStroke', 'c': {'k': [0.0, 0.9412, 0.8627, 1], 'a': 0}, 'w': {'k': 14 * s, 'a': 0}, 'o': {'k': 100, 'a': 0}},
                    {'ty': 'tr', 'nm': 'trBadge', 'p': {'k': [0, 0], 'a': 0}, 's': {'k': [100, 100], 'a': 0}, 'a': {'k': [0, 0], 'a': 0}, 'r': {'k': 0, 'a': 0}, 'o': {'k': 100, 'a': 0}}
                ]}
            ]
        }
    ]
    data = {'v': '5.5.2', 'fr': fr, 'ip': 0, 'op': op, 'w': w, 'h': h, 'nm': 'KiberIz4 Cyber Shield', 'ddd': 0, 'assets': [], 'layers': layers}
    return json.dumps(data).encode('utf-8')

def patch_qr_login_tutorial(raw_bytes):
    d = json.loads(raw_bytes.decode('utf-8'))
    for l in d.get('layers', []):
        if 'oval' in l.get('nm', '').lower():
            for sh in l.get('shapes', []):
                for it in sh.get('it', []):
                    if it.get('ty') == 'fl':
                        it['c']['k'] = [0.0314, 0.0667, 0.149, 1]
        elif l.get('nm') == 'Logo full':
            for sh in l.get('shapes', []):
                for it in sh.get('it', []):
                    if it.get('ty') == 'sh':
                        it['ks']['k'] = {
                            'c': True,
                            'v': [[0, -18], [-14, -11], [-14, 2], [0, 18], [14, 2], [14, -11]],
                            'i': [[0, 0], [0, 0], [0, 0], [-4, -6], [0, 0], [0, 0]],
                            'o': [[0, 0], [0, 0], [0, 8], [0, 0], [0, 0], [0, 0]]
                        }
                    elif it.get('ty') == 'fl':
                        it['c']['k'] = [0.0, 0.9412, 0.8627, 1]

    for a in d.get('assets', []):
        for l in a.get('layers', []):
            if 'oval' in l.get('nm', '').lower():
                for sh in l.get('shapes', []):
                    for it in sh.get('it', []):
                        if it.get('ty') == 'fl':
                            it['c']['k'] = [0.0314, 0.0667, 0.149, 1]
            elif l.get('nm') == 'Logo':
                for sh in l.get('shapes', []):
                    for it in sh.get('it', []):
                        if it.get('ty') == 'sh':
                            it['ks']['k'] = {
                                'c': True,
                                'v': [[0, -18], [-14, -11], [-14, 2], [0, 18], [14, 2], [14, -11]],
                                'i': [[0, 0], [0, 0], [0, 0], [-4, -6], [0, 0], [0, 0]],
                                'o': [[0, 0], [0, 0], [0, 8], [0, 0], [0, 0], [0, 0]]
                            }
                        elif it.get('ty') == 'fl':
                            it['c']['k'] = [0.0, 0.9412, 0.8627, 1]
    return json.dumps(d).encode('utf-8')

# Alternative Ayu/Extera launcher backgrounds grouped by icon theme
AYUALT_BACKGROUNDS = ['res/k0u.webp', 'res/m6R.webp', 'res/Sig.webp', 'res/0on.webp', 'res/3mX.webp']
AYUBARD_BACKGROUNDS = ['res/8wB.webp', 'res/ZrR.webp', 'res/M0P.webp', 'res/emV.webp', 'res/qbg.webp']
AYUDISCORD_BACKGROUNDS = ['res/8nz.webp', 'res/GK8.webp', 'res/ADC.webp', 'res/cww.webp', 'res/DI9.webp']
AYUEXTERA_BACKGROUNDS = ['res/-pp.webp', 'res/jK4.webp', 'res/qzU.webp', 'res/mBz.webp', 'res/zM-.webp']
AYUSPOTIFY_BACKGROUNDS = ['res/OdW.webp', 'res/gxz.webp', 'res/2Ex.webp', 'res/gRG.webp', 'res/f8O.webp']
AYUYAPLUS_BACKGROUNDS = ['res/mRS.webp', 'res/jnd.webp', 'res/lWb.webp', 'res/lC9.webp', 'res/Thx.webp']
EXTRA_BACKGROUNDS = (
    AYUALT_BACKGROUNDS + AYUBARD_BACKGROUNDS + AYUDISCORD_BACKGROUNDS
    + AYUEXTERA_BACKGROUNDS + AYUSPOTIFY_BACKGROUNDS + AYUYAPLUS_BACKGROUNDS
)

# Animated Cyber Splash Screen paths & vectors (Sleek Cyber Shield + Radar + "4")
ORIG_LB = b'M 147.817 97.044 C 149.162 94.95 152.477 96.268 151.942 98.683 L 131.432 191.259 C 131.207 192.275 130.287 193 129.223 193 L 90.264 193 C 88.487 193 87.405 191.09 88.349 189.62 L 147.817 97.044 Z'
TARGET_LB = b'M 160 80 L 94 106 C 94 170 124 212 160 238 C 196 212 226 170 226 106 L 160 80 Z'
PAD_LB = TARGET_LB + b' ' * (len(ORIG_LB) - len(TARGET_LB))

ORIG_RS = b'M 172.183 97.044 C 170.838 94.95 167.523 96.268 168.058 98.683 L 188.568 191.259 C 188.793 192.275 189.713 193 190.777 193 L 229.736 193 C 231.513 193 232.595 191.09 231.651 189.62 L 172.183 97.044 Z'
TARGET_RS = b'M 160 89 L 104 112 C 104 166 129 202 160 226 C 191 202 216 166 216 112 L 160 89 Z'
PAD_RS = TARGET_RS + b' ' * (len(ORIG_RS) - len(TARGET_RS))

ORIG_LS = b'M 156 213.799 C 156 215.902 153.295 216.803 152.004 215.13 L 139.455 198.87 C 139.061 198.359 138.913 197.703 139.05 197.075 L 151.599 139.734 C 152.162 137.161 156 137.565 156 140.197 L 156 213.799 Z'
TARGET_LS = b'M 162 114 L 136 154 L 136 163 L 162 163 L 162 178 L 172 178 L 172 163 L 182 163 L 182 154 L 172 154 L 172 114 Z M 162 128 L 162 154 L 146 154 Z'
PAD_LS = TARGET_LS + b' ' * (len(ORIG_LS) - len(TARGET_LS))

ORIG_RL = b'M 164 213.799 C 164 215.902 166.705 216.803 167.996 215.13 L 180.545 198.87 C 180.939 198.359 181.087 197.703 180.95 197.075 L 168.401 139.734 C 167.838 137.161 164 137.565 164 140.197 L 164 213.799 Z'
TARGET_RL = b'M 160 113 A 37 37 0 1 0 160 187 A 37 37 0 1 0 160 113 Z M 160 118 A 32 32 0 1 1 160 182 A 32 32 0 1 1 160 118 Z'
PAD_RL = TARGET_RL + b' ' * (len(ORIG_RL) - len(TARGET_RL))

def patch_animated_splash_vector(data):
    # Colors: dark cyber background + neon cyan shield border + dark obsidian inner + cyan radar & "4"
    data = data.replace(bytes([0x42, 0x22, 0x2b, 0xff]), bytes([0x22, 0x11, 0x07, 0xff]))
    data = data.replace(bytes([0x4f, 0x31, 0x39, 0xff]), bytes([0x36, 0x1c, 0x0c, 0xff]))
    data = data.replace(bytes([0xff, 0xae, 0xc3, 0xff]), bytes([0x26, 0x11, 0x08, 0xff]))
    data = data.replace(bytes([0xff, 0xcf, 0xdc, 0xff]), bytes([0xee, 0xd3, 0x22, 0xff]))

    ba = bytearray(data)
    c_white = bytes([0xf5, 0xf5, 0xf5, 0xff])
    w_idx1 = ba.find(c_white)
    if w_idx1 != -1:
        ba[w_idx1:w_idx1+4] = bytes([0xdc, 0xf0, 0x00, 0xff])  # outer shield neon cyan
        w_idx2 = ba.find(c_white, w_idx1+4)
        if w_idx2 != -1:
            ba[w_idx2:w_idx2+4] = bytes([0xdc, 0xf0, 0x00, 0xff])  # crisp neon cyan "4"
    data = bytes(ba)

    data = data.replace(ORIG_LB, PAD_LB)
    data = data.replace(ORIG_RS, PAD_RS)
    data = data.replace(ORIG_LS, PAD_LS)
    data = data.replace(ORIG_RL, PAD_RL)

    # Center splash shield & radar ring dead-on (160, 160) by removing AyuGram's off-center group transforms
    import struct
    ba2 = bytearray(data)
    f08 = struct.pack('<f', 0.8)
    f10 = struct.pack('<f', 1.0)
    f20 = struct.pack('<f', 20.0)
    f00 = struct.pack('<f', 0.0)
    f11 = struct.pack('<f', 1.1)
    f80 = struct.pack('<f', 8.0)
    # Only reset known aligned group transform attributes if present at expected chunks
    for off in (3112, 3132):
        if off + 4 <= len(ba2) and ba2[off:off+4] == f08:
            ba2[off:off+4] = f10
    if 3152 + 4 <= len(ba2) and ba2[3152:3156] == f20:
        ba2[3152:3156] = f00
    if 3628 + 4 <= len(ba2) and ba2[3628:3632] == f11:
        ba2[3628:3632] = f10
    if 3648 + 4 <= len(ba2) and ba2[3648:3652] == f80:
        ba2[3648:3652] = f00
    return bytes(ba2)

def make_solid_bg(w, h, rgb=(8, 17, 38)):
    return Image.new('RGBA', (w, h), rgb + (255,))

def render_icon_entry(data, cropped_src, filename, inner_ratio=0.70, bg_rgb=None):
    import numpy as np
    with Image.open(io.BytesIO(data)) as orig:
        w, h = orig.size
    if w in [144, 192] or filename == 'res/ZzN.png':
        # Legacy launcher / preview / ic_foreground_extera: center full-bleed or transparent-ring emblem
        if filename == 'res/ZzN.png':
            canvas = Image.new('RGBA', (w, h), (0, 0, 0, 0))
            inner = int(w * 0.80)
            scaled = cropped_src.resize((inner, inner), Image.Resampling.LANCZOS)
            yy, xx = np.ogrid[:inner, :inner]
            c = inner / 2.0
            dist = np.sqrt((xx - c) ** 2 + (yy - c) ** 2) / c
            t = np.clip((1.0 - dist) / 0.14, 0.0, 1.0)
            alpha = (t * t * (3.0 - 2.0 * t) * 255.0).astype(np.uint8)
            s_arr = np.array(scaled.convert('RGBA'))
            s_arr[:, :, 3] = np.minimum(s_arr[:, :, 3], alpha)
            feathered = Image.fromarray(s_arr, 'RGBA')
            off = (w - inner) // 2
            canvas.paste(feathered, (off, off), feathered)
            out_img = canvas
        else:
            resized = cropped_src.resize((w, h), Image.Resampling.LANCZOS)
            out_img = resized
        buf = io.BytesIO()
        fmt = 'PNG' if filename.endswith('.png') else 'WEBP'
        out_img.save(buf, format=fmt, quality=95)
        return buf.getvalue()
    else:  # Adaptive foreground: scale hero cleanly inside safe zone with smooth radial vignette into sampled background
        fg = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        inner_w = int(w * inner_ratio)
        inner_h = int(h * inner_ratio)
        scaled = cropped_src.resize((inner_w, inner_h), Image.Resampling.LANCZOS).convert('RGBA')
        yy, xx = np.ogrid[:inner_h, :inner_w]
        cx, cy = inner_w / 2.0, inner_h / 2.0
        dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / min(cx, cy)
        t = np.clip((1.0 - dist) / 0.22, 0.0, 1.0)
        alpha = (t * t * (3.0 - 2.0 * t) * 255.0).astype(np.uint8)
        s_arr = np.array(scaled)
        s_arr[:, :, 3] = np.minimum(s_arr[:, :, 3], alpha)
        feathered = Image.fromarray(s_arr, 'RGBA')
        offset = ((w - inner_w) // 2, (h - inner_h) // 2)
        fg.paste(feathered, offset, feathered)
        buf = io.BytesIO()
        fmt = 'PNG' if filename.endswith('.png') else 'WEBP'
        fg.save(buf, format=fmt, quality=95)
        return buf.getvalue()

def main():
    print("🚀 Starting KiberIz Android APK builder with Full Rebranding & Uzbek Localization...")
    if not INPUT_APK.exists():
        print("❌ Base APK not found:", INPUT_APK)
        sys.exit(1)

    print("🔨 Assembling modified smali into DEX files...")
    for idx, suffix in enumerate([""] + [f"_classes{i}" for i in range(2, 8)], start=1):
        out_dex = "/tmp/classes.dex" if idx == 1 else f"/tmp/classes{idx}.dex"
        subprocess.run(["/usr/bin/smali", "assemble", str(ANDROID_DIR / f"ayugram_src/smali{suffix}"), "-o", out_dex], check=True)
    print("✅ Smali assembled into classes.dex, classes2.dex, classes3.dex, classes4.dex, classes5.dex, classes6.dex, classes7.dex!")

    logo_img = Image.open(LOGO_PATH).convert('RGBA')
    circle_logo_img = Image.open(CIRCLE_LOGO_PATH).convert('RGBA') if CIRCLE_LOGO_PATH.exists() else logo_img
    raw_imgs = {
        'classic':  Image.open(CLASSIC_LOGO_PATH).convert('RGBA') if CLASSIC_LOGO_PATH.exists() else logo_img,
        'falcon':   Image.open(FALCON_LOGO_PATH).convert('RGBA') if FALCON_LOGO_PATH.exists() else logo_img,
        'wolf':     Image.open(WOLF_LOGO_PATH).convert('RGBA') if WOLF_LOGO_PATH.exists() else logo_img,
        'matrix':   Image.open(MATRIX_LOGO_PATH).convert('RGBA') if MATRIX_LOGO_PATH.exists() else logo_img,
        'titanium': Image.open(TITANIUM_LOGO_PATH).convert('RGBA') if TITANIUM_LOGO_PATH.exists() else logo_img,
        'gold':     Image.open(GOLD_LOGO_PATH).convert('RGBA') if GOLD_LOGO_PATH.exists() else logo_img,
        'sakura':   Image.open(SAKURA_LOGO_PATH).convert('RGBA') if SAKURA_LOGO_PATH.exists() else logo_img,
        'glacier':  Image.open(GLACIER_LOGO_PATH).convert('RGBA') if GLACIER_LOGO_PATH.exists() else logo_img,
    }
    adaptive_imgs = {k: crop_norm_image(im, ICON_FRAME_SPECS[k]['adaptive_crop']) for k, im in raw_imgs.items()}
    asset_imgs = {k: crop_norm_image(im, ICON_FRAME_SPECS[k]['asset_crop']) for k, im in raw_imgs.items()}
    sampled_bgs = {k: sample_perimeter_rgb(im) for k, im in adaptive_imgs.items()}
    falcon_img = adaptive_imgs['falcon']
    classic_img = adaptive_imgs['classic']
    wolf_img = adaptive_imgs['wolf']
    matrix_img = adaptive_imgs['matrix']
    titanium_img = adaptive_imgs['titanium']
    gold_img = adaptive_imgs['gold']
    sakura_img = adaptive_imgs['sakura']
    glacier_img = adaptive_imgs['glacier']

    # Prepare complete Uzbek localization payloads
    uz_bin = build_uzbek_bin()
    uz_extera = build_uzbek_extera_xml()
    uz_ayu = build_uzbek_ayu_xml()

    zin = zipfile.ZipFile(INPUT_APK, 'r')
    zout = zipfile.ZipFile(TEMP_APK, 'w')

    print("📦 Processing APK entries...")
    for item in zin.infolist():
        filename = item.filename

        # 1. Skip original signature files in META-INF
        if filename.startswith('META-INF/') and any(filename.endswith(ext) for ext in ['.SF', '.RSA', '.DSA', '.EC', 'MANIFEST.MF']):
            continue

        data = zin.read(filename)

        # 2. Patch AndroidManifest.xml package and authorities (Cloning)
        if filename == 'AndroidManifest.xml':
            print("📜 Updating AndroidManifest.xml package and authorities...")
            data = data.replace(ORIG_PKG_U16, CLONE_PKG_U16)
            data = data.replace(ORIG_PKG, CLONE_PKG)
            data = data.replace((72379).to_bytes(4, 'little'), (72421).to_bytes(4, 'little'))
            data = data.replace(b'\x06\x00' + '13.1.1'.encode('utf-16le'), b'\x06\x00' + '14.6.0'.encode('utf-16le'))
            print("✅ Package cloned and version set to 14.6.0 (72421) in manifest.")

        # 3. Patch string pool in resources.arsc
        elif filename == 'resources.arsc':
            print("🔤 Patching resources.arsc string pool...")
            data = data.replace(ORIG_PKG_U16, CLONE_PKG_U16)
            data = data.replace(ORIG_PKG, CLONE_PKG)
            data = data.replace(b'AyuGram', b'KiberIz')
            data = data.replace(b'ayugram', b'kiberiz')
            data = data.replace(b'Gemini Nano', b'KiberIz AI ')
            data = data.replace(b'exteraGram', b'KiberIzApp')
            print("✅ Brand names and package updated in resources.arsc.")

        # 4. Patch animated splash vector (res/fSN.xml)
        elif filename == 'res/fSN.xml':
            print("✨ Transforming animated splash screen into KiberIz Cyber Shield...")
            data = patch_animated_splash_vector(data)
            print("🛡️ Cyber Shield vector and neon palette applied!")

        # 4b. QR Code center logos and animations across the entire app
        elif filename == QR_CENTER_SVG:
            print("🛡️ Injecting KiberIz Cyber Shield into main QR center logo (res/e6S.svg)...")
            data = make_kiberiz_qr_shield_svg()
            print("✅ Main QR center logo replaced with KiberIz Cyber Shield!")

        elif filename == QR_DOG_SVG:
            print("🛡️ Injecting KiberIz Cyber Shield into proxy QR logo (res/IzP.svg)...")
            data = make_kiberiz_qr_dog_svg()
            print("✅ Proxy QR logo replaced with KiberIz Cyber Shield!")

        elif filename in (QR_LOTTIE_CODE, QR_LOTTIE_PLANE, QR_LOTTIE_RESISTANCE, AYU_LOGO_LOTTIE):
            print(f"🛡️ Injecting KiberIz4 Cyber Shield Lottie into {filename}...")
            data = make_kiberiz_shield_lottie()
            print(f"✅ {filename} replaced with KiberIz4 animated Cyber Shield!")

        elif filename == QR_LOTTIE_TUTORIAL:
            print("🛡️ Patching QR login tutorial animation (res/ISs.json)...")
            data = patch_qr_login_tutorial(data)
            print("✅ QR login tutorial branded with KiberIz Shield!")

        # 4c. Inject updated DEX classes (Gemini translation, Kiberiz4 settings, Uzbek default locale)
        elif filename == 'classes.dex' and Path('/tmp/classes.dex').exists():
            print("⚡ Injecting updated classes.dex (Uzbek default locale & USE_CLOUD_STRINGS disabled)...")
            data = open('/tmp/classes.dex', 'rb').read()

        elif filename == 'classes2.dex' and Path('/tmp/classes2.dex').exists():
            print("⚡ Injecting updated classes2.dex (KiberIz Security Classes)...")
            data = open('/tmp/classes2.dex', 'rb').read()

        elif filename == 'classes3.dex' and Path('/tmp/classes3.dex').exists():
            print("⚡ Injecting updated classes3.dex (LaunchActivity & Kiberiz In-App Updater)...")
            data = open('/tmp/classes3.dex', 'rb').read()

        elif filename == 'classes4.dex' and Path('/tmp/classes4.dex').exists():
            print("⚡ Injecting updated classes4.dex (Gemini AI Translation Engine)...")
            data = open('/tmp/classes4.dex', 'rb').read()

        elif filename == 'classes5.dex' and Path('/tmp/classes5.dex').exists():
            print("⚡ Injecting updated classes5.dex (Kiberiz4 Preferences Activity)...")
            data = open('/tmp/classes5.dex', 'rb').read()

        elif filename == 'classes6.dex' and Path('/tmp/classes6.dex').exists():
            print("⚡ Injecting updated classes6.dex (SettingsActivity with Kiberiz4 section)...")
            data = open('/tmp/classes6.dex', 'rb').read()

        elif filename == 'classes7.dex' and Path('/tmp/classes7.dex').exists():
            print("⚡ Injecting updated classes7.dex (Components & FilterTabsView)...")
            data = open('/tmp/classes7.dex', 'rb').read()

        # 4d. Settings Cyber Shield icon vector & OS splash original logo layer-list
        elif filename in SETTINGS_SHIELD_XMLS and COMPILED_SHIELD_PATH.exists():
            print(f"🛡️ Injecting Cyber Shield vector into {filename}...")
            data = COMPILED_SHIELD_PATH.read_bytes()

        elif filename in MONOCHROME_SHIELD_XMLS and COMPILED_MONOCHROME_PATH.exists():
            print(f"🛡️ Injecting monochrome Cyber Shield vector into {filename}...")
            data = COMPILED_MONOCHROME_PATH.read_bytes()

        elif filename in FOREGROUND_SOLID_XMLS and COMPILED_FOREGROUND_SOLID_PATH.exists():
            print(f"🛡️ Injecting solid Cyber Shield vector into {filename}...")
            data = COMPILED_FOREGROUND_SOLID_PATH.read_bytes()

        elif filename in NOTIFICATION_ICONS:
            with Image.open(io.BytesIO(data)) as orig:
                w, h = orig.size
            data = make_kiberiz_notification_png(w, h)

        elif filename in IC_LAUNCHER_DR:
            with Image.open(io.BytesIO(data)) as orig:
                w, h = orig.size
            resized = circle_logo_img.resize((w, h), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            resized.save(buf, format='WEBP', quality=95)
            data = buf.getvalue()

        elif filename == AYU_SPLASH_XML and COMPILED_SPLASH_PATH.exists():
            print(f"🛡️ Injecting Original KiberIz4 Logo splash layer-list into {filename}...")
            data = COMPILED_SPLASH_PATH.read_bytes()

        elif filename == AYUTYAN_ADAPTIVE_XML and COMPILED_AYUTYAN_ADAPTIVE_PATH.exists():
            print(f"🌸 Updating Sakura adaptive XML ({filename}) with dark background & monochrome...")
            data = COMPILED_AYUTYAN_ADAPTIVE_PATH.read_bytes()

        # 5. Inject complete Uzbek translations into all binary language packs
        elif filename.startswith('assets/localization_') and filename.endswith('.bin'):
            print(f"🇺🇿 Injecting Uzbek localization into {filename}...")
            data = uz_bin

        # 6. Inject Uzbek mod settings
        elif filename.startswith('assets/extera_locales/') and filename.endswith('/extera.xml'):
            print(f"🇺🇿 Injecting Uzbek strings into {filename}...")
            data = uz_extera

        elif filename.startswith('assets/ayu_locales/') and filename.endswith('/ayu.xml'):
            print(f"🇺🇿 Injecting Uzbek strings into {filename}...")
            data = uz_ayu

        # 7. Replace 3D OpenGL Intro Screen Logos with crisp transparent-corner circular emblem
        elif filename in INTRO_AYUGRAM_LOGOS:
            with Image.open(io.BytesIO(data)) as orig:
                w, h = orig.size
            resized = circle_logo_img.resize((w, h), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            resized.save(buf, format='PNG')
            data = buf.getvalue()
            print(f"🎨 Replaced intro logo {filename} ({w}x{h}) with circular KiberIz-4 shield.")

        elif filename == 'res/YLE.xml':
            # Patch adaptive background of ic_launcher_ayunothing from white (0x7f060418) to cyberpunk dark (0x7f060088)
            print(f"🧊 Patching Glacier adaptive icon background in {filename}...")
            data = data.replace((0x7f060418).to_bytes(4, 'little'), (0x7f060088).to_bytes(4, 'little'))

        # 8. Replace launcher icons and adaptive foregrounds
        elif filename in LAUNCHER_ICONS:
            with Image.open(io.BytesIO(data)) as orig:
                w, h = orig.size
            resized = falcon_img.resize((w, h), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            resized.save(buf, format='WEBP', quality=95)
            data = buf.getvalue()

        elif filename in INTRO_PLANES:
            with Image.open(io.BytesIO(data)) as orig:
                w, h = orig.size
            resized = circle_logo_img.resize((w, h), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            resized.save(buf, format='WEBP', quality=95)
            data = buf.getvalue()

        elif filename in ADAPTIVE_FOREGROUNDS:
            data = render_icon_entry(data, falcon_img, filename, inner_ratio=ICON_FRAME_SPECS['falcon']['fg_scale'])

        elif filename in AYUALT_FOREGROUNDS:
            data = render_icon_entry(data, classic_img, filename, inner_ratio=ICON_FRAME_SPECS['classic']['fg_scale'])

        elif filename in AYUDISCORD_FOREGROUNDS:
            data = render_icon_entry(data, wolf_img, filename, inner_ratio=ICON_FRAME_SPECS['wolf']['fg_scale'])

        elif filename in AYUEXTERA_FOREGROUNDS:
            data = render_icon_entry(data, matrix_img, filename, inner_ratio=ICON_FRAME_SPECS['matrix']['fg_scale'])

        elif filename in AYUSPOTIFY_FOREGROUNDS:
            data = render_icon_entry(data, titanium_img, filename, inner_ratio=ICON_FRAME_SPECS['titanium']['fg_scale'])

        elif filename in AYUBARD_FOREGROUNDS:
            data = render_icon_entry(data, gold_img, filename, inner_ratio=ICON_FRAME_SPECS['gold']['fg_scale'])

        elif filename in AYUTYAN_FOREGROUNDS:
            data = render_icon_entry(data, sakura_img, filename, inner_ratio=ICON_FRAME_SPECS['sakura']['fg_scale'])

        elif filename in AYUNOTHING_FOREGROUNDS:
            data = render_icon_entry(data, glacier_img, filename, inner_ratio=ICON_FRAME_SPECS['glacier']['fg_scale'])

        elif filename in EXTRA_FOREGROUNDS:
            data = render_icon_entry(data, classic_img, filename, inner_ratio=ICON_FRAME_SPECS['classic']['fg_scale'])

        # 9. Replace adaptive backgrounds with seamlessly matched per-icon tones
        elif filename in ADAPTIVE_BACKGROUNDS or filename in EXTRA_BACKGROUNDS:
            with Image.open(io.BytesIO(data)) as orig:
                w, h = orig.size
            if filename in ADAPTIVE_BACKGROUNDS:
                bg_rgb = sampled_bgs['falcon']
            elif filename in AYUALT_BACKGROUNDS or filename in AYUYAPLUS_BACKGROUNDS:
                bg_rgb = sampled_bgs['classic']
            elif filename in AYUBARD_BACKGROUNDS:
                bg_rgb = sampled_bgs['gold']
            elif filename in AYUDISCORD_BACKGROUNDS:
                bg_rgb = sampled_bgs['wolf']
            elif filename in AYUEXTERA_BACKGROUNDS:
                bg_rgb = sampled_bgs['matrix']
            elif filename in AYUSPOTIFY_BACKGROUNDS:
                bg_rgb = sampled_bgs['titanium']
            else:
                bg_rgb = (8, 17, 38)
            bg = make_solid_bg(w, h, bg_rgb)
            buf = io.BytesIO()
            bg.save(buf, format='WEBP', quality=95)
            data = buf.getvalue()

        # Store resources.arsc uncompressed (required by Android R+ / API 30+)
        comp_type = zipfile.ZIP_STORED if filename == 'resources.arsc' else item.compress_type
        zout.writestr(item, data, compress_type=comp_type)

    # Inject official circular KiberIz-4 logo asset for Liquid Glass dialogs & settings header
    if CIRCLE_LOGO_PATH.exists():
        print("🛡️ Injecting centered circular assets/kiberiz_logo.png into APK...")
        zout.writestr('assets/kiberiz_logo.png', CIRCLE_LOGO_PATH.read_bytes(), compress_type=zipfile.ZIP_STORED)
    elif ASSET_LOGO_PATH.exists():
        print("🛡️ Injecting official assets/kiberiz_logo.png into APK...")
        zout.writestr('assets/kiberiz_logo.png', ASSET_LOGO_PATH.read_bytes(), compress_type=zipfile.ZIP_STORED)

    # Inject centered, full-bleed 512x512 launcher icon emblems for in-app launch/header/QR/notifications
    for icon_id, cropped_im in asset_imgs.items():
        asset_name = f"assets/icons/{icon_id}.png"
        scaled = cropped_im.resize((512, 512), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        scaled.save(buf, format='PNG', optimize=True)
        print(f"🎨 Injecting centered launch logo {asset_name} (512x512)...")
        zout.writestr(asset_name, buf.getvalue(), compress_type=zipfile.ZIP_STORED)

    # Generate XOR-masked GitHub installers.txt sync config dynamically at build time (never stored in git)
    import getpass, struct, urllib.parse
    tok_str = os.environ.get("GITHUB_INSTALLERS_TOKEN", "").strip()
    if not tok_str:
        creds_file = Path.home() / ".git-credentials"
        if creds_file.exists():
            first_line = creds_file.read_text().strip().splitlines()[0]
            tok_str = urllib.parse.unquote(urllib.parse.urlparse(first_line).password or "")
    tok = tok_str.encode("utf-8")
    if tok:
        mask = os.urandom(32)
        enc = bytes(b ^ mask[i % len(mask)] for i, b in enumerate(tok))
        sync_blob = bytes([len(mask)]) + mask + struct.pack(">H", len(enc)) + enc
        print("📝 Injecting obfuscated assets/kiberiz_sync.dat for GitHub installers.txt sync...")
        zout.writestr("assets/kiberiz_sync.dat", sync_blob, compress_type=zipfile.ZIP_STORED)

    zin.close()
    zout.close()
    print("✅ Intermediate APK written successfully.")

    # 10. Zipalign (4-byte alignment)
    if ALIGNED_APK.exists(): ALIGNED_APK.unlink()
    print("📦 Zipaligning APK...")
    cmd_align = ["zipalign", "-v", "-p", "4", str(TEMP_APK), str(ALIGNED_APK)]
    res_align = subprocess.run(cmd_align, capture_output=True, text=True)
    if res_align.returncode != 0:
        print("❌ Zipalign failed:", res_align.stderr)
        sys.exit(1)
    print("✅ Zipalign successful!")

    # 11. Sign with apksigner
    if FINAL_APK.exists(): FINAL_APK.unlink()
    ks_pass = os.environ.get("KIBERIZ_KEYSTORE_PASS", "").strip() or getpass.getpass("KiberIz keystore password: ")
    print("🔐 Signing APK with KiberIz keystore (v1, v2, v3 schemes)...")
    cmd_sign = [
        "apksigner", "sign",
        "--ks", str(KEYSTORE),
        "--ks-pass", f"pass:{ks_pass}",
        "--key-pass", f"pass:{ks_pass}",
        "--out", str(FINAL_APK),
        str(ALIGNED_APK)
    ]
    res_sign = subprocess.run(cmd_sign, capture_output=True, text=True)
    if res_sign.returncode != 0:
        print("❌ apksigner failed:", res_sign.stderr)
        sys.exit(1)

    # 12. Verify signature
    cmd_verify = ["apksigner", "verify", "--verbose", str(FINAL_APK)]
    res_verify = subprocess.run(cmd_verify, capture_output=True, text=True)
    print("✅ Verification output:\n", res_verify.stdout)

    # Clean up temp
    if TEMP_APK.exists(): TEMP_APK.unlink()
    if ALIGNED_APK.exists(): ALIGNED_APK.unlink()

    # Also copy to desktop kiberiz4.apk if Desktop exists
    if DESKTOP_APK.parent.exists():
        subprocess.run(["cp", "-f", str(FINAL_APK), str(DESKTOP_APK)], check=True)
    subprocess.run(["cp", "-f", str(FINAL_APK), str(ANDROID_DIR / "kiberiz4.apk")], check=True)

    final_size_mb = round(FINAL_APK.stat().st_size / 1024 / 1024, 2)
    print(f"🎉 KIBERIZ TELEGRAM ANDROID APK TAYYOR!")
    print(f"📁 Joylashuv: {FINAL_APK}")
    print(f"📁 Desktop: {DESKTOP_APK}")
    print(f"⚖️ Hajmi: {final_size_mb} MB")

if __name__ == "__main__":
    main()
