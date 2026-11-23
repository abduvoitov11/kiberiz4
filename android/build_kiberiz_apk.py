import os
import sys
import io
import zipfile
import subprocess
from pathlib import Path
from PIL import Image

ANDROID_DIR = Path("/home/torabek/KiberIz4/android")
INPUT_APK = ANDROID_DIR / "ayugram_lite.apk"
TEMP_APK = ANDROID_DIR / "kiberiz_temp.apk"
ALIGNED_APK = ANDROID_DIR / "kiberiz_aligned.apk"
FINAL_APK = ANDROID_DIR / "KiberIz-Telegram.apk"
KEYSTORE = ANDROID_DIR / "kiberiz.keystore"
LOGO_PATH = Path("/home/torabek/KiberIz4/client/static/kiberiz_logo.png")

# Package cloning definitions (both exactly 19 bytes)
ORIG_PKG = b'com.radolyn.ayugram'
CLONE_PKG = b'com.kiberiz.ayugram'
ORIG_PKG_U16 = 'com.radolyn.ayugram'.encode('utf-16le')
CLONE_PKG_U16 = 'com.kiberiz.ayugram'.encode('utf-16le')

# Identified exact resource paths inside the APK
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

# Animated Cyber Splash Screen paths & vectors
# Left outer shield wing (lb)
ORIG_LB = b'M 147.817 97.044 C 149.162 94.95 152.477 96.268 151.942 98.683 L 131.432 191.259 C 131.207 192.275 130.287 193 129.223 193 L 90.264 193 C 88.487 193 87.405 191.09 88.349 189.62 L 147.817 97.044 Z'
TARGET_LB = b'M 160 85 L 98 105 C 98 165 124 205 160 235 L 160 85 Z'
PAD_LB = TARGET_LB + b' ' * (len(ORIG_LB) - len(TARGET_LB))

# Right outer shield wing (rs)
ORIG_RS = b'M 172.183 97.044 C 170.838 94.95 167.523 96.268 168.058 98.683 L 188.568 191.259 C 188.793 192.275 189.713 193 190.777 193 L 229.736 193 C 231.513 193 232.595 191.09 231.651 189.62 L 172.183 97.044 Z'
TARGET_RS = b'M 160 85 L 222 105 C 222 165 196 205 160 235 L 160 85 Z'
PAD_RS = TARGET_RS + b' ' * (len(ORIG_RS) - len(TARGET_RS))

# Left inner shield core (ls)
ORIG_LS = b'M 156 213.799 C 156 215.902 153.295 216.803 152.004 215.13 L 139.455 198.87 C 139.061 198.359 138.913 197.703 139.05 197.075 L 151.599 139.734 C 152.162 137.161 156 137.565 156 140.197 L 156 213.799 Z'
TARGET_LS = b'M 160 110 L 122 125 C 122 165 140 190 160 210 L 160 110 Z'
PAD_LS = TARGET_LS + b' ' * (len(ORIG_LS) - len(TARGET_LS))

# Right inner shield core (rl)
ORIG_RL = b'M 164 213.799 C 164 215.902 166.705 216.803 167.996 215.13 L 180.545 198.87 C 180.939 198.359 181.087 197.703 180.95 197.075 L 168.401 139.734 C 167.838 137.161 164 137.565 164 140.197 L 164 213.799 Z'
TARGET_RL = b'M 160 110 L 198 125 C 198 165 180 190 160 210 L 160 110 Z'
PAD_RL = TARGET_RL + b' ' * (len(ORIG_RL) - len(TARGET_RL))

def patch_animated_splash_vector(data):
    # 1. Colors
    # #ff2b2242 (circle bg) -> #ff081126
    data = data.replace(bytes([0x42, 0x22, 0x2b, 0xff]), bytes([0x26, 0x11, 0x08, 0xff]))
    # #ff39314f (inner circle) -> #ff0e1e3e
    data = data.replace(bytes([0x4f, 0x31, 0x39, 0xff]), bytes([0x3e, 0x1e, 0x0e, 0xff]))
    # #ffc3aeff (lavender wing) -> #ff00b4d8
    data = data.replace(bytes([0xff, 0xae, 0xc3, 0xff]), bytes([0xd8, 0xb4, 0x00, 0xff]))
    # #ffdccfff (pink wing) -> #ff38bdf8
    data = data.replace(bytes([0xff, 0xcf, 0xdc, 0xff]), bytes([0xf8, 0xbd, 0x38, 0xff]))

    # White offsets: offset 3284 is lb (left outer wing) -> #ff00f0dc
    # offset 3724 is ls (left inner core) -> #ffffffff
    ba = bytearray(data)
    c_white = bytes([0xf5, 0xf5, 0xf5, 0xff])
    w_idx1 = ba.find(c_white)
    if w_idx1 != -1:
        ba[w_idx1:w_idx1+4] = bytes([0xdc, 0xf0, 0x00, 0xff])  # vibrant cyan
        w_idx2 = ba.find(c_white, w_idx1+4)
        if w_idx2 != -1:
            ba[w_idx2:w_idx2+4] = bytes([0xff, 0xff, 0xff, 0xff])  # pure white
    data = bytes(ba)

    # 2. PathData replacements (drawing KiberIz Cyber Shield)
    data = data.replace(ORIG_LB, PAD_LB)
    data = data.replace(ORIG_RS, PAD_RS)
    data = data.replace(ORIG_LS, PAD_LS)
    data = data.replace(ORIG_RL, PAD_RL)
    return data

