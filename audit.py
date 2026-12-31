"""Offline product page checks. Python 3.10+, standard library only."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urlsplit


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.text = []
        self.blocks = {"title": [], "h1": [], "script": []}
        self.active = None
        self.skip = None

    def handle_starttag(self, tag, attrs):
        if self.skip:
            return
        a = {k: v or "" for k, v in attrs}
        self.tags.append((tag, a))
        if tag in ("style", "template", "noscript") or (
            tag == "script" and a.get("type", "").lower() != "application/ld+json"
        ):
            self.skip = tag
        elif tag in self.blocks:
            self.active = tag
            self.blocks[tag].append("")

    def handle_endtag(self, tag):
        if tag == self.skip:
            self.skip = None
        if tag == self.active:
            self.active = None

    def handle_data(self, data):
        if self.skip:
            return
        if self.active:
            self.blocks[self.active][-1] += data
        if self.active not in ("script", "title"):
            self.text.append(data)


def absolute(url):
    try:
        parts = urlsplit(url)
        return parts.scheme in ("http", "https") and bool(parts.hostname) and not parts.fragment
    except ValueError:
        return False


def audit(html, url=None):
    p = Page()
    p.feed(html)
    p.close()
    results = {}

    def check(name, ok, action, evidence):
        results[name] = dict(status="ok" if ok else "review", evidence=evidence,
                             action="" if ok else action)

    def values(tag, key, **match):
        return [a.get(key, "").strip() for t, a in p.tags if t == tag
                and all(a.get(k, "").lower() == v for k, v in match.items())]

    for key in ("title", "h1", "description"):
        items = (values("meta", "content", name=key) if key == "description"
                 else [x.strip() for x in p.blocks[key]])
        check(key, len(items) == 1 and items[0],
              "Check for one descriptive, non-empty " + key + ".", items)
    lang = values("html", "lang")
    check("language", any(lang), "Declare the page language on html.", lang)
    links = [a for t, a in p.tags if t == "link"]
    canonical = [a.get("href", "") for a in links if "canonical" in a.get("rel", "").lower().split()]
    check("canonical", len(canonical) == 1 and absolute(canonical[0])
          and (not url or canonical[0] == url),
          "Check whether this page should have its own absolute canonical URL.", canonical)
    alternates = [(a.get("hreflang", "").lower(), a.get("href", "")) for a in links
                  if "alternate" in a.get("rel", "").lower().split() and "hreflang" in a]
    check("hreflang", bool(alternates) and len(dict(alternates)) == len(alternates)
          and all(k and absolute(v) for k, v in alternates)
          and (not url or url in dict(alternates).values()),
          "For translations, check unique language codes, self links and return links. Skip for a single language.", alternates)
    directives = [v for bot in ("robots", "googlebot", "bingbot")
                  for v in values("meta", "content", name=bot)]
    check("robots_meta", not re.search(r"\b(noindex|none|nosnippet)\b", " ".join(directives), re.I),
          "Confirm that restrictions on indexing or snippets are intentional.", directives)
    blocks = p.blocks["script"]
    invalid = []
    for i, block in enumerate(blocks, 1):
        try:
            if not isinstance(json.loads(block), (dict, list)):
                invalid.append(i)
        except (ValueError, RecursionError):
            invalid.append(i)
    check("json_ld", bool(blocks) and not invalid,
          "Review missing or malformed JSON-LD. Add only accurate, relevant data.",
          {"blocks": len(blocks), "invalid": invalid})
    text = " ".join(p.text)
    for name, pattern, action in [
        ("specification", r"\d\s*(?:mm|cm|kg|bar|kW|V|毫米|公釐|公斤)(?![a-z])",
         "Can a buyer check fit? Add a verified dimension or operating range if relevant."),
        ("inquiry", r"\b(?:quote|rfq|contact|inquiry|enquiry)\b|询价|询盘|詢價|聯絡|联系",
         "Check that a buyer knows how to request a quote and what details to send.")
    ]:
        found = re.search(pattern, text, re.I)
        check(name, bool(found), action, found.group() if found else None)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--url", help="Expected public URL for canonical and self-link checks")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true", help="Exit 1 for any review item")
    args = parser.parse_args()
    if args.url and not absolute(args.url):
        parser.error("--url expects an absolute HTTP(S) URL without a fragment")
    try:
        report = audit(args.file.read_text(encoding="utf-8-sig"), args.url)
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for key, item in report.items():
            print(f"{item['status']:6} {key:16} {item['action']}")
    return int(args.strict and any(x["status"] == "review" for x in report.values()))


if __name__ == "__main__":
    raise SystemExit(main())
