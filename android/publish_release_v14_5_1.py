import os
import sys
import json
import base64
import hashlib
import urllib.request
import urllib.error
from pathlib import Path
import urllib.parse

creds_file = Path.home() / ".git-credentials"
tok_str = os.environ.get("GITHUB_TOKEN", "").strip()
if not tok_str and creds_file.exists():
    first_line = creds_file.read_text().strip().splitlines()[0]
    tok_str = urllib.parse.unquote(urllib.parse.urlparse(first_line).password or "")
TOKEN = tok_str
REPO = "abduvoitov11/kiberiz-releases"
RELEASE_ID = 456961977
APK_PATH = Path("/home/torabek/KiberIz4/android/KiberIz-Telegram.apk")

if not APK_PATH.exists():
    print(f"❌ Error: {APK_PATH} does not exist!")
    sys.exit(1)

apk_bytes = APK_PATH.read_bytes()
SIZE = len(apk_bytes)
SHA256 = hashlib.sha256(apk_bytes).hexdigest()
VERSION_NAME = "14.5.1"
VERSION_CODE = 72412
CHANGELOG = (
    "🚀 KiberIz v14.5.1: 8 ta to'liq kiber-ikonkalar to'plami va yangilanishlarni tekshirish (OTA) tizimi to'liq tuzatildi! "
    "Ikonkalar: 🦅 Falcon (Lochin), 🛡️ Classic (Qalqon), 🐺 Cyber Wolf (Ko‘k Bo‘ri), "
    "🟢 Matrix Cyber-Stealth (Hacker), 🤍 Titanium Minimalist (Apple Style), "
    "👑 Imperial Gold (VIP Elita), 🌸 Sakura Blossom (Romantik), "
    "va 🧊 Frostbite Glacier (Kriogen Muz). "
    "Har bir ikonka uchun ilova ochilishida alohida jonli Launch Logo animatsiyasi ishlaydi. "
    "Ilova ichida yangilanishlarni tekshirish (Check for updates) to'liq barqarorlashtirildi."
)

print(f"📊 New APK: size={SIZE} bytes, sha256={SHA256}, version={VERSION_NAME} ({VERSION_CODE})")

headers = {
    "Authorization": f"token {TOKEN}",
    "Accept": "application/vnd.github.v3+json",
    "User-Agent": "KiberIz-Releaser/1.0"
}

# 1. Get current release assets to delete old kiberiz4.apk
print("🔍 Checking current release assets...")
get_rel = urllib.request.Request(f"https://api.github.com/repos/{REPO}/releases/{RELEASE_ID}/assets", headers=headers)
with urllib.request.urlopen(get_rel) as resp:
    assets = json.loads(resp.read().decode("utf-8"))

for a in assets:
    if a.get("name") == "kiberiz4.apk":
        aid = a["id"]
        print(f"🗑️ Deleting old asset {aid}...")
        del_req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/releases/assets/{aid}", headers=headers, method="DELETE")
        try:
            with urllib.request.urlopen(del_req) as d_resp:
                print(f"Deleted old asset, status: {d_resp.status}")
        except Exception as e:
            print("Delete error:", e)

# 2. Upload new APK
print(f"📤 Uploading new kiberiz4.apk ({SIZE} bytes)...")
upload_headers = dict(headers)
upload_headers["Content-Type"] = "application/vnd.android.package-archive"
upload_headers["Content-Length"] = str(SIZE)

upload_url = f"https://uploads.github.com/repos/{REPO}/releases/{RELEASE_ID}/assets?name=kiberiz4.apk"
up_req = urllib.request.Request(upload_url, data=apk_bytes, headers=upload_headers, method="POST")
with urllib.request.urlopen(up_req) as up_resp:
    res_data = json.loads(up_resp.read().decode("utf-8"))
    print(f"✅ APK uploaded! Asset ID: {res_data.get('id')}, URL: {res_data.get('browser_download_url')}")

# 3. Update version.json on main branch of abduvoitov11/kiberiz-releases
print("📝 Updating version.json on GitHub with dual compatibility keys...")
vjson_url = f"https://api.github.com/repos/{REPO}/contents/version.json"
v_req = urllib.request.Request(vjson_url, headers=headers)
with urllib.request.urlopen(v_req) as v_resp:
    file_info = json.loads(v_resp.read().decode("utf-8"))
    sha = file_info["sha"]

new_vjson = {
    "version_code": VERSION_CODE,
    "versionCode": VERSION_CODE,
    "version_name": VERSION_NAME,
    "versionName": VERSION_NAME,
    "download_url": f"https://github.com/{REPO}/releases/download/v14.0.0/kiberiz4.apk",
    "downloadUrl": f"https://github.com/{REPO}/releases/download/v14.0.0/kiberiz4.apk",
    "changelog": CHANGELOG,
    "sha256": SHA256,
    "size_bytes": SIZE
}
new_content_bytes = json.dumps(new_vjson, indent=2, ensure_ascii=False).encode("utf-8")
new_b64 = base64.b64encode(new_content_bytes).decode("utf-8")

update_body = {
    "message": f"Release KiberIz v{VERSION_NAME} with 8 icons suite and fixed OTA updater",
    "content": new_b64,
    "sha": sha,
    "branch": "main"
}
up_vjson_req = urllib.request.Request(vjson_url, data=json.dumps(update_body).encode("utf-8"), headers=headers, method="PUT")
with urllib.request.urlopen(up_vjson_req) as uv_resp:
    print(f"✅ GitHub version.json updated, status: {uv_resp.status}")

# 4. Save local version.json
local_vjson = Path("/home/torabek/KiberIz4/version.json")
local_vjson.write_text(json.dumps(new_vjson, indent=2, ensure_ascii=False), encoding="utf-8")
print("✅ Local version.json updated!")
print("🎉 Release completed successfully!")
