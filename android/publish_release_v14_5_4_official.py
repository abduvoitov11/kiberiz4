"""Publish KiberIz v14.5.4 APK release and update OTA version.json on GitHub."""

import base64
import hashlib
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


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
        "name": f"KiberIz {tag}: Ikonka Ko'rinishi va Logotip Markazlashuvi Tuzatildi",
        "body": changelog,
        "draft": False,
        "prerelease": False,
    }).encode("utf-8")
    rel_data = api_request(f"https://api.github.com/repos/{repo}/releases", headers, data=payload, method="POST")
    release_id = rel_data["id"]
    print(f"Created release {tag} (ID: {release_id})")
    return release_id


def replace_apk_asset(repo: str, release_id: int, apk_bytes: bytes, headers: dict) -> str:
    """Deletes any existing kiberiz4.apk asset on release_id and uploads apk_bytes."""
    assets = api_request(f"https://api.github.com/repos/{repo}/releases/{release_id}/assets", headers)
    for asset in assets:
        if asset.get("name") == "kiberiz4.apk":
            aid = asset["id"]
            req = urllib.request.Request(
                f"https://api.github.com/repos/{repo}/releases/assets/{aid}",
                headers=headers,
                method="DELETE",
            )
            with urllib.request.urlopen(req, timeout=60):
                print(f"Deleted old asset {aid} on release {release_id}")

    up_headers = dict(headers)
    up_headers["Content-Type"] = "application/vnd.android.package-archive"
    up_headers["Content-Length"] = str(len(apk_bytes))
    res = api_request(
        f"https://uploads.github.com/repos/{repo}/releases/{release_id}/assets?name=kiberiz4.apk",
        up_headers,
        data=apk_bytes,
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
    if not apk_path.exists():
        print(f"Missing APK: {apk_path}")
        sys.exit(1)

    apk_bytes = apk_path.read_bytes()
    size = len(apk_bytes)
    sha256 = hashlib.sha256(apk_bytes).hexdigest()
    version_name = "14.5.4"
    version_code = 72415
    changelog = (
        "🛠️ KiberIz v14.5.4: Ilova ikonkasi ko'rinmay qolish xatosi to'liq bartaraf etildi va barcha logotiplar markazlashtirildi! "
        "✅ Launcher adaptive, monoxrom (Material You) va Settings vektor ikonkalari Android API 24+ formatida qayta kompilatsiya qilindi. "
        "✅ Barcha 8 ta ikonka (Falcon, Classic, Wolf, Matrix, Titanium, Gold, Sakura, Glacier) asosiy markaziy qismi bilan yumaloq va kvadrat shakllarda aniq o'rtaga joylashtirildi. "
        "✅ Splash ekrani, Intro, bildirishnomalar, QR markazi va sozlamalar sarlavhasi logotiplari markazlashuvi to'g'rilandi."
    )

    print(f"Publishing v{version_name} ({version_code}), size={size}, sha256={sha256}")
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "KiberIz-Releaser/1.0",
    }

    release_id = ensure_release(repo, version_name, changelog, headers)
    dl_url = replace_apk_asset(repo, release_id, apk_bytes, headers)
    print(f"Uploaded v{version_name} APK: {dl_url}")

    # Keep legacy v14.0.0 release asset synced for older clients
    try:
        replace_apk_asset(repo, 456961977, apk_bytes, headers)
        print("Synced legacy v14.0.0 release asset")
    except Exception as exc:
        print(f"Legacy asset sync note: {exc}")

    # Update version.json on GitHub main branch & locally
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
        "message": f"Release KiberIz v{version_name}: Fix launcher icons & center all logos",
        "content": base64.b64encode(raw_bytes).decode("utf-8"),
        "sha": file_info["sha"],
        "branch": "main",
    }).encode("utf-8")
    api_request(vjson_url, headers, data=update_payload, method="PUT")
    Path("/home/torabek/KiberIz4/version.json").write_bytes(raw_bytes)
    print("GitHub and local version.json updated to v14.5.4!")


if __name__ == "__main__":
    main()
