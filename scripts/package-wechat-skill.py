#!/usr/bin/env python3
"""Package the portable WeChat skill; exclude caches and generated articles."""
import argparse
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source = Path(__file__).resolve().parents[1] / "skills" / "wechat-article-extraction"
    files = [source / "SKILL.md", source / "scripts" / "extract_wechat.py",
             source / "references" / "chatgpt.md"]
    for path in files:
        if not path.is_file():
            parser.error(f"Missing skill resource: {path.name}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(args.output, "w", ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, str(Path(source.name) / path.relative_to(source)))
    with ZipFile(args.output) as archive:
        if archive.testzip() is not None or len(archive.namelist()) != len(files):
            raise SystemExit("ZIP verification failed")
    print(args.output)


if __name__ == "__main__":
    main()
