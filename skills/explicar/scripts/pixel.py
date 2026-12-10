#!/usr/bin/env python3
"""Turn a 16x16 bitmap into an SVG <symbol> for the page's pixel icons.

Usage: python3 -I pixel.py <name> < bitmap.txt
The bitmap has 16 lines of 16 characters; 'X' is a filled cell, '.' is empty.
Draw with a one-cell stroke and clipped corners to match the existing icons.
"""
import sys


def symbol(name, art):
    rows = [r for r in art.strip("\n").split("\n")]
    if len(rows) != 16 or any(len(r) != 16 for r in rows):
        sys.exit("the bitmap must be 16 lines of 16 characters")
    d = []
    for y, row in enumerate(rows):
        x = 0
        while x < 16:
            if row[x] == "X":
                s = x
                while x < 16 and row[x] == "X":
                    x += 1
                d.append(f"M{s} {y}h{x - s}v1h-{x - s}z")
            else:
                x += 1
    return f'<symbol id="px-{name}" viewBox="0 0 16 16"><path fill="currentColor" d="{"".join(d)}"/></symbol>'


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(symbol(sys.argv[1], sys.stdin.read()))
