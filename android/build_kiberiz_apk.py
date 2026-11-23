import os
import sys
import io
import zipfile
import subprocess
import hashlib
import zlib
import struct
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
ORIG_SLASH = b'com/radolyn/ayugram'
CLONE_SLASH = b'com/kiberiz/ayugram'

def fix_dex_header(data: bytearray) -> bytearray:
    # SHA-1 over offset 32 to end
    sha1 = hashlib.sha1(data[32:]).digest()
    data[12:32] = sha1
    # Adler32 over offset 12 to end
    adler = zlib.adler32(data[12:]) & 0xffffffff
    data[8:12] = struct.pack('<I', adler)
    return data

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

def make_dark_cyber_bg(w, h):
    # Dark slate/blue cyber background
    bg = Image.new('RGBA', (w, h), (8, 17, 38, 255))
    return bg

def main():
    print("🚀 Starting KiberIz Android APK builder...")
    if not INPUT_APK.exists():
        print("❌ Base APK not found:", INPUT_APK)
        sys.exit(1)

    logo_img = Image.open(LOGO_PATH).convert('RGBA')

    # Read original APK
    zin = zipfile.ZipFile(INPUT_APK, 'r')
    zout = zipfile.ZipFile(TEMP_APK, 'w')

    print("📦 Processing APK entries...")
    for item in zin.infolist():
        filename = item.filename
        
        # 1. Skip original signature files in META-INF
        if filename.startswith('META-INF/') and any(filename.endswith(ext) for ext in ['.SF', '.RSA', '.DSA', '.EC', 'MANIFEST.MF']):
            continue

        data = zin.read(filename)

        # 2. Patch AndroidManifest.xml package and authorities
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

        # 4. Patch classes.dex (app title and branding strings in bytecode)
        elif filename.startswith('classes') and filename.endswith('.dex'):
            modified = False
            if ORIG_PKG in data:
                data = data.replace(ORIG_PKG, CLONE_PKG)
                modified = True
            if ORIG_SLASH in data:
                data = data.replace(ORIG_SLASH, CLONE_SLASH)
                modified = True
            if b'AyuGram' in data:
                data = data.replace(b'AyuGram', b'KiberIz')
                modified = True
            if b'exteraGram' in data:
                data = data.replace(b'exteraGram', b'KiberIzApp')
                modified = True
            if modified:
                b_data = bytearray(data)
                data = bytes(fix_dex_header(b_data))
                print(f"⚡ Patched and recalculated DEX header for: {filename}")

        # 4. Replace launcher icons
        elif filename in LAUNCHER_ICONS:
            with Image.open(io.BytesIO(data)) as orig:
                w, h = orig.size
            resized = logo_img.resize((w, h), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            resized.save(buf, format='WEBP', quality=95)
            data = buf.getvalue()
            print(f"🖼️ Replaced launcher icon: {filename} ({w}x{h})")

        # 5. Replace adaptive foregrounds (transparent padded shield)
        elif filename in ADAPTIVE_FOREGROUNDS:
            with Image.open(io.BytesIO(data)) as orig:
                w, h = orig.size
            # Foreground with 15% inner padding
            fg = Image.new('RGBA', (w, h), (0, 0, 0, 0))
            inner_w = int(w * 0.72)
            inner_h = int(h * 0.72)
            resized = logo_img.resize((inner_w, inner_h), Image.Resampling.LANCZOS)
            offset = ((w - inner_w) // 2, (h - inner_h) // 2)
            fg.paste(resized, offset, resized)
            buf = io.BytesIO()
            fg.save(buf, format='WEBP', quality=95)
            data = buf.getvalue()
            print(f"🛡️ Replaced adaptive foreground: {filename} ({w}x{h})")

        # 6. Replace adaptive backgrounds (deep cyber dark bg)
        elif filename in ADAPTIVE_BACKGROUNDS:
            with Image.open(io.BytesIO(data)) as orig:
                w, h = orig.size
            bg = make_dark_cyber_bg(w, h)
            buf = io.BytesIO()
            bg.save(buf, format='WEBP', quality=95)
            data = buf.getvalue()
            print(f"🌌 Replaced adaptive background: {filename} ({w}x{h})")

        # 7. Replace intro / splash plane logos
        elif filename in INTRO_PLANES:
            with Image.open(io.BytesIO(data)) as orig:
                w, h = orig.size
            resized = logo_img.resize((w, h), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            resized.save(buf, format='WEBP', quality=95)
            data = buf.getvalue()
            print(f"✨ Replaced intro splash logo: {filename} ({w}x{h})")

        # Store resources.arsc uncompressed (required by Android R+ / API 30+), others preserve original compression
        if filename == 'resources.arsc':
            comp_type = zipfile.ZIP_STORED
        else:
            comp_type = item.compress_type
        zout.writestr(item, data, compress_type=comp_type)

    zin.close()
    zout.close()
    print("✅ Intermediate APK written successfully.")

    # 8. Zipalign (4-byte alignment)
    if ALIGNED_APK.exists(): ALIGNED_APK.unlink()
    print("📦 Zipaligning APK...")
    cmd_align = ["zipalign", "-v", "-p", "4", str(TEMP_APK), str(ALIGNED_APK)]
    res_align = subprocess.run(cmd_align, capture_output=True, text=True)
    if res_align.returncode != 0:
        print("❌ Zipalign failed:", res_align.stderr)
        sys.exit(1)
    print("✅ Zipalign successful!")

    # 9. Sign with apksigner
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

    # 10. Verify signature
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
