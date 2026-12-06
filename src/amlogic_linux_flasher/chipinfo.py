"""Identification de la puce d'une box en mode USB burn (WorldCup, 1b8e:c003).

Le VID/PID est le même pour toutes les puces Amlogic : il ne dit rien du modèle.
On interroge donc la ROM :
  - « update identify 7 » : mode de la box (ROM / U-Boot)
  - « update chipid »     : identifiant de puce, qui commence par « AML<famille> »
                            (ex. AMLGXL…), comme dans le code commenté d'aml-flash-tool.
En mode U-Boot (box qui a encore un firmware), on lit en plus le device tree
stocké sur l'eMMC (« update mread store _aml_dtb ») : il donne le nom de la carte
(« model ») et l'identifiant Amlogic (ex. gxl_p281_1g : puce, carte de référence, RAM).
Le nom commercial n'y figure que si le fabricant l'a mis dans « model ».
"""

from __future__ import annotations

import gzip
import re
import struct
import subprocess
import tempfile
from pathlib import Path

from . import paths

# famille → (puces, valeur du choix SoC dans l'interface ou None)
FAMILIES = {
    "GXBB": ("S905", None),
    "GXL": ("S905X / S905W / S905D / S905L", "gxl"),
    "GXM": ("S912", "gxl"),
    "GXLX": ("S905L / S805X", "gxl"),
    "TXL": ("T950 / T960", None),
    "TXLX": ("T962", "txlx"),
    "AXG": ("A113", "axg"),
    "G12A": ("S905X2 / S905Y2 / S905D2", "g12a"),
    "G12B": ("S922X / A311D", "g12a"),
    "SM1": ("S905X3 / S905D3", "g12a"),
    "TL1": ("T962X2", None),
    "TM2": ("T962E2", None),
}


def _run(*args: str, timeout: float = 6) -> str:
    try:
        p = subprocess.run(
            [str(paths.UPDATE_BIN), *args], capture_output=True, text=True,
            errors="replace", timeout=timeout, stdin=subprocess.DEVNULL,
        )
        return p.stdout + p.stderr
    except (OSError, subprocess.TimeoutExpired):
        return ""


def stage(identify_out: str) -> str:
    """« rom », « uboot » ou « » d'après « This firmware version is a-b-c-d… »."""
    m = re.search(r"version is\s*(\d+)-(\d+)", identify_out)
    if not m:
        return ""
    return "uboot" if m.group(1) == "0" else "rom"


def family_from_chipid(out: str) -> str:
    m = re.search(r"ChipID is:\s*0x([0-9a-fA-F]+)", out)
    if not m:
        return ""
    hexs = m.group(1)
    if len(hexs) % 2:
        hexs = hexs[:-1]
    try:
        text = bytes.fromhex(hexs).decode("ascii", "replace")
    except ValueError:
        return ""
    if not text.startswith("AML"):
        return ""
    rest = text[3:]
    # la plus longue famille connue qui correspond (GXLX avant GXL…)
    for fam in sorted(FAMILIES, key=len, reverse=True):
        if rest.upper().startswith(fam):
            return fam
    m2 = re.match(r"[A-Z0-9]+", rest.upper())
    return m2.group(0)[:4] if m2 else ""


# ------------------------------------------------------------ device tree
FDT_MAGIC = b"\xd0\x0d\xfe\xed"
GENERIC_MODELS = {"amlogic", "amlogic meson", ""}


def _fdt_root_props(blob: bytes, off: int) -> dict:
    """Propriétés texte du nœud racine d'un FDT situé à l'offset off."""
    try:
        _, total, o_struct, o_strings = struct.unpack_from(">IIII", blob, off)
        if total < 40 or off + total > len(blob):
            total = len(blob) - off
        base_s, base_t = off + o_struct, off + o_strings
        pos, depth, props = base_s, 0, {}
        end = off + total
        while pos + 4 <= end:
            tok, = struct.unpack_from(">I", blob, pos)
            pos += 4
            if tok == 1:  # BEGIN_NODE
                depth += 1
                z = blob.index(b"\0", pos)
                pos = off + ((z + 1 - off + 3) & ~3)  # alignement relatif au début du FDT
                if depth > 1:
                    break  # on ne lit que les propriétés de la racine
            elif tok == 3:  # PROP
                ln, nameoff = struct.unpack_from(">II", blob, pos)
                pos += 8
                val = blob[pos:pos + ln]
                pos = off + ((pos + ln - off + 3) & ~3)
                z = blob.index(b"\0", base_t + nameoff)
                name = blob[base_t + nameoff:z].decode("ascii", "replace")
                if name in ("model", "amlogic-dt-id", "compatible", "coreboot-dt-id"):
                    props[name] = val.split(b"\0")[0].decode("ascii", "replace").strip()
            elif tok == 4:  # NOP
                continue
            else:
                break
        return props
    except (struct.error, ValueError):
        return {}


