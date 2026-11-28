import os
import sys
import time
import shutil
import subprocess
from pathlib import Path
from PIL import Image

ANDROID_DIR = Path("/home/torabek/KiberIz4/android")
APK_PATH = ANDROID_DIR / "ayugram_lite.apk"
DECOMPILED_DIR = ANDROID_DIR / "ayugram_src"
LOGO_SRC = Path("/home/torabek/KiberIz4/client/static/kiberiz_logo.png")
KEYSTORE = ANDROID_DIR / "kiberiz.keystore"
OUTPUT_APK = ANDROID_DIR / "KiberIz-Telegram.apk"

def wait_for_download():
    print("⏳ Checking APK download...")
    last_size = 0
    stable_count = 0
    while True:
        if APK_PATH.exists():
            size = APK_PATH.stat().st_size
            print(f"Current APK size: {round(size / 1024 / 1024, 2)} MB")
            if size > 70 * 1024 * 1024:
                if size == last_size:
                    stable_count += 1
                    if stable_count >= 2:
                        print("✅ APK download finished and verified!")
                        break
                else:
                    stable_count = 0
                last_size = size
        time.sleep(3)

def decompile_apk():
    print("🔧 Decompiling APK with apktool...")
    if DECOMPILED_DIR.exists():
        shutil.rmtree(DECOMPILED_DIR)
    
    cmd = ["apktool", "d", "-f", str(APK_PATH), "-o", str(DECOMPILED_DIR)]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("❌ Apktool decompile failed:", res.stderr)
        sys.exit(1)
    print("✅ Apktool decompilation successful!")

def apply_branding_and_features():
    print("🎨 Applying KiberIz branding, splash screen, and safe area configs...")
    
    # 1. Update App Name in strings.xml
    res_dir = DECOMPILED_DIR / "res"
    string_files = list(res_dir.glob("values*/strings.xml"))
    print(f"Found {len(string_files)} strings.xml files.")
    
    for s_file in string_files:
        try:
            content = s_file.read_text(encoding="utf-8", errors="ignore")
            # Replace AppName / app_name
            modified = False
            if 'name="AppName">AyuGram' in content:
                content = content.replace('name="AppName">AyuGram', 'name="AppName">KiberIz')
                modified = True
            if 'name="AppName">exteraGram' in content:
                content = content.replace('name="AppName">exteraGram', 'name="AppName">KiberIz')
                modified = True
            if 'name="app_name">AyuGram' in content:
                content = content.replace('name="app_name">AyuGram', 'name="app_name">KiberIz')
                modified = True
            if 'name="app_name">exteraGram' in content:
                content = content.replace('name="app_name">exteraGram', 'name="app_name">KiberIz')
                modified = True
            if modified:
                s_file.write_text(content, encoding="utf-8")
        except Exception as e:
            print(f"Warning on {s_file}: {e}")

    # 2. Replace App Icons
    logo_img = Image.open(LOGO_SRC)
    mipmap_targets = {
        "mipmap-mdpi": 48,
        "mipmap-hdpi": 72,
        "mipmap-xhdpi": 96,
        "mipmap-xxhdpi": 144,
        "mipmap-xxxhdpi": 192
    }
    
    for mm_folder, sz in mipmap_targets.items():
        target_dir = res_dir / mm_folder
        if target_dir.exists():
            resized = logo_img.resize((sz, sz), Image.Resampling.LANCZOS)
            for icon_name in ["ic_launcher.png", "ic_launcher_round.png", "icon.png"]:
                dest = target_dir / icon_name
                resized.save(dest)
                print(f"Replaced {dest}")

    # 3. Replace Intro / Splash Screen Logos
    splash_sz = (512, 512)
    splash_logo = logo_img.resize(splash_sz, Image.Resampling.LANCZOS)
    
    # Search for potential splash / intro drawables
    for d_path in res_dir.glob("drawable*/*"):
        fname = d_path.name.lower()
        if any(k in fname for k in ["intro_tg_plane", "intro_plane", "splash", "logo_avatar", "telegram_plane", "intro_logo"]) and fname.endswith(".png"):
            try:
                # Keep original dimensions if possible
                with Image.open(d_path) as orig:
                    w, h = orig.size
                resized_splash = logo_img.resize((w, h), Image.Resampling.LANCZOS)
                resized_splash.save(d_path)
                print(f"Replaced splash graphic: {d_path} ({w}x{h})")
            except Exception as e:
                pass

    # 4. Safe Areas & Gestures: Android Cutout / Notch Mode
    manifest_path = DECOMPILED_DIR / "AndroidManifest.xml"
    if manifest_path.exists():
        manifest_text = manifest_path.read_text(encoding="utf-8", errors="ignore")
        
        # Check if LaunchActivity has windowLayoutInDisplayCutoutMode
        if 'android:windowLayoutInDisplayCutoutMode' not in manifest_text:
            manifest_text = manifest_text.replace(
                '<activity ',
                '<activity android:windowLayoutInDisplayCutoutMode="shortEdges" '
            )
            manifest_path.write_text(manifest_text, encoding="utf-8")
            print("✅ Injected android:windowLayoutInDisplayCutoutMode='shortEdges' for Notch / Gestures.")

    print("✅ All branding and safe area customizations applied.")

