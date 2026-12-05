#!/usr/bin/env python3
"""Replace named records in a card-data.json release asset, byte for byte.

Usage:
    swap_records.py PINNED_CARD_DATA RECORDS_JSON OUTPUT

RECORDS_JSON maps card-data keys to full replacement records. Every byte of
PINNED_CARD_DATA outside the replaced record values is copied unchanged; each
replacement is written in the release asset's own formatting (compact
separators, UTF-8 without ASCII escaping, key order as given). The script
refuses to run unless re-serializing each record it is about to replace
reproduces that record's original bytes, which proves the formatting matches.
"""

import hashlib
import json
import sys
from json.decoder import scanstring

WHITESPACE = " \t\n\r"


def dump(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False)


def skip_ws(text, pos):
    while text[pos] in WHITESPACE:
        pos += 1
    return pos


def top_level_spans(text):
    """Yield (key, value_start, value_end) for each member of the top object."""
    decoder = json.JSONDecoder()
    pos = skip_ws(text, 0)
    if text[pos] != "{":
        raise SystemExit("card data is not a JSON object")
    pos = skip_ws(text, pos + 1)
    if text[pos] == "}":
        return
    while True:
        if text[pos] != '"':
            raise SystemExit(f"expected a key at offset {pos}")
        key, pos = scanstring(text, pos + 1)
        pos = skip_ws(text, pos)
        if text[pos] != ":":
            raise SystemExit(f"expected ':' at offset {pos}")
        start = skip_ws(text, pos + 1)
        _, end = decoder.raw_decode(text, start)
        yield key, start, end
        pos = skip_ws(text, end)
        if text[pos] == "}":
            return
        if text[pos] != ",":
            raise SystemExit(f"expected ',' at offset {pos}")
        pos = skip_ws(text, pos + 1)


def main(argv):
    if len(argv) != 4:
        raise SystemExit(__doc__)
    pinned_path, records_path, output_path = argv[1:]
    with open(pinned_path, encoding="utf-8", newline="") as handle:
        text = handle.read()
    with open(records_path, encoding="utf-8") as handle:
        records = json.load(handle)

    spans = {}
    for key, start, end in top_level_spans(text):
        if key in records:
            if key in spans:
                raise SystemExit(f"duplicate key in card data: {key}")
            spans[key] = (start, end)
    missing = sorted(set(records) - set(spans))
    if missing:
        raise SystemExit(f"keys not in card data: {missing}")

    pieces = []
    cursor = 0
    for key, (start, end) in sorted(spans.items(), key=lambda item: item[1]):
        original = text[start:end]
        if dump(json.loads(original)) != original:
            raise SystemExit(f"cannot reproduce the release formatting of {key}")
        pieces.append(text[cursor:start])
        pieces.append(dump(records[key]))
        cursor = end
    pieces.append(text[cursor:])
    data = "".join(pieces).encode("utf-8")

    with open(output_path, "wb") as handle:
        handle.write(data)
    print(f"replaced {len(spans)} records: {', '.join(sorted(spans))}")
    print(f"sha256 {hashlib.sha256(data).hexdigest()}  {output_path}")


if __name__ == "__main__":
    main(sys.argv)
