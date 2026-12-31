# Yaovon SEO & GEO Toolkit

**[Open the free browser checker](https://shizijieadi-a11y.github.io/yaovon-seo-geo-toolkit/)** · [Download the standalone HTML](https://github.com/shizijieadi-a11y/yaovon-seo-geo-toolkit/raw/refs/heads/main/docs/index.html)

Choose English, 简体中文 or 繁體中文. Try the example, select a saved UTF-8 HTML page or paste its source. The checker reads up to 3 MB locally and exports a plain-text report. It does not fetch URLs or send your page to a server. For offline use, open the downloaded HTML file in your browser. Review reports for sensitive text before sharing.

For batch checks, the Python version below needs **Python 3.10+** and no packages. Both versions check the same ten areas. Browser parsing and text matching can differ. Use the CLI with --url to check against a specific expected URL.

## Try a 30-second example

Download the ZIP from GitHub, extract it and open a terminal in the folder containing `audit.py`. On Windows, use `py` or `python` if `python3` is unavailable.

```sh
python3 audit.py example.html --url https://example.org/en/ct-50/
```

The fictional carton sealer page has a title, a specification and a quote request. Only one item should say **review**.

```text
review robots_meta      Confirm that restrictions on indexing or snippets are intentional.
```

Open the example and find `<meta name="robots" content="noindex">`. Keep this on a private test page if needed. For a page intended for search, remove the restriction from a copy and rerun the check. Never rely on noindex to protect confidential content.

## Check your own HTML

Save the page source as a UTF-8 file. Supply the expected, final URL if the page should be self-canonical. The tool does not fetch that URL.

```sh
python3 audit.py product.html --url https://example.org/product/ --json > report.json
python3 audit.py product.html --strict
python3 -m unittest
```

Use `--strict` only when any review item should stop a build. The exit code is 1 for a review in strict mode, 2 for an input error and 0 for an ordinary completed check. JSON evidence may contain your copy or URLs. Review it before sharing.

| Check | What to review |
|---|---|
| Title, H1, description | Is there one nonempty value for each? Does it name the actual product? |
| Language, canonical, hreflang | Check the declared language, absolute URLs, duplicate language codes and self references. Single-language pages may need no alternates. |
| Robots meta | Look for restrictions in robots, Googlebot and Bingbot tags. A snippet restriction alone does not prevent indexing. |
| JSON-LD | Checks syntax and top-level shape only. Missing markup may be intentional. |
| Specification and inquiry cues | Looks for selected units and English or Chinese contact phrases. Verify the actual numbers and test the form yourself. |

**Limitations.** This checks saved source, including text that CSS may hide. It does not render JavaScript, validate schema types, follow translations, examine HTTP headers or robots.txt, or measure rankings and AI citations. The two buyer checks are heuristics. A page can pass both and still be unhelpful.

[Read the worked example](https://github.com/shizijieadi-a11y/yaovon-for-exporters) · [Explore Yaovon’s website diagnostics](https://www.yaovon.com/tour/en/website-seo-geo/?utm_source=github&utm_medium=referral&utm_campaign=toolkit)

**中文使用说明**　把产品页源代码保存为 UTF-8 的 HTML 文件，再运行上面的命令。示例里故意留了一条禁止收录的指令。工具只读本地文件，不上传内容。出现 review 时请结合页面用途判断。
