#!/usr/bin/env python3
"""生成“单文件分发版” index.html（放在 start/ 的上一级）。

    cd start
    python3 tools/build-standalone.py

和 start/index.html 的区别：
  * 语录用页面内嵌的快照，运行时不访问 ./yulu/（否则单文件部署会 404）；
  * 没有 service worker（没有 sw.js），不注册；
  * 没有 manifest.webmanifest 和 png 图标，改用内联 SVG favicon。

词库、真题、五十音表、图片、歌词全部照旧内嵌，所以生成出来的就是一个纯 index.html。
"""
from __future__ import annotations

import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent       # start/
SOURCE = ROOT / "index.html"                        # start/index.html
TARGET = ROOT.parent / "index.html"                 # 与 start/ 同级

HEAD_LINKS = """<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png">
<link rel="icon" type="image/png" sizes="192x192" href="icon-192.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">"""

SW_BLOCK = """<script>
if ("serviceWorker" in navigator && /^https?:$/.test(window.location.protocol)) {
  window.addEventListener("load", function () {
    navigator.serviceWorker.register("./sw.js").catch(function () {});
  });
}
</script>"""

FAVICON_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'>"
    "<rect width='64' height='64' rx='14' fill='#b83b2f'/>"
    "<text x='32' y='46' font-size='40' text-anchor='middle' fill='#fffdf8' "
    "font-family='serif'>言</text></svg>"
)

BANNER = "<!-- 单文件分发版：整个应用只依赖本文件。语录为打包时的快照，图标为内联 SVG，不含 Service Worker。 -->"


def cut(text: str, start_marker: str, end_marker: str, replacement: str, label: str) -> str:
    start = text.find(start_marker)
    if start == -1:
        sys.exit(f"找不到「{label}」的起点")
    end = text.find(end_marker, start)
    if end == -1:
        sys.exit(f"找不到「{label}」的终点")
    return text[:start] + replacement + text[end + len(end_marker):]


def main() -> None:
    html = SOURCE.read_text(encoding="utf-8")
    before = len(html)

    if HEAD_LINKS not in html:
        sys.exit("master 文件的 <head> 里没有找到 manifest / 图标引用，可能是结构变了")
    favicon = f'<link rel="icon" href="data:image/svg+xml,{quote(FAVICON_SVG, safe="")}">'
    html = html.replace(HEAD_LINKS, favicon, 1)

    html = cut(
        html,
        "  /* 联网时读取 ./yulu/ 里的最新文本",
        "  K.refreshYulu();",
        "  /* 单文件版：语录只使用内嵌快照，运行时不读取外部目录。 */",
        "yulu 在线刷新",
    )

    if SW_BLOCK not in html:
        sys.exit("master 文件里没有找到 Service Worker 注册块")
    html = html.replace(SW_BLOCK, "<script>\n/* 单文件版：没有配套 Service Worker，跳过注册。 */\n</script>", 1)

    module_note = (
        "/* 言の葉 · 共享模块：计时器 / 个人记录 / yulu 语录\n"
        "   语录用本文件内嵌的快照；单文件版不读取外部目录。 */"
    )
    old_note = (
        "/* 言の葉 · 共享模块：计时器 / 个人记录 / yulu 语录\n"
        "   语录来自 ./yulu/*.txt：页面内嵌了一份快照，联网时还会尝试读取目录里的最新文本。 */"
    )
    if old_note not in html:
        sys.exit("找不到共享模块的头部注释")
    html = html.replace(old_note, module_note, 1)

    # 单文件版里不存在 yulu 目录，把空语料的兜底文案改中性
    empty_note = "还没有可用的语录，把 txt 放进 yulu/ 目录即可。"
    if empty_note in html:
        html = html.replace(empty_note, "本文件没有内置语录。", 1)
    html = html.replace(">yulu 目录为空<", ">没有可用语录<", 1)

    html = html.replace("<head>\n", "<head>\n" + BANNER + "\n", 1)

    leftovers = [
        "manifest.webmanifest",
        "favicon-32.png",
        "icon-192.png",
        "icon-512.png",
        "apple-touch-icon",
        "/sw.js",
        "./yulu/",
    ]
    found = [item for item in leftovers if item in html]
    if found:
        sys.exit("还残留外部引用：" + "、".join(found))

    TARGET.write_text(html, encoding="utf-8")
    print(f"已生成 {TARGET}")
    print(f"  {len(html.encode('utf-8')) / 1024 / 1024:.2f} MB（源码 {before / 1024 / 1024:.2f} MB 字符）")
    print("  外部依赖：无（图标内联，语录内嵌，无 Service Worker）")


if __name__ == "__main__":
    main()
