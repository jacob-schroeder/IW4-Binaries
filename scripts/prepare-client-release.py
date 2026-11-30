#!/usr/bin/env python3
"""Prepare an updater-ready APP SELF and its signed release metadata locally."""

import argparse
import hashlib
import os
import re
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PUBLIC_KEY = REPO / "release-keys/client-update.pem"
DEFAULT_SIGNER = Path.home() / ".config/iw4studio/client-release/signing.pem"
VERSION = re.compile(r"(?:0|[1-9][0-9]{0,2})(?:\.(?:0|[1-9][0-9]{0,2})){2}", re.ASCII)
MENU_LABEL = 0x006EF0FC
MAX_SELF = 16 * 1024 * 1024


def oscetool(*args):
    tool = os.environ.get("OSCETOOL", "oscetool")
    env = os.environ.copy()
    project_keys = REPO.parent / "ps3/ps3keys-master"
    if "IW4_PS3_KEYS" in env:
        env["PS3"] = env["IW4_PS3_KEYS"]
    elif project_keys.is_dir():
        env["PS3"] = str(project_keys)
    result = subprocess.run([tool, *args], env=env, capture_output=True, text=True)
    if result.returncode or "Error:" in result.stdout + result.stderr:
        raise ValueError("OpenSCETool could not process this candidate; check the executable and PS3 key directory")
    return result.stdout


def validate_app(path):
    data = path.read_bytes()
    if len(data) < 0x70 or len(data) > MAX_SELF or data[:4] != b"SCE\0":
        raise ValueError("Expected a signed SELF of at most 16 MiB")
    app_offset = struct.unpack_from(">Q", data, 0x28)[0]
    revision = struct.unpack_from(">H", data, 8)[0]
    auth, vendor, kind = struct.unpack_from(">QII", data, app_offset)
    if (revision, auth, vendor, kind) != (0x000A, 0x1010000001000003, 0x01000002, 4):
        raise ValueError("Expected a retail game 3.55 APP SELF")
    offset, size = struct.unpack_from(">QQ", data, 0x58)
    end = offset + size
    if not size or end > len(data):
        raise ValueError("Invalid SELF control records")
    while offset < end:
        kind, length = struct.unpack_from(">II", data, offset)
        if length < 16 or offset + length > end or kind == 3:
            raise ValueError("Unexpected NPDRM or invalid control record")
        offset += length
    return data


def validate_payload(elf, version):
    data = elf.read_bytes()
    if data[:7] != b"\x7fELF\x02\x02\x01" or struct.unpack_from(">HH", data, 16) != (2, 21):
        raise ValueError("Expected a big-endian PPC64 executable")
    headers = struct.unpack_from(">Q", data, 32)[0]
    entry_size, entries = struct.unpack_from(">HH", data, 54)
    if entry_size != 56 or not entries or headers + entries * entry_size > len(data):
        raise ValueError("Invalid ELF program header table")
    modulus_text = subprocess.check_output(["openssl", "rsa", "-pubin", "-in", PUBLIC_KEY,
                                            "-noout", "-modulus"], text=True).strip()
    if not re.fullmatch(r"Modulus=[0-9a-fA-F]{512}", modulus_text):
        raise ValueError("Expected the project RSA-2048 update public key")
    modulus = bytes.fromhex(modulus_text.split("=", 1)[1])
    label_found = key_found = False
    for i in range(entries):
        kind, _, offset, va, _, size, _, _ = struct.unpack_from(">II6Q", data, headers + i * entry_size)
        if kind != 1:
            continue
        if offset + size > len(data):
            raise ValueError("Invalid ELF load segment")
        if va <= MENU_LABEL < va + size:
            label_found = data.startswith(version.encode("ascii") + b"\0", offset + MENU_LABEL - va)
        key_found |= data.find(modulus, offset, offset + size) != -1
    if not label_found:
        raise ValueError("Requested version must match the in-game version label")
    if not key_found:
        raise ValueError("This candidate does not embed the project's updater public key")
    return data


def sign_app(source, destination):
    oscetool("-0", "SELF", "-1", "TRUE", "-s", "FALSE", "-2", "0A",
             "-3", "1010000001000003", "-4", "01000002", "-5", "APP",
             "-A", "0001000000000000", "-6", "0003005500000000", "-7", "TRUE",
             "-8", "4000000000000000000000000000000000000000000000000000000000000002",
             "-9", "00000000000000000000000000000000000000000000003B0000000100002000",
             "-e", source, destination)


def replace(path, data):
    if path.is_file() and path.read_bytes() == data:
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        tmp = Path(out.name)
        try:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        except BaseException:
            tmp.unlink(missing_ok=True)
            raise
    try:
        tmp.chmod(0o644)
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def prepare(args):
    if not VERSION.fullmatch(args.version):
        raise ValueError("Use major.minor.patch with components from 0 to 999 and no leading zeros")
    out = args.output_root.resolve()
    release = out / "release"
    manifest = release / "stable.txt"
    asset = release / "default_mp.self"
    prefix = ("IW4UPDATE1\n" + args.version + "\n").encode("ascii")
    current = manifest.read_bytes() if manifest.exists() else b""
    with tempfile.TemporaryDirectory(prefix="iw4-release-") as tmp:
        temp = Path(tmp)
        package = temp / "default_mp.self"
        recovered = temp / "recovered.elf"
        with args.input.open("rb") as src:
            magic = src.read(4)
        if magic == b"SCE\0":
            validate_app(args.input)
            shutil.copyfile(args.input, package)
        elif magic == b"\x7fELF":
            validate_payload(args.input, args.version)
            if current.startswith(prefix) and asset.is_file():
                # Reuse the tested bytes. Re-signing the same ELF may yield a different SELF.
                shutil.copyfile(asset, package)
            else:
                sign_app(args.input, package)
        else:
            raise ValueError("Expected a candidate ELF or 3.55 APP SELF")
        contents = validate_app(package)
        oscetool("-d", package, recovered)
        payload = validate_payload(recovered, args.version)
        if magic == b"\x7fELF" and payload != args.input.read_bytes():
            raise ValueError("Recovered ELF differs from the selected input")

        digest = hashlib.sha256(contents).hexdigest()
        body = prefix + f"{len(contents)}\n{digest}\n".encode("ascii")
        sig = subprocess.check_output(["openssl", "dgst", "-sha256", "-sign", args.signing_key,
                                       "-sigopt", "rsa_padding_mode:pkcs1"], input=body)
        if len(sig) != 256:
            raise ValueError("The manifest requires a 2048-bit RSA signature")
        sigfile = temp / "release.sig"
        sigfile.write_bytes(sig)
        subprocess.run(["openssl", "dgst", "-sha256", "-verify", PUBLIC_KEY, "-signature", sigfile],
                       input=body, check=True, stdout=subprocess.DEVNULL)
        signed = body + sig.hex().encode("ascii") + b"\n"
        if current.startswith(prefix) and current != signed:
            raise ValueError("This release version already has different signed bytes")
        release.mkdir(parents=True, exist_ok=True)
        replace(asset, contents)
        replace(manifest, signed)
        replace(out / "version.txt", (args.version + "\n").encode("ascii"))
        print(f"{args.version}  {digest}  {asset}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="updater-enabled candidate ELF or previously signed APP SELF")
    parser.add_argument("--version", required=True)
    parser.add_argument("--output-root", type=Path, default=REPO)
    parser.add_argument("--signing-key", type=Path, default=DEFAULT_SIGNER)
    try:
        prepare(parser.parse_args())
    except (OSError, ValueError, struct.error, subprocess.CalledProcessError) as exc:
        raise SystemExit(str(exc))
