"""Publish KiberIz v14.6.7 APK + Delta Patch (.kpatch) release on GitHub."""

import base64
import hashlib
import json
import os
import shutil
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from kiberiz_delta_patch import generate_kpatch


def resolve_github_token() -> str:
    """Reads GitHub token from environment or ~/.git-credentials."""
    tok = os.environ.get("GITHUB_TOKEN", "").strip()
    if tok:
        return tok
    creds_file = Path.home() / ".git-credentials"
    if creds_file.exists():
        first_line = creds_file.read_text().strip().splitlines()[0]
        return urllib.parse.unquote(urllib.parse.urlparse(first_line).password or "")
    return ""


def api_request(url: str, headers: dict, data: bytes | None = None, method: str = "GET") -> dict:
    """Executes an HTTP JSON request against GitHub APIs."""
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=180) as resp:
        raw = resp.read().decode("utf-8")
        return json.loads(raw) if raw else {}


def ensure_release(repo: str, version_name: str, changelog: str, headers: dict) -> int:
    """Returns existing or newly created GitHub release ID for the given tag."""
    tag = f"v{version_name}"
    try:
        rel_data = api_request(f"https://api.github.com/repos/{repo}/releases/tags/{tag}", headers)
        release_id = rel_data["id"]
        print(f"Found existing release {tag} (ID: {release_id})")
        return release_id
    except urllib.error.HTTPError as exc:
        if exc.code != 404:
            raise
    payload = json.dumps({
        "tag_name": tag,
        "name": f"KiberIz {tag}: Kuchaytirilgan real-vaqt Chat Qulfi",
        "body": changelog,
        "draft": False,
        "prerelease": False,
    }).encode("utf-8")
    rel_data = api_request(f"https://api.github.com/repos/{repo}/releases", headers, data=payload, method="POST")
    release_id = rel_data["id"]
    print(f"Created release {tag} (ID: {release_id})")
    return release_id


def replace_asset(repo: str, release_id: int, asset_name: str, data_bytes: bytes, content_type: str, headers: dict) -> str:
    """Deletes any existing asset_name on release_id and uploads data_bytes."""
    assets = api_request(f"https://api.github.com/repos/{repo}/releases/{release_id}/assets", headers)
    for asset in assets:
        if asset.get("name") == asset_name:
            aid = asset["id"]
            req = urllib.request.Request(
                f"https://api.github.com/repos/{repo}/releases/assets/{aid}",
                headers=headers,
                method="DELETE",
            )
            with urllib.request.urlopen(req, timeout=60):
                print(f"Deleted old asset {asset_name} ({aid}) on release {release_id}")

    up_headers = dict(headers)
    up_headers["Content-Type"] = content_type
    up_headers["Content-Length"] = str(len(data_bytes))
    res = api_request(
        f"https://uploads.github.com/repos/{repo}/releases/{release_id}/assets?name={asset_name}",
        up_headers,
        data=data_bytes,
        method="POST",
    )
    return res.get("browser_download_url", "")


def main() -> None:
    token = resolve_github_token()
    if not token:
        print("Missing GitHub token")
        sys.exit(1)

    repo = "abduvoitov11/kiberiz-releases"
    apk_path = Path("/home/torabek/Desktop/kiberiz4.apk")
    base_apk = Path("/home/torabek/KiberIz4/android/prev_release_base.apk")
    if not apk_path.exists():
        print(f"Missing APK: {apk_path}")
        sys.exit(1)

    apk_bytes = apk_path.read_bytes()
    size = len(apk_bytes)
    sha256 = hashlib.sha256(apk_bytes).hexdigest()
    version_name = "14.6.7"
    version_code = 72428
    changelog = (
        "🛡️ KiberIz v14.6.7 — Real-vaqtli kuchaytirilgan Chat Qulfi:\n"
        "✅ Chat ichidan 'Chatni qulflash' bosilgan zahoti chat darhol yopiladi va blokka tushadi.\n"
        "✅ Orqaga qaytib qayta kirish, preview orqali ko'rish va fon rejimidan qaytishda ham to'liq qop-qora ekranli qulf majburiy tekshiriladi."
    )

    patch_meta_bytes = None
    patch_bytes = None
    if base_apk.exists():
        patch_path = Path("/home/torabek/Desktop/kiberiz4.kpatch")
        meta = generate_kpatch(base_apk, apk_path, patch_path)
        meta["patch_url"] = f"https://github.com/{repo}/releases/download/v{version_name}/kiberiz4.kpatch"
        patch_bytes = patch_path.read_bytes()
        patch_meta_bytes = json.dumps(meta, indent=2).encode("utf-8")
        Path("/home/torabek/Desktop/patch_meta.json").write_bytes(patch_meta_bytes)
        print(
            f"Generated & bit-verified delta patch: {len(patch_bytes)} bytes "
            f"(copied={meta['copied_bytes']}, literal={meta['literal_bytes']})"
        )

    print(f"Publishing v{version_name} ({version_code}), size={size}, sha256={sha256}")
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "KiberIz-Releaser/1.0",
    }

    release_id = ensure_release(repo, version_name, changelog, headers)
    dl_url = replace_asset(repo, release_id, "kiberiz4.apk", apk_bytes, "application/vnd.android.package-archive", headers)
    print(f"Uploaded v{version_name} APK: {dl_url}")

    if patch_bytes is not None and patch_meta_bytes is not None:
        p_url = replace_asset(repo, release_id, "kiberiz4.kpatch", patch_bytes, "application/octet-stream", headers)
        m_url = replace_asset(repo, release_id, "patch_meta.json", patch_meta_bytes, "application/json", headers)
        print(f"Uploaded delta assets: {p_url} | {m_url}")

    try:
        replace_asset(repo, 456961977, "kiberiz4.apk", apk_bytes, "application/vnd.android.package-archive", headers)
        print("Synced legacy v14.0.0 release asset")
    except Exception as exc:
        print(f"Legacy asset sync note: {exc}")

    vjson_url = f"https://api.github.com/repos/{repo}/contents/version.json"
    file_info = api_request(vjson_url, headers)
    new_vjson = {
        "version_code": version_code,
        "versionCode": version_code,
        "version_name": version_name,
        "versionName": version_name,
        "download_url": f"https://github.com/{repo}/releases/download/v{version_name}/kiberiz4.apk",
        "downloadUrl": f"https://github.com/{repo}/releases/download/v{version_name}/kiberiz4.apk",
        "changelog": changelog,
        "sha256": sha256,
        "size_bytes": size,
    }
    raw_bytes = json.dumps(new_vjson, indent=2, ensure_ascii=False).encode("utf-8")
    update_payload = json.dumps({
        "message": f"Release KiberIz v{version_name}: Harden real-time Chat Lock",
        "content": base64.b64encode(raw_bytes).decode("utf-8"),
        "sha": file_info["sha"],
        "branch": "main",
    }).encode("utf-8")
    api_request(vjson_url, headers, data=update_payload, method="PUT")
    Path("/home/torabek/KiberIz4/version.json").write_bytes(raw_bytes)
    shutil.copy2(apk_path, base_apk)
    print("GitHub and local version.json updated to v14.6.7!")


if __name__ == "__main__":
    main()