def recompile_and_sign():
    print("🔨 Recompiling APK with apktool...")
    unsigned_apk = ANDROID_DIR / "kiberiz_unsigned.apk"
    aligned_apk = ANDROID_DIR / "kiberiz_aligned.apk"
    
    if unsigned_apk.exists(): unsigned_apk.unlink()
    if aligned_apk.exists(): aligned_apk.unlink()
    if OUTPUT_APK.exists(): OUTPUT_APK.unlink()

    # Rebuild
    cmd_build = ["apktool", "b", str(DECOMPILED_DIR), "-o", str(unsigned_apk)]
    res = subprocess.run(cmd_build, capture_output=True, text=True)
    if res.returncode != 0:
        print("❌ Recompilation failed:", res.stderr)
        sys.exit(1)
    print("✅ APK Rebuilt successfully!")

    # Zipalign
    print("📦 Aligning APK (4-byte alignment)...")
    cmd_align = ["zipalign", "-v", "-p", "4", str(unsigned_apk), str(aligned_apk)]
    res_align = subprocess.run(cmd_align, capture_output=True, text=True)
    if res_align.returncode != 0:
        print("❌ Zipalign failed:", res_align.stderr)
        sys.exit(1)
    print("✅ Zipalign completed!")

    # Sign with apksigner
    print("🔐 Signing APK with KiberIz keystore...")
    cmd_sign = [
        "apksigner", "sign",
        "--ks", str(KEYSTORE),
        "--ks-pass", "pass:kiberiz2026",
        "--key-pass", "pass:kiberiz2026",
        "--out", str(OUTPUT_APK),
        str(aligned_apk)
    ]
    res_sign = subprocess.run(cmd_sign, capture_output=True, text=True)
    if res_sign.returncode != 0:
        print("❌ apksigner failed:", res_sign.stderr)
        sys.exit(1)

    # Verify signature
    cmd_verify = ["apksigner", "verify", "--verbose", str(OUTPUT_APK)]
    res_verify = subprocess.run(cmd_verify, capture_output=True, text=True)
    print("✅ Signature Verification:\n", res_verify.stdout)
    
    size_mb = round(OUTPUT_APK.stat().st_size / 1024 / 1024, 2)
    print(f"🎉 SUCCESS! Final Signed APK generated: {OUTPUT_APK} ({size_mb} MB)")

if __name__ == "__main__":
    wait_for_download()
    decompile_apk()
    apply_branding_and_features()
    recompile_and_sign()
