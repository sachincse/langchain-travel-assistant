"""Turn README.md into Travel_Assistant_Lesson.pdf, with the diagrams drawn.

Needs Google Chrome and an internet connection (the diagram library is loaded from a CDN).
"""
import html
import re
from pathlib import Path

import markdown
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/sachincse/langchain-travel-assistant/blob/main/"
MERMAID = "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"

CSS = """
@page { size: A4; margin: 17mm 16mm 18mm; }
body { font: 10.5pt/1.5 'Segoe UI', Arial, sans-serif; color: #1f2933; margin: 0; }
h1 { font-size: 23pt; line-height: 1.2; color: #12355b; margin: 0 0 8pt; }
h2 { font-size: 15.5pt; color: #12355b; margin: 20pt 0 6pt; padding-top: 8pt; border-top: 1.5pt solid #d5dee8; }
h3 { font-size: 12.5pt; color: #0f6e74; margin: 14pt 0 4pt; }
h1, h2, h3, summary, p:has(+ pre), p:has(+ ul), p:has(+ table), p:has(+ .diagram), p:has(+ details) { break-after: avoid; }
hr { display: none; }
p, li { orphans: 3; widows: 3; }
a { color: #0b61a4; text-decoration: none; }
table { border-collapse: collapse; width: 100%; margin: 8pt 0 10pt; font-size: 9.5pt; }
th { background: #12355b; color: #fff; text-align: left; }
th, td { border: .6pt solid #c9d3de; padding: 4pt 7pt; vertical-align: top; }
tr:nth-child(even) td { background: #f5f8fb; }
table, blockquote, ul, .diagram { break-inside: avoid; }
code { font-family: Consolas, monospace; font-size: 9pt; background: #eef2f6; padding: .5pt 3pt; border-radius: 2pt; }
pre { background: #f5f7fa; border: .6pt solid #d5dee8; border-left: 3pt solid #0f6e74; border-radius: 3pt;
      padding: 7pt 9pt; white-space: pre-wrap; break-inside: avoid; line-height: 1.4; }
pre code { background: none; padding: 0; font-size: 8.4pt; }
blockquote { margin: 8pt 0; padding: 5pt 11pt; background: #fff6e0; border-left: 3pt solid #e0a100; }
blockquote p { margin: 0; }
.diagram { text-align: center; margin: 10pt 0; }
.diagram svg { max-width: 100% !important; max-height: 118mm; height: auto; }
details { margin: 4pt 0 10pt 10pt; }
summary { font-weight: 600; color: #0f6e74; list-style: none; }
"""


def to_html(text: str) -> str:
    diagrams = []

    def keep(match):
        diagrams.append(match.group(1))
        return f"\n\nDIAGRAM{len(diagrams) - 1}END\n\n"

    text = re.sub(r"```mermaid\n(.*?)```", keep, text, flags=re.S)
    text = text.replace("<details>", '<details open markdown="1">')
    text = re.sub(r"\]\((?!https?:|#)([^)]+)\)", rf"]({REPO}\1)", text)  # local links -> GitHub
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "md_in_html", "sane_lists"])
    for i, source in enumerate(diagrams):
        block = f'<div class="diagram"><div class="mermaid">{html.escape(source)}</div></div>'
        body = body.replace(f"<p>DIAGRAM{i}END</p>", block)
    return f"<!doctype html><meta charset='utf-8'><title>Travel Assistant Lesson</title><style>{CSS}</style>{body}"


def main() -> None:
    lesson = (ROOT / "README.md").read_text(encoding="utf-8").split("## For developers")[0].rstrip().rstrip("-")
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 760, "height": 1000})
        page.set_content(to_html(lesson))
        page.add_script_tag(url=MERMAID)
        page.evaluate("""async () => {
            mermaid.initialize({startOnLoad: false, theme: 'base', themeVariables: {
                fontFamily: 'Segoe UI, Arial', fontSize: '15px', primaryColor: '#e3eef8', primaryBorderColor: '#12355b',
                primaryTextColor: '#1f2933', lineColor: '#4a6078', secondaryColor: '#fff6e0', tertiaryColor: '#f3f8f8'}});
            await mermaid.run({querySelector: '.mermaid'});
        }""")
        drawn = page.locator(".diagram svg").count()
        expected = page.locator(".diagram").count()
        assert drawn == expected, f"only {drawn} of {expected} diagrams were drawn"
        page.pdf(path=str(ROOT / "Travel_Assistant_Lesson.pdf"), prefer_css_page_size=True, print_background=True,
                 display_header_footer=True, header_template="<span></span>",
                 footer_template="<div style='font:8px Segoe UI;color:#7b8794;width:100%;text-align:center'>"
                                 "Conversational Travel Assistant with LangChain &nbsp;|&nbsp; "
                                 "<span class='pageNumber'></span> / <span class='totalPages'></span></div>")
        browser.close()
    print(f"Built Travel_Assistant_Lesson.pdf with {drawn} diagrams")


if __name__ == "__main__":
    main()
