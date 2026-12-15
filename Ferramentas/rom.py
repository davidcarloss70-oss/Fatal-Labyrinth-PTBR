import struct

def checksum(data):
    return sum(x for x, in struct.iter_unpack('>H', data[0x200:])) & 0xffff


def ips(original, translated):
    if len(original) != len(translated) or len(original) > 0x400000:
        raise ValueError('Tamanhos de ROM incompatíveis.')
    patch = bytearray(b'PATCH')
    i = 0
    while i < len(original):
        if original[i] == translated[i]:
            i += 1
            continue
        start = i
        end = i + 1
        limit = min(start + 65535, len(original))
        while end < limit and original[end] != translated[end]:
            end += 1
        patch.extend(start.to_bytes(3, 'big'))
        patch.extend((end - start).to_bytes(2, 'big'))
        patch.extend(translated[start:end])
        i = end
    return bytes(patch + b'EOF')