def parse_dtb(data: bytes) -> list[dict]:
    """Renvoie les propriétés racine de chaque device tree trouvé (multi-DTB, gzip…)."""
    if data[:2] == b"\x1f\x8b":
        try:
            data = gzip.decompress(data)
        except Exception:  # noqa: BLE001 — données tronquées : on garde ce qu'on a
            try:
                data = gzip.GzipFile(fileobj=__import__("io").BytesIO(data)).read()
            except Exception:  # noqa: BLE001
                return []
    out, start = [], 0
    while True:
        i = data.find(FDT_MAGIC, start)
        if i < 0:
            break
        props = _fdt_root_props(data, i)
        if props:
            out.append(props)
        start = i + 4
    return out


def board_from_dtbs(dtbs: list[dict]) -> dict:
    """Résume : {model, dt_ids, family}."""
    models = [d.get("model", "") for d in dtbs]
    ids = [d.get("amlogic-dt-id", "") for d in dtbs if d.get("amlogic-dt-id")]
    model = next((m for m in models if m.lower() not in GENERIC_MODELS), "")
    family = ""
    for i in ids:
        fam = i.split("_", 1)[0].upper()
        if fam in FAMILIES:
            family = fam
            break
    if not family:
        for d in dtbs:
            m = re.search(r"amlogic,\s*(gxbb|gxl|gxm|g12a|g12b|sm1|axg|txlx)", d.get("compatible", ""))
            if m:
                family = m.group(1).upper()
                break
    return {"model": model, "dt_ids": list(dict.fromkeys(ids)), "family": family}


def read_board(timeout: float = 20) -> dict:
    """En mode U-Boot : lit la partition device tree de l'eMMC (lecture seule)."""
    paths.ensure_dirs()
    with tempfile.TemporaryDirectory(dir=paths.CACHE_DIR) as tmp:
        for part in ("_aml_dtb", "dtb"):
            dst = Path(tmp) / f"{part}.bin"
            _run("mread", "store", part, "normal", "0x40000", str(dst), timeout=timeout)
            if dst.is_file() and dst.stat().st_size:
                dtbs = parse_dtb(dst.read_bytes())
                if dtbs:
                    return board_from_dtbs(dtbs)
    return {}


def probe() -> dict:
    """Interroge la box. Renvoie {stage, family, chips, soc, model, dt_ids}.

    Ne lève jamais d'exception.
    """
    info = {"stage": "", "family": "", "chips": "", "soc": None, "model": "", "dt_ids": []}
    out = _run("identify", "7")
    info["stage"] = stage(out)
    fam = ""
    if info["stage"] == "rom":
        fam = family_from_chipid(_run("chipid"))
    elif info["stage"] == "uboot":
        try:
            board = read_board()
        except Exception:  # noqa: BLE001
            board = {}
        info["model"] = board.get("model", "")
        info["dt_ids"] = board.get("dt_ids", [])
        fam = board.get("family", "")
    if fam:
        info["family"] = fam
        chips, soc = FAMILIES.get(fam, ("", None))
        info["chips"] = chips
        info["soc"] = soc
    return info


def ram_of(dt_ids: list[str]) -> str:
    """« gxl_p281_1g » → « 1 Go » (si un seul identifiant)."""
    rams = {m.group(1) for i in dt_ids for m in [re.search(r"_(\d+)g$", i.lower())] if m}
    return f"{rams.pop()} G" if len(rams) == 1 else ""


def describe(info: dict) -> str:
    """Texte court pour la colonne État : modèle si connu, sinon puce."""
    parts = []
    if info.get("model"):
        parts.append(info["model"])
    elif info.get("dt_ids"):
        boards = {re.sub(r"_\d+g$", "", i) for i in info["dt_ids"]}
        parts.append(info["dt_ids"][0] if len(info["dt_ids"]) == 1 else " / ".join(sorted(boards)))
    chip = ""
    if info.get("chips"):
        chip = f"{info['chips']} ({info['family'].lower()})"
    elif info.get("family"):
        chip = info["family"]
    if chip:
        parts.append(f"[{chip}]" if parts else chip)
    return " ".join(parts)
