"""Verify an RP2350 Arm secure UF2 against its sibling release binary."""
from pathlib import Path
import struct
import sys


def verify(path):
    uf2 = path.read_bytes()
    binary = path.with_suffix(".bin").read_bytes()
    base = 0x10000000
    limit = base + 0x1F9000
    if not uf2 or len(uf2) % 512 or not binary:
        raise ValueError("Empty or truncated input")
    # SDK picotool RP2350-E10 ignore block precedes the Arm application.
    header = struct.pack("<8I", 0x0A324655, 0x9E5D5157, 0xA000,
                         limit + 0xF00, 256, 0, 2, 0xE48BFF57)
    if uf2[:512] != (header + b"\xef"*256 + struct.pack("<I", 0x9957E304)
                     + bytes(216) + struct.pack("<I", 0x0AB16F30)):
        raise ValueError("Invalid RP2350 workaround block")
    uf2 = uf2[512:]
    image = bytearray()
    for i in range(0, len(uf2), 512):
        block = uf2[i:i+512]
        a, b, flags, addr, size, index, count, family = struct.unpack_from("<8I", block)
        if (a, b, block[-4:]) != (0x0A324655, 0x9E5D5157, b"0o\xb1\x0a"):
            raise ValueError(f"Bad UF2 magic at {i}")
        if flags != 0x2000 or family != 0xE48BFF59:
            raise ValueError(f"Unexpected flags/family {flags:#x}/{family:#x}")
        if index != i // 512 or count != len(uf2) // 512 or size != 256:
            raise ValueError(f"Bad UF2 sequence at {i}")
        if addr != base + len(image) or addr + size > limit:
            raise ValueError(f"Bad flash address {addr:#x}")
        image.extend(block[32:32+size])
    if image[:len(binary)] != binary or len(image) - len(binary) >= 256:
        raise ValueError("UF2 does not match BIN")
    print(f"{len(binary)} bytes, {len(image)//256} pages, end exclusive {base+len(image):#x}")
    print(f"{limit-base-len(image)} bytes before reserved flash")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
