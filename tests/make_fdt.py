"""Construit un faux device tree Amlogic (multi-DTB gzip) pour les tests."""
import gzip
import struct


def fdt(props: dict) -> bytes:
    strings, struct_ = b"", b""
    def pad(b): return b + b"\0" * (-len(b) % 4)
    def name_off(n):
        nonlocal strings
        off = strings.find(n.encode() + b"\0")
        if off < 0:
            off = len(strings); strings += n.encode() + b"\0"
        return off
    struct_ += struct.pack(">I", 1) + pad(b"\0")
    for k, v in props.items():
        val = v.encode() + b"\0"
        struct_ += struct.pack(">III", 3, len(val), name_off(k)) + pad(val)
    struct_ += struct.pack(">I", 1) + pad(b"cpus\0") + struct.pack(">III", 3, 4, name_off("model")) + b"cpu\0"
    struct_ += struct.pack(">II", 2, 2) + struct.pack(">I", 9)
    rsv = b"\0" * 16
    off_rsv = 40; off_struct = off_rsv + len(rsv); off_strings = off_struct + len(struct_)
    total = off_strings + len(strings)
    hdr = struct.pack(">IIIIIIIIII", 0xd00dfeed, total, off_struct, off_strings, off_rsv, 17, 16, 0,
                      len(strings), len(struct_))
    return hdr + rsv + struct_ + strings


def multi(model: str, ids: list[str], compress=True) -> bytes:
    blob = b"AML_" + struct.pack("<II", 2, len(ids)) + b"".join(
        fdt({"model": model, "amlogic-dt-id": i, "compatible": "amlogic, gxl"}) + b"\0" * 64 for i in ids)
    return gzip.compress(blob) if compress else blob


if __name__ == "__main__":
    import sys
    open(sys.argv[1], "wb").write(multi(sys.argv[2], sys.argv[3].split(",")))
