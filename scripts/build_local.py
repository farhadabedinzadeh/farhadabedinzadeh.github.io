"""Render the site into _site/ without Ruby, for local review only.

GitHub Pages builds the real site with Jekyll. This covers just the Liquid features the
pages use, so run `bundle exec jekyll build --safe` as the final check before publishing.

    pip install python-liquid pyyaml
    python scripts/build_local.py
    python -m http.server 4000 --directory _site
"""
from datetime import datetime
from pathlib import Path
import re
import shutil

import yaml
from liquid import DictLoader, Environment

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_site"
read = lambda path: path.read_text(encoding="utf-8")


def jekyll_to_liquid(text):
    """Turn Jekyll's {% include file key=value %} into standard Liquid."""
    def swap(match):
        args = re.findall(r"""([\w-]+)\s*=\s*('[^']*'|"[^"]*"|[\w.-]+)""", match[2])
        # Standard Liquid binds a variable named after the file, so "paper.html" would hide `paper`.
        return "{% include 'include_" + match[1] + "'" + "".join(f", include_{k}: {v}" for k, v in args) + " %}"
    text = re.sub(r"{%\s*include\s+([\w./-]+)((?:\s+[\w-]+\s*=\s*(?:'[^']*'|\"[^\"]*\"|[\w.-]+))*)\s*%}", swap, text)
    return re.sub(r"\binclude\.(\w+)", r"include_\1", text)


def markdownify(_context, value):
    return "<p>" + re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", str(value)) + "</p>"


config = yaml.safe_load(read(ROOT / "_config.yml"))
config["data"] = {p.stem: yaml.safe_load(read(p)) for p in (ROOT / "_data").glob("*.yml")}
config["time"] = datetime.now()
used = ["paper.html", "analytics.html", "cv-rows.html", "oct-layers.svg", "fovea-rule.svg", "eye-1.svg", "eye-2.svg", "eye-3.svg", "visit-1.svg", "visit-2.svg", "visit-3.svg"]
env = Environment(loader=DictLoader({"include_" + n: jekyll_to_liquid(read(ROOT / "_includes" / n)) for n in used}))
env.filters["relative_url"] = lambda _context, v: config["baseurl"] + str(v)
env.filters["absolute_url"] = lambda _context, v: config["url"] + config["baseurl"] + str(v)
env.filters["markdownify"] = markdownify

if SITE.exists():
    shutil.rmtree(SITE)
layout = env.parse(jekyll_to_liquid(read(ROOT / "_layouts/site.html")))
for source in sorted((ROOT / "_pages").glob("*.html")):
    _, front, body = read(source).split("---\n", 2)
    page = yaml.safe_load(front)
    page["url"] = page["permalink"]
    scope = {"site": config, "page": page, "jekyll": {"environment": "development"}}
    content = env.parse(jekyll_to_liquid(body)).render(scope)
    target = SITE / page["permalink"].strip("/") / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(layout.render({"content": content, **scope}), encoding="utf-8", newline="\n")
    print(target.relative_to(ROOT))
for folder in ["assets/css", "assets/js", "assets/fonts/site", "images/optimized", "files/cv"]:
    shutil.copytree(ROOT / folder, SITE / folder, ignore=shutil.ignore_patterns("plugins", "vendor"))
for name in ["favicon-32x32.png", "apple-touch-icon.png"]:
    shutil.copy(ROOT / "images" / name, SITE / "images" / name)
