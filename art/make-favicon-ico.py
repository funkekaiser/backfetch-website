"""Packs PNG files into one .ico file: make-favicon-ico.py out.ico 16.png 32.png 48.png"""
import struct
import sys

out, *files = sys.argv[1:]
images = [open(name, "rb").read() for name in files]
start = 6 + 16 * len(images)
entries = b""
for data in images:
    width, height = struct.unpack(">II", data[16:24])
    entries += struct.pack("<BBBBHHII", width, height, 0, 0, 1, 32, len(data), start)
    start += len(data)
with open(out, "wb") as ico:
    ico.write(struct.pack("<HHH", 0, 1, len(images)) + entries + b"".join(images))
