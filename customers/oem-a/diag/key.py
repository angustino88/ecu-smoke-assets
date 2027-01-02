"""Key of the simulated ECU. A real project uses the DLL of the supplier, which stays out of Git."""


def key(seed: bytes, level: int) -> bytes:
    return bytes(byte ^ 0x5A for byte in seed)
