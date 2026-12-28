"""Pack the built site into one HTML file that opens by double-click (needs beautifulsoup4).

Run after a build (Jekyll or scripts/build_local.py). Output: preview/site-preview.html
"""
import base64
import mimetypes
import re
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_site"
ROUTES = ["/", "/research/", "/publications/", "/software/", "/cv/"]
load = lambda route: BeautifulSoup((SITE / route.strip("/") / "index.html").read_text(encoding="utf-8"), "html.parser")


def data_uri(path):
    kind = "font/woff2" if path.suffix == ".woff2" else mimetypes.guess_type(path)[0]
    return f"data:{kind};base64," + base64.b64encode(path.read_bytes()).decode()


soup = load("/cv/")  # an inner page, so the header includes the wordmark
for tag in soup.head.select('link, script, meta[property^="og:"], meta[name^="twitter:"], meta[name="google-site-verification"]'):
    tag.decompose()
soup.head.append(soup.new_tag("meta", attrs={"name": "robots", "content": "noindex,nofollow"}))
css = (SITE / "assets/css/site.css").read_text(encoding="utf-8")
css = re.sub(r'url\("\.\./([^"]+)"\)', lambda m: f'url("{data_uri(SITE / "assets" / m[1])}")', css)
style = soup.new_tag("style")
style.string = css
soup.head.append(style)

soup.main.clear()
for route in ROUTES:
    page = load(route)
    panel = soup.new_tag("div", attrs={"data-route": route, "data-title": page.title.string})
    if route != "/":
        panel["hidden"] = ""
    for node in list(page.main.contents):
        panel.append(node.extract())
    soup.main.append(panel)

for image in soup.select("img"):
    image["src"] = data_uri(SITE / image["src"].lstrip("/"))
for image in soup.select("svg image"):
    image["href"] = data_uri(SITE / image["href"].lstrip("/"))
for link in soup.select("a[href]"):
    href = link["href"]
    if href.startswith("/files/"):
        link["download"] = Path(href).name
        link["href"] = data_uri(SITE / href.lstrip("/"))
    elif href.startswith("/"):
        link["href"] = "#" + href

router = """
(() => {
  const panels = [...document.querySelectorAll('[data-route]')];
  const route = () => {
    const match = location.hash.match(/^#(\\/[^?#]*)(?:\\?([^#]*))?(?:#(.*))?$/);
    if (!match && location.hash) return;
    const [, path, query, anchor] = match || [null, '/'];
    const panel = panels.find((item) => item.dataset.route === path) || panels[0];
    panels.forEach((item) => { item.hidden = item !== panel; });
    document.title = panel.dataset.title + ' (preview)';
    document.querySelector('.wordmark').hidden = path === '/';
    document.querySelectorAll('.site-header li a').forEach((link) => {
      if (link.getAttribute('href') === '#' + path) link.setAttribute('aria-current', 'page');
      else link.removeAttribute('aria-current');
    });
    scrollTo(0, 0);
    const topic = new URLSearchParams(query || '').get('topic');
    if (topic) {
      [...document.querySelectorAll('[data-filter="topic"]')].find((button) => button.dataset.value === topic)?.click();
      document.getElementById('all').scrollIntoView();
    }
    if (anchor) document.getElementById(anchor)?.scrollIntoView();
  };
  addEventListener('hashchange', route);
  route();
})();
"""
script = soup.new_tag("script")
script.string = (SITE / "assets/js/site.js").read_text(encoding="utf-8") + router
soup.body.append(script)

ids = [tag["id"] for tag in soup.select("[id]")]
assert len(ids) == len(set(ids)), "duplicate ids: " + str({i for i in ids if ids.count(i) > 1})
out = ROOT / "preview/site-preview.html"
out.write_text("<!doctype html>\n" + str(soup.html), encoding="utf-8", newline="\n")
print(out.relative_to(ROOT), out.stat().st_size // 1024, "KB")
