import os
import sys
import struct
import re
import json
import time
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ANDROID_DIR = Path("/home/torabek/KiberIz4/android")
SRC_DIR = ANDROID_DIR / "ayugram_src"
LOCALES_DIR = ANDROID_DIR / "locales"
LOCALES_DIR.mkdir(parents=True, exist_ok=True)

CACHE_CORE_FILE = LOCALES_DIR / "full_uzbek_translations.json"
CACHE_EXTERA_FILE = LOCALES_DIR / "extera_uz_translations.json"
CACHE_AYU_FILE = LOCALES_DIR / "ayu_uz_translations.json"

def protect_string(s):
    # Protect format specifiers like %1$s, %2$d, %s, %d, %1$d, %f, \n, markdown **
    patterns = re.findall(r'%\d+\$[a-zA-Z]|%[a-zA-Z]|⭐️|💎|\bTON\b|\bFragment\b', s)
    placeholders = {}
    cleaned = s
    for i, p in enumerate(patterns):
        token = f"ZZ{i}ZZ"
        placeholders[token] = p
        cleaned = cleaned.replace(p, token, 1)
    return cleaned, placeholders

def unprotect_string(s, placeholders):
    for token, p in placeholders.items():
        s = re.sub(rf'\b{token}\b|{token}', p, s, flags=re.IGNORECASE)
    return s

def translate_batch(batch):
    # batch is list of strings
    if not batch:
        return []
    protected = []
    all_placeholders = []
    for item in batch:
        cleaned, pl = protect_string(item)
        protected.append(cleaned)
        all_placeholders.append(pl)

    joined = "\n__DELIM__\n".join(protected)
    url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl=uz&dt=t&q={urllib.parse.quote(joined)}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                full_text = "".join([part[0] for part in data[0]])
                parts = full_text.split("\n__DELIM__\n")
                if len(parts) != len(batch):
                    # fallback to item-by-item if split size mismatch
                    results = []
                    for pr, pl in zip(protected, all_placeholders):
                        item_url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl=uz&dt=t&q={urllib.parse.quote(pr)}"
                        try:
                            with urllib.request.urlopen(urllib.request.Request(item_url, headers={"User-Agent": "Mozilla/5.0"}), timeout=5) as r2:
                                d2 = json.loads(r2.read().decode('utf-8'))
                                res_text = "".join([part[0] for part in d2[0]])
                                results.append(unprotect_string(res_text, pl).strip())
                        except Exception:
                            results.append(unprotect_string(pr, pl).strip())
                    return results
                else:
                    return [unprotect_string(part, pl).strip() for part, pl in zip(parts, all_placeholders)]
        except Exception as e:
            time.sleep(1 + attempt)
    # If all retries fail, return original batch
    return batch

def batch_translate_dict(to_translate_dict, max_workers=16, chunk_size=15):
    items = list(to_translate_dict.items()) # (key, english_text)
    total = len(items)
    print(f"Translating {total} items with {max_workers} threads, batch size {chunk_size}...")
    
    chunks = [items[i:i+chunk_size] for i in range(0, total, chunk_size)]
    translated_dict = {}

    def process_chunk(chunk):
        keys = [c[0] for c in chunk]
        texts = [c[1] for c in chunk]
        tr_texts = translate_batch(texts)
        return list(zip(keys, tr_texts))

    completed = 0
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        for chunk_res in executor.map(process_chunk, chunks):
            for k, tr in chunk_res:
                translated_dict[k] = tr
            completed += len(chunk_res)
            if completed % 500 == 0 or completed == total:
                print(f"  Progress: {completed} / {total} translated ({completed*100//total}%)")
    return translated_dict

