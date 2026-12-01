#!/usr/bin/env python3
"""把 yulu/*.txt 里的语录打包进 index.html 的 #yulu-corpus 数据块，并生成 yulu/manifest.json。

用法（在 start/ 目录下）：

    python3 tools/build-yulu-corpus.py

改完语录后跑一次即可；联网打开页面时也会自动读取 yulu/ 目录里的最新文本，
所以这份内嵌快照主要是为了保证离线（file:// 或没网时）也能正常显示语录。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
YULU_DIR = ROOT / "yulu"
HTML_FILE = ROOT / "index.html"
TAG = '<script type="application/json" id="yulu-corpus">'


def collect() -> list[dict[str, str]]:
    if not YULU_DIR.is_dir():
        sys.exit(f"找不到语录目录：{YULU_DIR}")
    files = sorted(path for path in YULU_DIR.glob("*.txt") if path.is_file())
    if not files:
        sys.exit(f"{YULU_DIR} 里没有 .txt 文件")
    corpus = []
    for path in files:
        text = path.read_text(encoding="utf-8").replace("\r\n", "\n").lstrip("\ufeff")
        corpus.append({"name": path.name, "text": text})
    return corpus


def main() -> None:
    corpus = collect()
    payload = json.dumps({"files": corpus}, ensure_ascii=False, separators=(",", ":"))
    # 避免正文里出现 </script> 时提前结束脚本块
    payload = payload.replace("</", "<\\/")

    html = HTML_FILE.read_text(encoding="utf-8")
    start = html.find(TAG)
    if start == -1:
        sys.exit(f"{HTML_FILE.name} 里找不到 {TAG} 数据块")
    body_start = start + len(TAG)
    body_end = html.find("</script>", body_start)
    if body_end == -1:
        sys.exit("index.html 的 #yulu-corpus 数据块没有闭合")
    html = html[:body_start] + payload + html[body_end:]
    HTML_FILE.write_text(html, encoding="utf-8")

    manifest = {
        "note": "本文件由 tools/build-yulu-corpus.py 生成；页面联网时会按这里的文件名读取语录。",
        "files": [item["name"] for item in corpus],
    }
    (YULU_DIR / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    total = sum(len(item["text"]) for item in corpus)
    print(f"已打包 {len(corpus)} 个语录文件（{total} 字符）")
    for item in corpus:
        print(f"  - yulu/{item['name']}")


if __name__ == "__main__":
    main()
