"""Makes index.html from PRIVACY.md, so that the two never differ: python3 build.py"""
import html
import pathlib
import re

HERE = pathlib.Path(__file__).parent
HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Privacy Policy - ExamPrep-ET (YomTech)</title>
  <meta name="description" content="Privacy policy for ExamPrep-ET by YomTech Solutions on Android, on the web and on Windows." />
  <style>
    :root { color-scheme: light dark; --page: #F4F7FA; --card: #FFFFFF; --text: #22303C; --quiet: #556575;
            --title: #0F446F; --line: #D5DEE6; --link: #13588F; }
    @media (prefers-color-scheme: dark) {
      :root { --page: #0E161D; --card: #16212B; --text: #DCE5EC; --quiet: #9DB0BF;
              --title: #9CCBF0; --line: #2B3B48; --link: #8EC4EF; }
    }
    * { box-sizing: border-box; }
    body { margin: 0; font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
           line-height: 1.6; color: var(--text); background: var(--page); }
    header { background: linear-gradient(#0F446F, #1A669F); color: #FFFFFF; }
    header div { max-width: 760px; margin: 0 auto; padding: 32px 20px 28px; }
    h1 { font-size: 1.7rem; line-height: 1.25; margin: 0 0 0.5rem; }
    header p { margin: 0; color: rgba(255, 255, 255, 0.86); }
    main { max-width: 760px; margin: 0 auto; padding: 20px 20px 56px; }
    section { background: var(--card); border: 1px solid var(--line); border-radius: 14px;
              padding: 18px 20px; margin-bottom: 14px; }
    h2 { font-size: 1.15rem; margin: 0 0 0.5rem; color: var(--title); }
    p { margin: 0.6rem 0; }
    ul { margin: 0.4rem 0; padding-left: 1.25rem; }
    li { margin: 0.35rem 0; }
    table { border-collapse: collapse; width: 100%; margin: 0.6rem 0; }
    th, td { border-bottom: 1px solid var(--line); padding: 10px 12px 10px 0; text-align: left; vertical-align: top; }
    a { color: var(--link); overflow-wrap: anywhere; }
    code { font-size: 0.92em; }
  </style>
</head>
<body>
"""


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"`(.+?)`", r"<code>\1</code>", text)
    text = re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', text)
    return re.sub(r'(?<!["\w>])(https://\S+)', r'<a href="\1">\1</a>', text)


def block(text):
    rows = text.split("\n")
    if rows[0].startswith("- "):
        return ["<ul>", *(f"  <li>{inline(row[2:])}</li>" for row in rows), "</ul>"]
    if rows[0].startswith("|"):
        cells = [[inline(cell.strip()) for cell in row.strip("|").split("|")] for row in rows if not row.startswith("|---")]
        line = lambda tag, row: "  <tr>" + "".join(f"<{tag}>{cell}</{tag}>" for cell in row) + "</tr>"
        return ["<table>", line("th", cells[0]), *(line("td", row) for row in cells[1:]), "</table>"]
    return ["<p>" + "<br />\n".join(inline(row.strip()) for row in rows) + "</p>"]


def page(source):
    top, *parts = re.split(r"^## ", source.strip(), flags=re.M)
    title, *intro = [text for text in top.strip().split("\n\n")]
    out = ["<header><div>", f"<h1>{inline(title[2:])}</h1>", *(line for text in intro for line in block(text)), "</div></header>", "<main>"]
    for part in parts:
        name, *texts = [text for text in part.strip().split("\n\n")]
        out += ["<section>", f"<h2>{inline(name)}</h2>", *(line for text in texts for line in block(text)), "</section>"]
    return HEAD + "\n".join([*out, "</main>", "</body>", "</html>", ""])


(HERE / "index.html").write_text(page((HERE / "PRIVACY.md").read_text()))
