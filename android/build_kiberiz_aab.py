"""Build and sign a Google Play Store Android App Bundle (.aab) from KiberIz-Telegram.apk."""

import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ANDROID_DIR = Path("/home/torabek/KiberIz4/android")
INPUT_APK = ANDROID_DIR / "KiberIz-Telegram.apk"
OUTPUT_AAB = ANDROID_DIR / "kiberiz4.aab"
DESKTOP_AAB = Path("/home/torabek/Desktop/kiberiz4.aab")
BUNDLETOOL_JAR = ANDROID_DIR / "tools/bundletool-all.jar"
KEYSTORE = ANDROID_DIR / "kiberiz.keystore"
KEY_ALIAS = "kiberiz"
KEY_PASS = "kiberiz2026"

SIGNATURE_EXTS = (".SF", ".RSA", ".DSA", ".EC")


def convert_apk_to_proto(apk_path: Path, proto_apk_path: Path) -> None:
    """Uses Android SDK aapt2 to convert binary manifest/resources to protobuf format."""
    subprocess.run(
        ["aapt2", "convert", "--output-format", "proto", "-o", str(proto_apk_path), str(apk_path)],
        check=True,
    )


def repack_proto_to_base_module(proto_apk_path: Path, base_zip_path: Path) -> None:
    """Remaps APK entries into bundletool base module zip layout."""
    with zipfile.ZipFile(proto_apk_path, "r") as zin, zipfile.ZipFile(base_zip_path, "w") as zout:
        for item in zin.infolist():
            name = item.filename
            if item.is_dir():
                continue

            if name == "META-INF/MANIFEST.MF" or (
                name.startswith("META-INF/") and any(name.endswith(ext) for ext in SIGNATURE_EXTS)
            ):
                continue

            data = zin.read(name)

            if name == "AndroidManifest.xml":
                target = "manifest/AndroidManifest.xml"
            elif name in ("resources.pb", "resources.arsc"):
                target = name
            elif name.startswith("classes") and name.endswith(".dex") and "/" not in name:
                target = f"dex/{name}"
            elif name.startswith(("res/", "assets/", "lib/")):
                target = name
            else:
                target = f"root/{name}"

            compress = zipfile.ZIP_STORED if item.compress_type == zipfile.ZIP_STORED else zipfile.ZIP_DEFLATED
            zout.writestr(target, data, compress_type=compress)


def build_and_sign_aab() -> None:
    if not INPUT_APK.exists():
        print(f"Missing input APK: {INPUT_APK}")
        sys.exit(1)
    if not BUNDLETOOL_JAR.exists():
        print(f"Missing bundletool jar: {BUNDLETOOL_JAR}")
        sys.exit(1)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        proto_apk = tmp / "proto.apk"
        base_zip = tmp / "base.zip"

        print("Converting APK resources & manifest to protobuf format...")
        convert_apk_to_proto(INPUT_APK, proto_apk)

        print("Packing App Bundle base module (base.zip)...")
        repack_proto_to_base_module(proto_apk, base_zip)

        if OUTPUT_AAB.exists():
            OUTPUT_AAB.unlink()

        print("Running bundletool build-bundle...")
        subprocess.run(
            [
                "java", "-jar", str(BUNDLETOOL_JAR),
                "build-bundle",
                f"--modules={base_zip}",
                f"--output={OUTPUT_AAB}",
            ],
            check=True,
        )

    print("Signing .aab with upload keystore (jarsigner SHA256withRSA)...")
    subprocess.run(
        [
            "jarsigner",
            "-keystore", str(KEYSTORE),
            "-storepass", KEY_PASS,
            "-keypass", KEY_PASS,
            "-digestalg", "SHA-256",
            "-sigalg", "SHA256withRSA",
            str(OUTPUT_AAB),
            KEY_ALIAS,
        ],
        check=True,
    )

    print("Validating .aab with bundletool validate...")
    subprocess.run(
        ["java", "-jar", str(BUNDLETOOL_JAR), "validate", f"--bundle={OUTPUT_AAB}"],
        check=True,
    )

    subprocess.run(["cp", "-f", str(OUTPUT_AAB), str(DESKTOP_AAB)], check=True)
    subprocess.run(["chown", "torabek:torabek", str(DESKTOP_AAB)], check=True)

    size_mb = round(OUTPUT_AAB.stat().st_size / 1024 / 1024, 2)
    print(f"AAB ready & validated: {OUTPUT_AAB} ({size_mb} MB) and {DESKTOP_AAB}")


if __name__ == "__main__":
    build_and_sign_aab()
