"""ZIP-entry-aware binary delta patch generator & verifier for KiberIz APK updates (KBP1)."""

import gzip
import hashlib
import io
import json
import struct
import zipfile
from pathlib import Path

MAGIC = b"KBP1"
OP_EOF = 0
OP_COPY = 1
OP_LITERAL = 2


def _compute_entry_spans(apk_bytes: bytes) -> list[tuple[int, int]]:
    """Returns sorted (start, end) raw byte spans for each ZIP local file entry."""
    spans: list[tuple[int, int]] = []
    with zipfile.ZipFile(io.BytesIO(apk_bytes), "r") as zf:
        infos = sorted(zf.infolist(), key=lambda i: i.header_offset)
        for info in infos:
            start = info.header_offset
            if apk_bytes[start : start + 4] != b"PK\x03\x04":
                raise ValueError(f"Invalid local header at {start} for {info.filename}")
            flags = struct.unpack_from("<H", apk_bytes, start + 6)[0]
            fname_len, extra_len = struct.unpack_from("<HH", apk_bytes, start + 26)
            data_end = start + 30 + fname_len + extra_len + info.compress_size
            if flags & 0x08:
                if apk_bytes[data_end : data_end + 4] == b"PK\x07\x08":
                    data_end += 16
                else:
                    data_end += 12
            spans.append((start, data_end))
    return spans


def generate_kpatch(old_apk_path: Path, new_apk_path: Path, out_patch_path: Path) -> dict:
    """Generates a gzipped KBP1 delta patch from old_apk to new_apk and returns metadata."""
    old_bytes = old_apk_path.read_bytes()
    new_bytes = new_apk_path.read_bytes()

    old_sha = hashlib.sha256(old_bytes).digest()
    new_sha = hashlib.sha256(new_bytes).digest()

    old_spans = _compute_entry_spans(old_bytes)
    new_spans = _compute_entry_spans(new_bytes)

    # Index old entries by exact raw SHA-256 of the local entry bytes
    old_index: dict[bytes, tuple[int, int]] = {}
    for o_start, o_end in old_spans:
        chunk = old_bytes[o_start:o_end]
        digest = hashlib.sha256(chunk).digest()
        if digest not in old_index:
            old_index[digest] = (o_start, o_end - o_start)

    stream = io.BytesIO()
    stream.write(MAGIC)
    stream.write(old_sha)
    stream.write(new_sha)
    stream.write(struct.pack(">Q", len(new_bytes)))

    def write_literal(data: bytes) -> None:
        if not data:
            return
        stream.write(struct.pack(">BI", OP_LITERAL, len(data)))
        stream.write(data)

    def write_copy(offset: int, length: int) -> None:
        stream.write(struct.pack(">BQI", OP_COPY, offset, length))

    pos = 0
    copied_bytes = 0
    literal_bytes = 0

    for n_start, n_end in new_spans:
        if n_start > pos:
            gap = new_bytes[pos:n_start]
            write_literal(gap)
            literal_bytes += len(gap)

        chunk = new_bytes[n_start:n_end]
        digest = hashlib.sha256(chunk).digest()
        match = old_index.get(digest)
        if match is not None:
            o_off, o_len = match
            if o_len == len(chunk) and old_bytes[o_off : o_off + o_len] == chunk:
                write_copy(o_off, o_len)
                copied_bytes += o_len
                pos = n_end
                continue

        write_literal(chunk)
        literal_bytes += len(chunk)
        pos = n_end

    if pos < len(new_bytes):
        tail = new_bytes[pos:]
        write_literal(tail)
        literal_bytes += len(tail)

    stream.write(struct.pack(">B", OP_EOF))

    compressed = gzip.compress(stream.getvalue(), compresslevel=6)
    out_patch_path.write_bytes(compressed)

    # Bit-for-bit self-verification
    verify_kpatch(old_bytes, compressed, new_bytes)

    return {
        "base_sha256": old_sha.hex(),
        "target_sha256": new_sha.hex(),
        "target_size": len(new_bytes),
        "patch_size": len(compressed),
        "copied_bytes": copied_bytes,
        "literal_bytes": literal_bytes,
    }


def verify_kpatch(old_bytes: bytes, patch_bytes: bytes, expected_new_bytes: bytes) -> None:
    """Applies patch_bytes onto old_bytes and asserts exact bit-for-bit match."""
    raw = gzip.decompress(patch_bytes)
    bio = io.BytesIO(raw)
    if bio.read(4) != MAGIC:
        raise AssertionError("Bad KBP1 magic")
    base_sha = bio.read(32)
    target_sha = bio.read(32)
    target_size = struct.unpack(">Q", bio.read(8))[0]

    if base_sha != hashlib.sha256(old_bytes).digest():
        raise AssertionError("Base SHA mismatch")

    out = bytearray()
    while True:
        op_b = bio.read(1)
        if not op_b:
            break
        op = op_b[0]
        if op == OP_EOF:
            break
        if op == OP_COPY:
            off, length = struct.unpack(">QI", bio.read(12))
            out.extend(old_bytes[off : off + length])
        elif op == OP_LITERAL:
            length = struct.unpack(">I", bio.read(4))[0]
            out.extend(bio.read(length))
        else:
            raise AssertionError(f"Unknown opcode {op}")

    if len(out) != target_size:
        raise AssertionError(f"Size mismatch: {len(out)} != {target_size}")
    if hashlib.sha256(out).digest() != target_sha:
        raise AssertionError("Target SHA mismatch after apply")
    if bytes(out) != expected_new_bytes:
        raise AssertionError("Reconstructed bytes do not match new APK")
