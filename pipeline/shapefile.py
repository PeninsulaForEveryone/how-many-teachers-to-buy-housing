"""Minimal polygon shapefile reader (standard library only)."""
import struct
import zipfile


def projection(path):
    with zipfile.ZipFile(path) as z:
        return z.read(next(n for n in z.namelist() if n.endswith(".prj"))).decode()


def read(path, digits=4):
    """Yield (attributes, rings) per record; rings are lists of [x, y], rounded unless digits is None."""
    with zipfile.ZipFile(path) as z:
        shp = z.read(next(n for n in z.namelist() if n.endswith(".shp")))
        dbf = z.read(next(n for n in z.namelist() if n.endswith(".dbf")))
    yield from zip(_dbf(dbf), _shp(shp, digits), strict=True)


def _dbf(b):
    n, head, size = struct.unpack_from("<IHH", b, 4)
    fields, p = [], 32
    while b[p] != 0x0D:
        fields.append((b[p:p + 11].split(b"\0")[0].decode(), b[p + 16]))
        p += 32
    for i in range(n):
        p, row = head + i * size + 1, {}
        for name, length in fields:
            row[name] = b[p:p + length].decode("utf-8", "replace").strip("\0 ")
            p += length
        yield row


def _shp(b, digits):
    p = 100
    while p < len(b):
        length = struct.unpack_from(">I", b, p + 4)[0] * 2
        p += 8
        kind = struct.unpack_from("<I", b, p)[0]
        if kind == 0:     # no geometry
            yield []
            p += length
            continue
        if kind not in (5, 15, 25):     # polygon, with or without Z and M
            raise ValueError(f"unexpected shape type {kind}")
        parts, points = struct.unpack_from("<II", b, p + 36)
        starts = [*struct.unpack_from(f"<{parts}I", b, p + 44), points]
        xy = struct.unpack_from(f"<{points * 2}d", b, p + 44 + 4 * parts)
        yield [[[v if digits is None else round(v, digits) for v in xy[2 * i:2 * i + 2]] for i in range(s, e)]
               for s, e in zip(starts, starts[1:])]
        p += length
