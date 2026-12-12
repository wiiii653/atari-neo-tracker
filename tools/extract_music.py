"""Read ordered segments in a player XEX."""


def segments(data):
    if not data.startswith(b"\xff\xff"):
        raise ValueError("missing XEX header")
    pos = 2
    while pos < len(data):
        if pos + 2 > len(data):
            raise ValueError(f"truncated segment header at {pos:#x}")
        start = int.from_bytes(data[pos:pos + 2], "little")
        pos += 2
        if start == 0xffff:
            continue
        if pos + 2 > len(data):
            raise ValueError(f"truncated segment end at {pos:#x}")
        end = int.from_bytes(data[pos:pos + 2], "little")
        pos += 2
        size = end - start + 1
        if size <= 0 or pos + size > len(data):
            raise ValueError(f"invalid segment ${start:04X}-${end:04X}")
        yield start, end, data[pos:pos + size]
        pos += size