def make_dark_cyber_bg(w, h):
    return Image.new('RGBA', (w, h), (8, 17, 38, 255))

def main():
    print("🚀 Starting KiberIz Android APK builder with Cyber Splash...")
    if not INPUT_APK.exists():
        print("❌ Base APK not found:", INPUT_APK)
        sys.exit(1)

    logo_img = Image.open(LOGO_PATH).convert('RGBA')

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
            print("✅ Package cloned to com.kiberiz.ayugram in manifest.")

        # 3. Patch string pool in resources.arsc
        elif filename == 'resources.arsc':
            print("🔤 Patching resources.arsc string pool...")
            data = data.replace(ORIG_PKG_U16, CLONE_PKG_U16)
            data = data.replace(ORIG_PKG, CLONE_PKG)
            # AyuGram (7 bytes) -> KiberIz (7 bytes)
            data = data.replace(b'AyuGram', b'KiberIz')
            # exteraGram (10 bytes) -> KiberIzApp (10 bytes)
            data = data.replace(b'exteraGram', b'KiberIzApp')
            print("✅ Brand names and package updated in resources.arsc.")

        # 4. Patch animated splash vector (res/fSN.xml)
        elif filename == 'res/fSN.xml':
            print("✨ Transforming animated splash screen into KiberIz Cyber Shield...")
            data = patch_animated_splash_vector(data)
            print("🛡️ Cyber Shield vector and neon palette applied!")

        # 5. NOTE: classes*.dex are left 100% untouched to preserve Dalvik/ART verifier order!

        # 6. Replace launcher icons
        elif filename in LAUNCHER_ICONS:
            with Image.open(io.BytesIO(data)) as orig:
                w, h = orig.size
            resized = logo_img.resize((w, h), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            resized.save(buf, format='WEBP', quality=95)
            data = buf.getvalue()

        # 7. Replace adaptive foregrounds (transparent padded shield)
        elif filename in ADAPTIVE_FOREGROUNDS:
            with Image.open(io.BytesIO(data)) as orig:
                w, h = orig.size
            fg = Image.new('RGBA', (w, h), (0, 0, 0, 0))
            inner_w = int(w * 0.72)
            inner_h = int(h * 0.72)
            resized = logo_img.resize((inner_w, inner_h), Image.Resampling.LANCZOS)
            offset = ((w - inner_w) // 2, (h - inner_h) // 2)
            fg.paste(resized, offset, resized)
            buf = io.BytesIO()
            fg.save(buf, format='WEBP', quality=95)
            data = buf.getvalue()

        # 8. Replace adaptive backgrounds (deep cyber dark bg)
        elif filename in ADAPTIVE_BACKGROUNDS:
            with Image.open(io.BytesIO(data)) as orig:
                w, h = orig.size
            bg = make_dark_cyber_bg(w, h)
            buf = io.BytesIO()
            bg.save(buf, format='WEBP', quality=95)
            data = buf.getvalue()

        # 9. Replace intro / splash plane logos
        elif filename in INTRO_PLANES:
            with Image.open(io.BytesIO(data)) as orig:
                w, h = orig.size
            resized = logo_img.resize((w, h), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            resized.save(buf, format='WEBP', quality=95)
            data = buf.getvalue()

        # Store resources.arsc uncompressed (required by Android R+ / API 30+)
        comp_type = zipfile.ZIP_STORED if filename == 'resources.arsc' else item.compress_type
        zout.writestr(item, data, compress_type=comp_type)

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
    print("🔐 Signing APK with KiberIz keystore (v1, v2, v3 schemes)...")
    cmd_sign = [
        "apksigner", "sign",
        "--ks", str(KEYSTORE),
        "--ks-pass", "pass:REDACTED_KS_PASS",
        "--key-pass", "pass:REDACTED_KS_PASS",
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

    final_size_mb = round(FINAL_APK.stat().st_size / 1024 / 1024, 2)
    print(f"🎉 KIBERIZ TELEGRAM ANDROID APK TAYYOR!")
    print(f"📁 Joylashuv: {FINAL_APK}")
    print(f"⚖️ Hajmi: {final_size_mb} MB")

if __name__ == "__main__":
    main()
