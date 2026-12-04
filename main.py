import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
DST = os.path.join(OUT_DIR, "entry.png")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    shutil.copyfile(SRC, DST)
    with open(DST, "rb") as f:
        head = f.read(8)
    if head[:4] != b"\x89PNG":
        raise SystemExit("output is not a PNG file")
    if os.path.getsize(DST) != os.path.getsize(SRC):
        raise SystemExit("output size does not match entry.png")


if __name__ == "__main__":
    main()
