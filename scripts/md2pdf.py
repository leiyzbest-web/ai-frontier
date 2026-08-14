#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""md2pdf.py — 将 AI Frontier 报告 markdown 转换为 PDF。

流程：markdown → HTML（带中文排版样式）→ 无头 Chrome/Edge 打印为 PDF。

依赖：
- Python 标准库 + `markdown` 库（已安装 3.10.x）
- 本机 Chrome 或 Edge（Windows 自带 Edge，无需额外安装）

用法：
    python md2pdf.py 报告.md [输出.pdf]

不传输出路径时，默认与 .md 同目录同名、扩展名改为 .pdf。
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile

# Windows 控制台默认 GBK，强制 UTF-8 输出，避免中文提示乱码
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

try:
    import markdown
except ImportError:
    print("错误：缺少 markdown 库。请先执行：python -m pip install markdown")
    sys.exit(1)


# ---------------------------------------------------------------------------
# CSS：面向中文报告的排版样式，配合 A4 打印
# ---------------------------------------------------------------------------
CSS = """
@page {
    size: A4;
    margin: 20mm 18mm 20mm 18mm;
}
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body {
    font-family: "Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC",
                 "Segoe UI", "WenQuanYi Micro Hei", sans-serif;
    font-size: 14px;
    line-height: 1.75;
    color: #1f2328;
    max-width: 100%;
    margin: 0;
    padding: 0;
    word-break: break-word;
}
h1 {
    font-size: 26px;
    line-height: 1.4;
    border-bottom: 3px solid #2563eb;
    padding-bottom: 10px;
    margin: 0 0 18px 0;
    color: #111827;
}
h2 {
    font-size: 20px;
    margin: 30px 0 14px 0;
    padding-left: 10px;
    border-left: 5px solid #2563eb;
    color: #1e3a8a;
}
h3 {
    font-size: 16px;
    margin: 22px 0 10px 0;
    color: #1f2937;
}
p { margin: 10px 0; }
a { color: #2563eb; text-decoration: none; word-break: break-all; }
a:hover { text-decoration: underline; }
strong { color: #111827; }
em { color: #374151; }
hr {
    border: none;
    border-top: 1px solid #e5e7eb;
    margin: 24px 0;
}
blockquote {
    margin: 16px 0;
    padding: 12px 16px;
    background: #f8fafc;
    border-left: 4px solid #94a3b8;
    color: #334155;
    border-radius: 0 6px 6px 0;
}
blockquote p { margin: 4px 0; }
ul, ol { margin: 10px 0; padding-left: 26px; }
li { margin: 5px 0; }
table {
    border-collapse: collapse;
    width: 100%;
    margin: 14px 0;
    font-size: 13px;
    page-break-inside: auto;
}
th, td {
    border: 1px solid #d1d5db;
    padding: 7px 10px;
    text-align: left;
    vertical-align: top;
}
th { background: #eff6ff; font-weight: 600; color: #1e3a8a; }
tr { page-break-inside: avoid; page-break-after: auto; }
code {
    font-family: "Cascadia Code", "Consolas", "Courier New", monospace;
    background: #f3f4f6;
    padding: 1px 5px;
    border-radius: 4px;
    font-size: 13px;
    color: #b91c1c;
}
pre {
    background: #f6f8fa;
    border: 1px solid #e5e7eb;
    border-radius: 6px;
    padding: 12px 14px;
    overflow-x: auto;
    page-break-inside: avoid;
}
pre code { background: none; padding: 0; color: #24292f; }
img { max-width: 100%; }
"""

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>{title}</title>
<style>{css}</style>
</head>
<body>
{body}
</body>
</html>
"""


def find_browser():
    """定位 Chrome / Edge 可执行文件。优先 Chrome，其次 Edge；覆盖三大平台。"""
    candidates = []
    # Windows
    candidates += [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    # macOS
    candidates += [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ]
    for path in candidates:
        if path and os.path.isfile(path):
            return path
    # Linux / 各平台 PATH 兜底
    for name in (
        "google-chrome",
        "google-chrome-stable",
        "chromium",
        "chromium-browser",
        "microsoft-edge",
        "msedge",
        "chrome",
    ):
        found = shutil.which(name)
        if found:
            return found
    return None


def convert(md_path, pdf_path):
    with open(md_path, "r", encoding="utf-8") as f:
        md_text = f.read()

    body = markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "sane_lists"],
    )

    # 标题取第一个一级标题，否则用文件名
    title = os.path.splitext(os.path.basename(md_path))[0]
    for line in md_text.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            break

    html = HTML_TEMPLATE.format(title=title, css=CSS, body=body)

    browser = find_browser()
    if not browser:
        print("错误：未找到 Chrome 或 Edge。请安装其中之一后重试。")
        return 1

    # 临时 HTML 文件
    fd, html_path = tempfile.mkstemp(suffix=".html")
    os.close(fd)
    try:
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html)

        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            "--virtual-time-budget=5000",
            f"--print-to-pdf={pdf_path}",
            "file:///" + html_path.replace("\\", "/"),
        ]
        result = subprocess.run(cmd, capture_output=True, timeout=120)
        if result.returncode != 0:
            print(f"错误：浏览器打印失败（exit {result.returncode}）")
            if result.stderr:
                # stderr 为 bytes，容错解码，避免 Windows GBK 报错
                print(result.stderr.decode("utf-8", errors="replace")[-800:])
            return 1
    finally:
        try:
            os.remove(html_path)
        except OSError:
            pass

    if os.path.isfile(pdf_path) and os.path.getsize(pdf_path) > 0:
        print(f"已生成 PDF：{pdf_path}")
        return 0
    else:
        print("错误：未生成有效的 PDF 文件。")
        return 1


def main():
    parser = argparse.ArgumentParser(description="Markdown → PDF（中文报告）")
    parser.add_argument("input", help="输入的 .md 文件路径")
    parser.add_argument("output", nargs="?", help="输出的 .pdf 路径（默认同目录同名）")
    args = parser.parse_args()

    if not os.path.isfile(args.input):
        print(f"错误：找不到输入文件 {args.input}")
        return 1

    pdf_path = args.output
    if not pdf_path:
        pdf_path = os.path.splitext(args.input)[0] + ".pdf"

    return convert(args.input, pdf_path)


if __name__ == "__main__":
    sys.exit(main())
