"""Independent reference codec for the stereo player tests."""

from collections import Counter

DICTIONARY = (0x2e00, 0x2e80, 0x2f00)


def decode(stream, dictionary):
    state = bytearray(18)
    packets, pos = [], 0
    while pos < len(stream):
        token = stream[pos]
        pos += 1
        if token == 255:
            return packets
        if token >= 128:
            packets.extend([bytes(state)] * ((token & 127) + 1))
            continue
        if token == 127:
            mask = int.from_bytes(stream[pos:pos+3], 'little')
            pos += 3
        else:
            mask = dictionary[token]
        if mask >= 1 << 18:
            raise ValueError('invalid register mask')
        for reg in range(18):
            if mask & (1 << reg):
                state[reg] = stream[pos]
                pos += 1
        packets.append(bytes(state))
    raise ValueError('no end marker in music staging area')


def encode(packets):
    masks, previous = [], None
    for packet in packets:
        masks.append(sum(1 << i for i, value in enumerate(packet)
                         if previous is None or value != previous[i]))
        previous = packet
    dictionary = [mask for mask, _ in Counter(m for m in masks if m).most_common(127)]
    indices = {mask: index for index, mask in enumerate(dictionary)}
    stream = bytearray()
    pos = 0
    while pos < len(packets):
        mask = masks[pos]
        if not mask:
            end = pos + 1
            while end < min(len(masks), pos + 127) and not masks[end]:
                end += 1
            stream.append(128 | (end - pos - 1))
            pos = end
            continue
        index = indices.get(mask, 127)
        stream.append(index)
        if index == 127:
            stream.extend(mask.to_bytes(3, 'little'))
        stream.extend(value for i, value in enumerate(packets[pos]) if mask & (1 << i))
        pos += 1
    stream.append(255)
    dictionary.extend([0] * (127 - len(dictionary)))
    if decode(stream, dictionary) != packets:
        raise ValueError('register stream round trip failed')
    return bytes(stream), dictionary