def main():
    print("=== Step 1: Loading resources and existing translations ===")
    r_strings = {}
    with open(SRC_DIR / "smali/org/telegram/messenger/R$string.smali") as f:
        for line in f:
            m = re.search(r"\.field public static ([a-zA-Z0-9_]+):I = (0x[0-9a-fA-F]+)", line)
            if m:
                r_strings[int(m.group(2), 16)] = m.group(1)

    data = open(SRC_DIR / "assets/string_resource_ids.bin", "rb").read()
    count = struct.unpack("<I", data[:4])[0]
    offset = 4
    hash_to_name = {}
    name_to_hash = {}
    for _ in range(count):
        res_id, h = struct.unpack("<II", data[offset:offset+8])
        offset += 8
        if res_id in r_strings:
            hash_to_name[h] = r_strings[res_id]
            name_to_hash[r_strings[res_id]] = h

    # Parse en_entries
    def parse_serialized_data(data):
        offset = 0
        def read_int32():
            nonlocal offset
            val = struct.unpack("<I", data[offset:offset+4])[0]
            offset += 4
            return val
        def read_string():
            nonlocal offset
            first = data[offset]
            offset += 1
            if first < 254:
                slen = first
            else:
                slen = data[offset] | (data[offset+1] << 8) | (data[offset+2] << 16)
                offset += 3
            s = data[offset:offset+slen].decode("utf-8", errors="replace")
            offset += slen
            pad = (4 - ((slen + (1 if first < 254 else 4)) % 4)) % 4
            offset += pad
            return s
        count = read_int32()
        entries = {}
        for _ in range(count):
            k = read_int32()
            v = read_string()
            entries[k] = v
        return entries

    en_entries = parse_serialized_data(open(SRC_DIR / "assets/localization_en.bin", "rb").read())
    uz_entries = parse_serialized_data(open(SRC_DIR / "assets/localization_uz.bin", "rb").read())

    ex_path = LOCALES_DIR / "telegram_uz_ex.xml"
    bg_path = LOCALES_DIR / "telegram_uz_bgram.xml"

    # Load cache if exists
    cache_core = {}
    if CACHE_CORE_FILE.exists():
        try:
            cache_core = json.loads(CACHE_CORE_FILE.read_text(encoding='utf-8'))
            print(f"Loaded {len(cache_core)} cached core translations.")
        except Exception:
            pass

    translated_core = dict(cache_core)

    # Load from XMLs
    if ex_path.exists():
        for s in ET.parse(ex_path).getroot().findall("string"):
            name = s.get("name")
            val = s.text or ""
            if name in name_to_hash and val:
                translated_core[name] = val

    if bg_path.exists():
        for s in ET.parse(bg_path).getroot().findall("string"):
            name = s.get("name")
            val = s.text or ""
            if name in name_to_hash and val and name not in translated_core:
                translated_core[name] = val

    # Merge uz_entries
    for k, v in uz_entries.items():
        if k in hash_to_name and v:
            name = hash_to_name[k]
            if name not in translated_core:
                translated_core[name] = v

    # Find what is missing in core
    missing_core = {}
    for k, v in en_entries.items():
        name = hash_to_name.get(k)
        if not name:
            continue
        if name not in translated_core or not translated_core[name]:
            missing_core[name] = v

    print(f"Core entries: {len(en_entries)}, already translated: {len(translated_core)}, missing: {len(missing_core)}")

    if missing_core:
        newly_translated = batch_translate_dict(missing_core, max_workers=20, chunk_size=20)
        translated_core.update(newly_translated)
        CACHE_CORE_FILE.write_text(json.dumps(translated_core, ensure_ascii=False, indent=2), encoding='utf-8')
        print(f"Saved {len(translated_core)} translations to {CACHE_CORE_FILE}")

    # === Step 2: Translate extera.xml ===
    en_ex_path = SRC_DIR / "assets/extera_locales/values/extera.xml"
    uz_ex_path = SRC_DIR / "assets/extera_locales/values-uz/extera.xml"
    cache_extera = {}
    if CACHE_EXTERA_FILE.exists():
        try:
            cache_extera = json.loads(CACHE_EXTERA_FILE.read_text(encoding='utf-8'))
        except Exception:
            pass
    
    extera_uz = dict(cache_extera)
    if uz_ex_path.exists():
        for s in ET.parse(uz_ex_path).getroot().findall("string"):
            n = s.get("name")
            t = s.text or ""
            if n and t and n not in extera_uz:
                extera_uz[n] = t

    en_ex_tree = ET.parse(en_ex_path)
    missing_extera = {}
    for s in en_ex_tree.getroot().findall("string"):
        n = s.get("name")
        t = s.text or ""
        if n and (n not in extera_uz or not extera_uz[n]):
            missing_extera[n] = t

    print(f"Extera strings missing: {len(missing_extera)}")
    if missing_extera:
        newly_tr_ex = batch_translate_dict(missing_extera, max_workers=10, chunk_size=20)
        extera_uz.update(newly_tr_ex)
        CACHE_EXTERA_FILE.write_text(json.dumps(extera_uz, ensure_ascii=False, indent=2), encoding='utf-8')
        print(f"Saved {len(extera_uz)} extera translations to {CACHE_EXTERA_FILE}")

    # === Step 3: Translate ayu.xml ===
    en_ayu_path = SRC_DIR / "assets/ayu_locales/values/ayu.xml"
    cache_ayu = {}
    if CACHE_AYU_FILE.exists():
        try:
            cache_ayu = json.loads(CACHE_AYU_FILE.read_text(encoding='utf-8'))
        except Exception:
            pass

    ayu_uz = dict(cache_ayu)
    en_ayu_tree = ET.parse(en_ayu_path)
    missing_ayu = {}
    for s in en_ayu_tree.getroot().findall("string"):
        n = s.get("name")
        t = s.text or ""
        if n and (n not in ayu_uz or not ayu_uz[n]):
            missing_ayu[n] = t

    print(f"Ayu strings missing: {len(missing_ayu)}")
    if missing_ayu:
        newly_tr_ayu = batch_translate_dict(missing_ayu, max_workers=10, chunk_size=20)
        ayu_uz.update(newly_tr_ayu)
        CACHE_AYU_FILE.write_text(json.dumps(ayu_uz, ensure_ascii=False, indent=2), encoding='utf-8')
        print(f"Saved {len(ayu_uz)} ayu translations to {CACHE_AYU_FILE}")

    print("ALL TRANSLATIONS COMPLETE AND PERSISTED!")

if __name__ == '__main__':
    main()
