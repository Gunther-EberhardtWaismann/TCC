CHUNK = 500


def chunks(items, size=CHUNK):
    items = list(items)
    for start in range(0, len(items), size):
        yield items[start:start + size]


def sorted_blocks(codes, size=CHUNK):
    yield from chunks(sorted({c for c in codes if c}), size)


def marks(values):
    return ",".join("?" * len(values))
