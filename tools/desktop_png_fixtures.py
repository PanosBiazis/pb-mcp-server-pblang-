"""Independent PNG test vectors; generated from the public PNG format, no copied codec.

Python zlib encodes scanlines; Pillow independently decodes both original and
sanitized images. Product parsing and metadata removal remain PBLang.
"""
import base64
import io
import json
import struct
import zlib

SIGNATURE = b"\x89PNG\r\n\x1a\n"
LAYOUT = [(0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4),
          (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2)]


def chunk(name, data):
    return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))


def paeth(a, b, c):
    predictor = a + b - c
    return min((a, b, c), key=lambda x: abs(predictor - x))


def png(color=6, depth=8, interlace=0, filter_type=0, width=9, height=9):
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color]
    levels = min(16, 1 << depth) if color == 3 else 1 << depth
    samples = [[[((x * 7 + y * 11 + c * 23) % levels) for c in range(channels)]
                for x in range(width)] for y in range(height)]
    raw = bytearray()
    bpp = max(1, (channels * depth + 7) // 8)
    for sx, sy, dx, dy in (LAYOUT if interlace else [(0, 0, 1, 1)]):
        previous = None
        for y in range(sy, height, dy):
            values = [v for x in range(sx, width, dx) for v in samples[y][x]]
            if not values:
                continue
            row = bytearray()
            if depth == 16:
                for v in values:
                    row.extend(struct.pack(">H", v))
            elif depth == 8:
                row.extend(values)
            else:
                for start in range(0, len(values), 8 // depth):
                    value = 0
                    for i, sample in enumerate(values[start:start + 8 // depth]):
                        value |= sample << (8 - depth * (i + 1))
                    row.append(value)
            filtered = bytearray([filter_type])
            for i, value in enumerate(row):
                a = row[i-bpp] if i >= bpp else 0
                b = previous[i] if previous is not None else 0
                c = previous[i-bpp] if previous is not None and i >= bpp else 0
                predictor = (0, a, b, (a+b)//2, paeth(a, b, c))[filter_type]
                filtered.append((value - predictor) & 255)
            raw.extend(filtered)
            previous = row
    header = struct.pack(">IIBBBBB", width, height, depth, color, 0, 0, interlace)
    prefix = SIGNATURE + chunk(b"IHDR", header)
    prefix += chunk(b"gAMA", struct.pack(">I", 45455)) + chunk(b"sRGB", b"\x00")
    if color == 3:
        prefix += chunk(b"PLTE", bytes(v for i in range(levels) for v in (i*13 % 256, i*7 % 256, i*3 % 256)))
        prefix += chunk(b"tRNS", bytes(i*17 % 256 for i in range(levels)))
    elif color in (0, 2):
        prefix += chunk(b"tRNS", b"\x00\x00" * channels)
    prefix += chunk(b"tEXt", b"Comment\0private-canary")
    compressed = zlib.compress(raw)
    body = chunk(b"IDAT", compressed[:len(compressed)//2]) + chunk(b"IDAT", compressed[len(compressed)//2:])
    return prefix + body + chunk(b"IEND", b"")


def chunks(image):
    at = 8
    while at < len(image):
        size = struct.unpack(">I", image[at:at+4])[0]
        yield image[at+4:at+8], image[at+8:at+8+size]
        at += size + 12


def rewrite(image, transform):
    return SIGNATURE + b"".join(chunk(k, v) for k, v in transform(list(chunks(image))))


def cases():
    result = []
    def add(name, data, ok, options=None):
        result.append(dict(name=name, data=base64.b64encode(data).decode(), accept=ok, options=options or {}))
    formats = [(0, d) for d in (1, 2, 4, 8, 16)] + [(3, d) for d in (1, 2, 4, 8)]
    formats += [(c, d) for c in (2, 4, 6) for d in (8, 16)]
    for c, d in formats:
        for interlace in (0, 1):
            for f in range(5):
                add(f"color{c}-depth{d}-adam{interlace}-filter{f}", png(c, d, interlace, f), True)
    for w, h in ((1, 1), (1, 8), (8, 1), (2, 2)):
        add(f"small-adam-{w}-{h}", png(3, 1, 1, 4, w, h), True)
    good = png()
    add("truncated", good[:-1], False)
    add("trailing", good+b"private-canary", False)
    broken = bytearray(good); broken[30] ^= 1
    add("CRC", broken, False)
    add("duplicate-IHDR", rewrite(good, lambda c: [c[0]] + c), False)
    add("unknown-critical", rewrite(good, lambda c: c[:1]+[(b"ABCD", b"")]+c[1:]), False)
    add("invalid-name", rewrite(good, lambda c: c[:1]+[(b"aa1a", b"")]+c[1:]), False)
    add("reserved-bit", rewrite(good, lambda c: c[:1]+[(b"abcd", b"")]+c[1:]), False)
    add("animation", rewrite(good, lambda c: c[:1]+[(b"acTL", struct.pack(">II", 1, 0))]+c[1:]), False)
    add("split-IDAT", rewrite(good, lambda c: c[:-2]+[(b"tEXt", b"a\0b")]+c[-2:]), False)
    add("missing-IDAT", rewrite(good, lambda c: [x for x in c if x[0]!=b"IDAT"]), False)
    add("missing-IEND", rewrite(good, lambda c: c[:-1]), False)
    add("chunk-count", rewrite(good, lambda c: c[:1]+[(b"tEXt", b"a\0b")]*1024+c[1:]), False)
    add("input-limit", good, False, {"max_input_bytes": 64})
    add("width-limit", good, False, {"max_width": 8})
    add("height-limit", good, False, {"max_height": 8})
    add("decoded-limit", good, False, {"max_decoded_bytes": 1})
    add("bad-option", good, False, {"max_width": -1})
    add("unknown-option", good, False, {"max_wdth": 1})
    def body(stream, header=None):
        h = header or struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0)
        return SIGNATURE+chunk(b"IHDR", h)+chunk(b"IDAT", stream)+chunk(b"IEND", b"")
    add("inflate-bomb", body(zlib.compress(b"\0"*2097152)), False)
    add("short-raw", body(zlib.compress(b"\0")), False)
    add("filter-5", body(zlib.compress(b"\x05\0")), False)
    adler = bytearray(zlib.compress(b"\0\0")); adler[-1] ^= 1
    add("adler", body(adler), False)
    add("trailing-zlib", body(zlib.compress(b"\0\0")+b"hidden"), False)
    add("invalid-color", body(zlib.compress(b"\0\0"), struct.pack(">IIBBBBB",1,1,8,1,0,0,0)), False)
    palette_bad = body(zlib.compress(b"\0\xff"), struct.pack(">IIBBBBB",1,1,8,3,0,0,0))
    add("missing-palette", palette_bad, False)
    add("palette-index", rewrite(palette_bad,lambda c: c[:1]+[(b"PLTE",b"\0\0\0")]+c[1:]), False)
    for depth in (1, 2, 4):
        bad = body(zlib.compress(b"\0\x80"), struct.pack(">IIBBBBB",1,1,depth,3,0,0,0))
        add(f"packed-index-{depth}", rewrite(bad, lambda c:c[:1]+[(b"PLTE",b"\0\0\0")]+c[1:]), False)
    for k, value in ((b"gAMA", b"\0"), (b"sRGB", b"\x04"), (b"cHRM", b"")):
        add("bad-"+k.decode(), rewrite(good,lambda c,k=k,value=value: c[:1]+[(k,value)]+[x for x in c[1:] if x[0]!=k]), False)
    add("extra-private", rewrite(good, lambda c:c[:1]+[
        (b"iTXt",b"Comment\0\0\0\0\0private-canary"),
        (b"eXIf",b"II*\0\x08\0\0\0\0\0\0\0\0\0private-canary"),
        (b"iCCP",b"fixture\0\0"+zlib.compress(b"private-canary"))]+c[1:]), True)
    return result


def prepare(project):
    data = cases()
    (project / "png_cases.json").write_text(json.dumps(data))
    return data


def benchmark_cases():
    output = []
    for name, color, depth in (("rgba8", 6, 8), ("rgba16", 6, 16), ("palette8", 3, 8), ("palette1", 3, 1)):
        if color == 6:
            pixel = b"\x00\x80\xff\xff" if depth == 8 else b"\0\0\x80\0\xff\xff\xff\xff"
            row = pixel * 1280
        else:
            row = bytes(range(16)) * 80 if depth == 8 else b"\xaa" * 160
        raw = (b"\0" + row) * 720
        image = SIGNATURE + chunk(b"IHDR", struct.pack(">IIBBBBB", 1280, 720, depth, color, 0, 0, 0))
        if color == 3:
            image += chunk(b"PLTE", bytes(range(48)) if depth == 8 else b"\0\0\0\xff\xff\xff")
        image += chunk(b"tEXt", b"Comment\0private-canary") + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")
        output.append(dict(name=name, data=base64.b64encode(image).decode(), decoded_bytes=len(raw)))
    return output


def verify(project, data):
    from PIL import Image
    output = json.loads((project / "png_results.json").read_text())
    assert len(output) == len(data)
    valid = 0
    for source, result in zip(data, output):
        assert result["ok"] == source["accept"], source["name"]
        if not result["ok"]:
            assert "data" not in result, source["name"]
            continue
        raw = base64.b64decode(source["data"])
        clean = base64.b64decode(result["data"])
        if source["name"] == "extra-private":
            assert result["color_profile_removed"]
        assert b"private-canary" not in clean
        assert b"".join(v for k,v in chunks(raw) if k==b"IDAT") == b"".join(v for k,v in chunks(clean) if k==b"IDAT")
        # Pillow is not used by the production sanitizer.
        original = Image.open(io.BytesIO(raw)).convert("RGBA")
        sanitized = Image.open(io.BytesIO(clean)).convert("RGBA")
        assert original.size == sanitized.size and original.tobytes() == sanitized.tobytes(), source["name"]
        assert all(k in {b"IHDR",b"PLTE",b"tRNS",b"gAMA",b"cHRM",b"sRGB",b"IDAT",b"IEND"} for k,v in chunks(clean))
        valid += 1
    print(f"PASS PNG: {valid} independent pixel comparisons and {len(data)-valid} negative cases")
