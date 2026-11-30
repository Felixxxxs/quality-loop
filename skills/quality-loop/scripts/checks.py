#!/usr/bin/env python3
"""checks.py · deterministic checks for the quality loop.

Usage:
  checks.py --spec spec/checks.toml --target <file|folder> [--ground-truth spec/ground-truth.md]
            --out checks.json [--md checks.md] [--component K1] [--allow-file <file> ...]
            [--render-dir <folder>] [--strict]
  checks.py extract --spec spec/checks.toml --target <file|folder> --component K1 --out scope.md
  checks.py --selftest

Python 3.11 or newer, standard library only. Check types and parameters: catalog/hard-checks.md.
Rules implemented here: a check that cannot run is `not_measured`, never `pass`; a check with
required = false that would fail is `warn`; in a cases folder (files named output-s*.md) every
sample is checked and a check fails when any sample fails.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import sys
import tempfile
import tomllib
from dataclasses import dataclass, field
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path

VERSION = "0.1.0"

PLACEHOLDER_PATTERNS = [
    r"lorem ipsum", r"\bTODO\b", r"\bTBD\b", r"\bFIXME\b", r"\bXXX+\b", r"\{\{[^}]*\}\}",
    r"\[(?:PLACEHOLDER|INSERT|TBD|TODO|NAME|DATE|PRICE|LINK)[^\]]*\]", r"<\s*(?:insert|placeholder)[^>]*>",
    r"\?\?\?", r"\[\[ASSET NEEDED[^\]]*\]\]", r"\bPLATZHALTER\b",
]

SLOP_EN = [
    r"\bdelve\b", r"\btapestry\b", r"\bin today'?s (?:fast-paced|digital|modern) world\b", r"\bunlock(?:ing)? (?:the )?(?:power|potential)\b",
    r"\belevate your\b", r"\bseamless(?:ly)?\b", r"\bgame[- ]changer\b", r"\bcutting[- ]edge\b", r"\bleverag(?:e|ing)\b",
    r"\brobust\b", r"\bholistic\b", r"\bsynerg(?:y|ies)\b", r"\blet'?s dive in\b", r"\bit'?s not (?:just )?about\b",
    r"\bnavigat(?:e|ing) the (?:complex|evolving)\b", r"\bin the realm of\b", r"\bembark on\b", r"\bstate[- ]of[- ]the[- ]art\b",
    r"\bbest[- ]in[- ]class\b", r"\bnext[- ]level\b", r"\brevolutioniz\w+\b", r"\bempower(?:ing)?\b", r"\bthe future of\b",
    r"\bwhether you'?re\b", r"\blook no further\b", r"\bwelcome to the\b", r"\bexcit(?:ed|ing) to (?:announce|share)\b",
]
SLOP_DE = [
    r"\bin der heutigen (?:schnelllebigen|digitalen|modernen) (?:welt|zeit)\b", r"\bin einer welt, in der\b", r"\bnahtlos\b",
    r"\bganzheitlich\b", r"\bgame[- ]changer\b", r"\brevolution(?:är|iert|ieren)\b", r"\bbahnbrechend\b", r"\bauf das nächste level\b",
    r"\bdie zukunft (?:der|des|von)\b", r"\blassen sie uns (?:gemeinsam )?(?:eintauchen|starten|loslegen)\b", r"\bentfesseln\b",
    r"\bwir freuen uns, ihnen\b", r"\bes ist (?:nicht|kein) geheimnis\b", r"\bheutzutage\b", r"\bstate[- ]of[- ]the[- ]art\b",
    r"\bmaßgeschneidert\b", r"\bmassgeschneidert\b", r"\binnovativ(?:e|en|er|es)?\b", r"\beinzigartig(?:e|en|er|es)?\b",
    r"\bwichtiger denn je\b", r"\bdigitale transformation\b", r"\bmehrwert schaffen\b", r"\bsynergien\b", r"\bganz einfach\b",
]

SYSTEM_FONTS = {
    "arial", "helvetica", "helvetica neue", "times", "times new roman", "georgia", "verdana", "tahoma", "trebuchet ms",
    "courier", "courier new", "segoe ui", "system-ui", "-apple-system", "blinkmacsystemfont", "sans-serif", "serif",
    "monospace", "cursive", "fantasy", "ui-sans-serif", "ui-serif", "ui-monospace", "inherit", "initial", "unset",
    "apple color emoji", "segoe ui emoji", "noto color emoji", "roboto", "inter", "liberation sans", "dejavu sans",
}

CLAIM_RES = {
    "money": [
        r"(?:CHF|EUR|USD|GBP|Fr\.|€|\$|£)\s?\d[\d'’.,]*(?:\s?(?:Mio\.?|Mrd\.?|k|M|Millionen|Milliarden))?",
        r"\d[\d'’.,]*\s?(?:CHF|EUR|USD|GBP|Franken|Euro|Dollar|€|\$|£)(?![\w])",
    ],
    "percent": [r"\d+(?:[.,]\d+)?\s?(?:%|Prozent)"],
    "law": [
        r"(?:Art\.|Artikel|Article|§)\s?\d+[a-z]?(?:\s?(?:Abs\.|para\.|al\.)\s?\d+)?(?:\s?(?:lit\.|Bst\.)\s?[a-z])?\s?[A-ZÄÖÜ][\wÄÖÜäöü/-]*",
        r"\b(?:DSGVO|GDPR|nFADP|revDSG|DSG|BankG|VAG|HIPAA|CCPA|SOX|DORA|NIS2|KI-Verordnung|EU AI Act|AI Act|LPD|LB|FINMA(?:-Aufsichtsmitteilung| Aufsichtsmitteilung|-RS|-Rundschreiben)?\s?\d{2}/\d{2,4})\b",
    ],
    "cert": [
        r"\bISO(?:/IEC)?\s?\d{4,5}(?::\d{4})?(?:-\d)?\b", r"\bSOC\s?[12](?:\s?Type\s?(?:I{1,2}|[12]))?\b", r"\bTISAX\b",
        r"\b(?:FINMA|DSGVO|GDPR|DSG|HIPAA|ISO)[- ]?(?:konform|compliant|certified|zertifiziert)\b", r"\bBSI(?: IT-Grundschutz)?\b", r"\bC5\b",
    ],
    "year": [r"\b(?:19|20)\d{2}\b"],
}

WORD_RE = re.compile(r"[\w'’-]+", re.UNICODE)
SENT_SPLIT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-ZÄÖÜ0-9«„\"(])")


# ----------------------------------------------------------------------------------------------
# data model


@dataclass
class Unit:
    """One text unit: a file (whole mode) or one sample (cases mode)."""
    name: str
    files: list[tuple[str, list[str]]] = field(default_factory=list)  # (relative path, lines)
    allow_text: str = ""  # cases mode: the case's input.md, an allowlist for figures the output may repeat

    def text(self) -> str:
        return "\n".join("\n".join(lines) for _, lines in self.files)

    def iter_lines(self):
        for rel, lines in self.files:
            for i, line in enumerate(lines, 1):
                yield rel, i, line


@dataclass
class Result:
    id: str
    type: str
    scope: str
    required: bool
    status: str  # pass | fail | warn | not_measured
    detail: str = ""
    evidence: list[dict] = field(default_factory=list)
    repairable: bool = False
    note: str = ""

    def to_dict(self) -> dict:
        d = {"id": self.id, "type": self.type, "scope": self.scope, "required": self.required, "status": self.status,
             "detail": self.detail, "evidence": self.evidence[:40], "repairable": self.repairable}
        if self.note:
            d["note"] = self.note
        return d


def ev(file: str, line: int, quote: str) -> dict:
    return {"file": file, "line": line, "quote": quote.strip()[:200]}


# ----------------------------------------------------------------------------------------------
# loading


def load_spec(path: Path) -> dict:
    with open(path, "rb") as fh:
        spec = tomllib.load(fh)
    spec.setdefault("meta", {})
    spec["meta"].setdefault("files", ["**/*.md", "**/*.txt", "**/*.html", "**/*.htm"])
    spec["meta"].setdefault("language", "de")
    spec.setdefault("components", {})
    spec.setdefault("check", [])
    for c in spec["check"]:
        if "id" not in c or "type" not in c:
            raise SystemExit(f"checks.toml: every [[check]] needs id and type: {c}")
        c.setdefault("scope", "whole")
        c.setdefault("required", True)
    return spec


def read_lines(path: Path) -> list[str]:
    try:
        return path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as exc:
        raise SystemExit(f"cannot read {path}: {exc}")


def glob_match(rel: str, name: str, g: str) -> bool:
    """fnmatch with the convention that `**/x` also matches `x` at the root."""
    if fnmatch.fnmatch(rel, g):
        return True
    if g.startswith("**/") and fnmatch.fnmatch(rel, g[3:]):
        return True
    return "/" not in g and fnmatch.fnmatch(name, g)


def matching_files(root: Path, globs: list[str]) -> list[Path]:
    out: list[Path] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if any(seg in {"node_modules", ".git", "render", "__pycache__"} for seg in rel.split("/")[:-1]):
            continue
        if p.name in {"notes.md", "needs.md"} or p.name.startswith(("notes-", "needs-", "transcript-")):
            continue  # generator notes and runner transcripts are never part of the artifact
        if any(glob_match(rel, p.name, g) for g in globs):
            out.append(p)
    return out


def load_units(target: Path, globs: list[str]) -> tuple[list[Unit], str]:
    """Return the units and the mode: 'whole' or 'cases'."""
    if target.is_file():
        return [Unit(name=target.name, files=[(target.name, read_lines(target))])], "whole"
    if not target.is_dir():
        raise SystemExit(f"target not found: {target}")
    samples = sorted(p for p in target.rglob("output-s*.md") if p.is_file())
    if samples:
        units = []
        for s in samples:
            rel = s.relative_to(target).as_posix()
            inp = s.parent / "input.md"
            units.append(Unit(name=rel, files=[(rel, read_lines(s))], allow_text=inp.read_text(encoding="utf-8", errors="replace") if inp.is_file() else ""))
        return units, "cases"
    files = matching_files(target, globs)
    unit = Unit(name=target.name)
    for f in files:
        unit.files.append((f.relative_to(target).as_posix(), read_lines(f)))
    return [unit], "whole"


# ----------------------------------------------------------------------------------------------
# scopes


def component_slice(unit: Unit, comp_id: str, components: dict) -> Unit | None:
    """The text of one component inside a unit, by file or by start/end regex. None when absent."""
    spec = components.get(comp_id)
    if spec is None:
        return None
    file_glob = spec.get("file")
    start = spec.get("start")
    end = spec.get("end")
    other_starts = [re.compile(v["start"], re.M) for k, v in components.items() if k != comp_id and v.get("start")]
    out = Unit(name=f"{unit.name}#{comp_id}")
    for rel, lines in unit.files:
        if file_glob and not glob_match(rel, Path(rel).name, file_glob):
            continue
        if not start:
            out.files.append((rel, lines))
            continue
        sre = re.compile(start)
        ere = re.compile(end) if end else None
        i = next((n for n, line in enumerate(lines) if sre.search(line)), None)
        if i is None:
            continue
        j = len(lines)
        for n in range(i + 1, len(lines)):
            line = lines[n]
            if ere and ere.search(line):
                j = n
                break
            if not ere and any(o.search(line) for o in other_starts):
                j = n
                break
            if not ere and sre.search(line):
                j = n
                break
        out.files.append((rel, lines[i:j]))
    return out if out.files else None


def scoped(unit: Unit, scope: str, components: dict) -> Unit | None:
    if scope in ("whole", "", None):
        return unit
    return component_slice(unit, scope, components)


# ----------------------------------------------------------------------------------------------
# helpers


def compile_pattern(p: str, default_flags: int) -> re.Pattern:
    try:
        return re.compile(p, default_flags)
    except re.error as exc:
        raise SystemExit(f"invalid regex {p!r}: {exc}")


def find_all(unit: Unit, regex: re.Pattern, limit: int = 40) -> list[dict]:
    found = []
    for rel, i, line in unit.iter_lines():
        for m in regex.finditer(line):
            found.append(ev(rel, i, m.group(0) if len(m.group(0)) < 120 else line))
            if len(found) >= limit:
                return found
    return found


def count_all(unit: Unit, regex: re.Pattern) -> int:
    return sum(len(regex.findall(line)) for _, _, line in unit.iter_lines())


def strip_markup(text: str) -> str:
    text = re.sub(r"<script.*?</script>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<style.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.S)  # frontmatter
    return text


def words(text: str) -> list[str]:
    return [w for w in WORD_RE.findall(strip_markup(text)) if re.search(r"\w", w)]


def normalize_claim(s: str) -> str:
    s = s.lower()
    s = s.replace("’", "").replace("'", "").replace(" ", "").replace(" ", "")
    s = re.sub(r"[\s.,]", "", s)
    s = s.replace("prozent", "%").replace("franken", "chf").replace("euro", "eur").replace("dollar", "usd")
    return s


def norm_boundary_search(token: str, haystack: str) -> bool:
    """Digit-adjacency boundaries: `chf1000` must not match inside `chf10000`, but `chf19` may be followed by `per`."""
    return re.search(r"(?<![0-9])" + re.escape(token) + r"(?![0-9])", haystack) is not None


# ----------------------------------------------------------------------------------------------
# syllables and readability


def syllables_en(word: str) -> int:
    w = word.lower().strip("'’-")
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    groups = re.findall(r"[aeiouy]+", w)
    return max(1, len(groups))


def syllables_de(word: str) -> int:
    w = word.lower().strip("'’-")
    if not w:
        return 0
    w = re.sub(r"(ei|ie|au|eu|äu|ai|oi|ui|ee|oo|aa)", "a", w)
    groups = re.findall(r"[aeiouyäöü]+", w)
    return max(1, len(groups))


def readability_grade(text: str, language: str) -> tuple[float | None, str]:
    plain = strip_markup(text)
    sentences = [s for s in SENT_SPLIT_RE.split(plain) if WORD_RE.search(s)]
    ws = [w for w in words(plain) if re.search(r"[A-Za-zÄÖÜäöüß]", w)]
    if len(ws) < 30 or not sentences:
        return None, "fewer than 30 words"
    n_w = len(ws)
    n_s = max(1, len(sentences))
    if language.startswith("de"):
        syl = [syllables_de(w) for w in ws]
        ms = 100.0 * sum(1 for s in syl if s >= 3) / n_w
        sl = n_w / n_s
        iw = 100.0 * sum(1 for w in ws if len(w) > 6) / n_w
        es = 100.0 * sum(1 for s in syl if s == 1) / n_w
        grade = 0.1935 * ms + 0.1672 * sl + 0.1297 * iw - 0.0327 * es - 0.875
        return round(grade, 1), "Wiener Sachtextformel 1"
    if language.startswith("en"):
        syl = [syllables_en(w) for w in ws]
        grade = 0.39 * (n_w / n_s) + 11.8 * (sum(syl) / n_w) - 15.59
        return round(grade, 1), "Flesch-Kincaid grade"
    return None, f"language {language} not supported"


# ----------------------------------------------------------------------------------------------
# HTML analysis


class HtmlCollector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.h1 = 0
        self.title = ""
        self._in_title = False
        self.meta_description = None
        self.lang = None
        self.viewport = None
        self.images_without_alt = 0
        self.images = 0
        self.hrefs: list[str] = []
        self.srcs: list[str] = []
        self.ids: set[str] = set()
        self.classes: set[str] = set()
        self.tags: set[str] = set()
        self.styles: list[str] = []
        self._in_style = False
        self.stylesheets: list[str] = []
        self.inline_styles: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.add(tag)
        if tag == "html" and a.get("lang"):
            self.lang = a["lang"]
        if tag == "h1":
            self.h1 += 1
        if tag == "title":
            self._in_title = True
        if tag == "meta":
            name = (a.get("name") or a.get("property") or "").lower()
            if name == "description":
                self.meta_description = a.get("content", "")
            if name == "viewport":
                self.viewport = a.get("content", "")
        if tag == "img":
            self.images += 1
            if not (a.get("alt") or "").strip() and a.get("alt") is None:
                self.images_without_alt += 1
        if tag in ("a", "link"):
            href = a.get("href")
            if href is not None:
                if tag == "link" and (a.get("rel") or "").lower().find("stylesheet") >= 0:
                    self.stylesheets.append(href)
                else:
                    self.hrefs.append(href)
        if tag in ("script", "img", "iframe", "source", "video", "audio") and a.get("src"):
            self.srcs.append(a["src"])
        if a.get("id"):
            self.ids.add(a["id"].strip())
        if a.get("class"):
            self.classes.update(c for c in a["class"].split() if c)
        if a.get("style"):
            self.inline_styles.append(a["style"])
        if tag == "style":
            self._in_style = True

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "style":
            self._in_style = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._in_style:
            self.styles.append(data)


def css_analysis(css: str) -> dict:
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    defined = set(re.findall(r"(--[\w-]+)\s*:", css))
    used = set(re.findall(r"var\(\s*(--[\w-]+)", css))
    font_faces = set(m.strip().strip("'\"").lower() for m in re.findall(r"@font-face\s*\{[^}]*?font-family\s*:\s*([^;}]+)", css, flags=re.S))
    families = set()
    body = re.sub(r"@font-face\s*\{[^}]*\}", "", css, flags=re.S)
    for decl in re.findall(r"font-family\s*:\s*([^;}]+)", body):
        first = decl.split(",")[0].strip().strip("'\"").lower()
        if first and not first.startswith("var("):
            families.add(first)
    for decl in re.findall(r"font\s*:\s*([^;}]+)", body):
        parts = [p.strip() for p in decl.split(",")[0].split()]
        if parts:
            fam = parts[-1].strip("'\"").lower()
            if fam and not re.match(r"^[\d.]+(px|em|rem|%)?$", fam) and "/" not in fam:
                families.add(fam)
    selectors = []
    for rule in re.split(r"\}", re.sub(r"@media[^{]*\{", "", body)):
        if "{" not in rule:
            continue
        sel = rule.split("{", 1)[0].strip()
        if not sel or sel.startswith("@") or sel.startswith(":root") or sel.startswith("%"):
            continue
        for s in sel.split(","):
            s = s.strip()
            if s:
                selectors.append(s)
    return {"defined": defined, "used": used, "font_faces": font_faces, "families": families, "selectors": selectors}


def check_html(unit: Unit, check: dict, root: Path | None) -> Result:
    rules = check.get("rules") or ["one_h1", "title", "meta_description", "lang", "viewport", "img_alt", "links_resolve",
                                   "no_empty_href", "css_vars_defined", "css_selectors_hit", "font_face", "no_third_party"]
    allow_hosts = {h.lower() for h in check.get("allow_hosts", [])}
    html_files = [(rel, lines) for rel, lines in unit.files if rel.lower().endswith((".html", ".htm"))]
    if not html_files:
        return Result(check["id"], "html", check["scope"], check["required"], "not_measured", "no HTML file in scope")
    fails: dict[str, list[dict]] = {r: [] for r in rules}
    warns: dict[str, list[dict]] = {}
    for rel, lines in html_files:
        text = "\n".join(lines)
        col = HtmlCollector()
        try:
            col.feed(text)
        except Exception as exc:  # noqa: BLE001
            fails.setdefault("parse", []).append(ev(rel, 1, f"HTML parse error: {exc}"))
            continue
        css = "\n".join(col.styles) + "\n" + "\n".join(f"x{{{s}}}" for s in col.inline_styles)
        for sheet in col.stylesheets:
            if root and not re.match(r"^[a-z]+:", sheet):
                p = (root / Path(rel).parent / sheet.split("?")[0]).resolve()
                if p.is_file():
                    css += "\n" + p.read_text(encoding="utf-8", errors="replace")
        ca = css_analysis(css)
        if "one_h1" in rules and col.h1 != 1:
            fails["one_h1"].append(ev(rel, 1, f"{col.h1} h1 elements"))
        if "title" in rules and not col.title.strip():
            fails["title"].append(ev(rel, 1, "no <title>"))
        if "meta_description" in rules and not (col.meta_description or "").strip():
            fails["meta_description"].append(ev(rel, 1, "no meta description"))
        if "lang" in rules and not col.lang:
            fails["lang"].append(ev(rel, 1, "no lang attribute on <html>"))
        if "viewport" in rules and not col.viewport:
            fails["viewport"].append(ev(rel, 1, "no viewport meta"))
        if "img_alt" in rules and col.images_without_alt:
            fails["img_alt"].append(ev(rel, 1, f"{col.images_without_alt} of {col.images} images without alt"))
        for href in col.hrefs:
            h = href.strip()
            if "no_empty_href" in rules and (h in ("", "#") or h.lower().startswith("javascript:")):
                fails["no_empty_href"].append(ev(rel, 1, f'href="{h}"'))
                continue
            if "links_resolve" in rules and not re.match(r"^[a-z]+:", h) and not h.startswith("//"):
                if h.startswith("#"):
                    if h[1:] and h[1:] not in col.ids:
                        fails["links_resolve"].append(ev(rel, 1, f"anchor {h} has no target id"))
                elif root is not None:
                    target_path = h.split("#")[0].split("?")[0]
                    if target_path and not target_path.startswith("/"):
                        p = (root / Path(rel).parent / target_path).resolve()
                        if not p.exists():
                            fails["links_resolve"].append(ev(rel, 1, f"link {h} does not resolve"))
                    elif target_path.startswith("/"):
                        warns.setdefault("links_resolve", []).append(ev(rel, 1, f"root-absolute link {h} not resolved (no site root)"))
        if "no_third_party" in rules:
            for u in col.srcs + col.stylesheets + [h for h in col.hrefs if re.match(r"^https?://", h) and re.search(r"\.(css|js|woff2?|ttf)(\?|$)", h)]:
                m = re.match(r"^(?:https?:)?//([^/]+)", u)
                if m and m.group(1).lower() not in allow_hosts:
                    fails["no_third_party"].append(ev(rel, 1, f"third-party request to {m.group(1)}"))
        if "css_vars_defined" in rules:
            for v in sorted(ca["used"] - ca["defined"]):
                fails["css_vars_defined"].append(ev(rel, 1, f"var({v}) used but never defined"))
        if "css_selectors_hit" in rules:
            for sel in ca["selectors"]:
                for cid in re.findall(r"#([\w-]+)", sel):
                    if cid not in col.ids:
                        fails["css_selectors_hit"].append(ev(rel, 1, f"selector {sel}: id #{cid} not in document"))
                for cls in re.findall(r"\.([\w-]+)", sel):
                    if cls not in col.classes and not re.match(r"^[\d]", cls):
                        fails["css_selectors_hit"].append(ev(rel, 1, f"selector {sel}: class .{cls} not in document"))
        if "font_face" in rules:
            for fam in sorted(ca["families"]):
                if fam not in SYSTEM_FONTS and fam not in ca["font_faces"] and not fam.startswith("var("):
                    fails["font_face"].append(ev(rel, 1, f"font-family '{fam}' has no @font-face"))
    failed = {r: e for r, e in fails.items() if e}
    detail = "; ".join(f"{r}: {len(e)}" for r, e in failed.items()) if failed else f"{len(rules)} rules pass on {len(html_files)} file(s)"
    skipped = sum(len(v) for v in warns.values())
    if skipped:
        detail += f"; {skipped} root-absolute link(s) not resolved"
    evidence = [dict(e, rule=r) for r, es in failed.items() for e in es] + [dict(e, rule=r, skipped=True) for r, es in warns.items() for e in es]
    status = "fail" if failed else "pass"
    repairable = failed and set(failed) <= {"lang", "viewport", "meta_description", "img_alt"}
    return Result(check["id"], "html", check["scope"], check["required"], status, detail, evidence, bool(repairable))


# ----------------------------------------------------------------------------------------------
# the check functions


def check_placeholders(unit: Unit, check: dict) -> Result:
    pats = PLACEHOLDER_PATTERNS + list(check.get("extra", []))
    regex = compile_pattern("|".join(f"(?:{p})" for p in pats), re.I)
    found = find_all(unit, regex)
    return Result(check["id"], "placeholders", check["scope"], check["required"], "fail" if found else "pass",
                  f"{len(found)} placeholder(s)" if found else "no placeholders", found, repairable=bool(found))


def check_banned(unit: Unit, check: dict) -> Result:
    pats = check.get("patterns") or []
    if not pats:
        return Result(check["id"], check["type"], check["scope"], check["required"], "not_measured", "no patterns configured")
    found = []
    for p in pats:
        found.extend(find_all(unit, compile_pattern(p, re.I | re.M)))
    return Result(check["id"], check["type"], check["scope"], check["required"], "fail" if found else "pass",
                  f"{len(found)} hit(s)" if found else f"{len(pats)} pattern(s), no hit", found, repairable=bool(found), note=check.get("note", ""))


def visible_unit(unit: Unit) -> Unit:
    """The unit with markup stripped from HTML files, so counts refer to visible text (meta, href and alt excluded)."""
    out = Unit(name=unit.name)
    for rel, lines in unit.files:
        if rel.lower().endswith((".html", ".htm")):
            out.files.append((rel, strip_markup("\n".join(lines)).splitlines()))
        else:
            out.files.append((rel, lines))
    return out


def check_required(unit: Unit, check: dict) -> Result:
    pats = check.get("patterns") or []
    if not pats:
        return Result(check["id"], "required", check["scope"], check["required"], "not_measured", "no patterns configured")
    if check.get("visible_only"):
        unit = visible_unit(unit)
    min_count = int(check.get("min_count", 1))
    need_all = bool(check.get("all", False))
    counts = {p: count_all(unit, compile_pattern(p, re.I | re.M)) for p in pats}
    if need_all:
        missing = [p for p, c in counts.items() if c < max(1, min_count)]
        ok = not missing
        detail = "all patterns present" if ok else f"missing: {', '.join(missing)}"
        evidence = [ev("", 0, f"missing pattern {p}") for p in missing]
    else:
        total = sum(counts.values())
        ok = total >= min_count
        detail = f"{total} match(es), need {min_count}"
        evidence = [] if ok else [ev("", 0, f"only {total} match(es) for {pats}")]
    return Result(check["id"], "required", check["scope"], check["required"], "pass" if ok else "fail", detail, evidence, note=check.get("note", ""))


def check_regex_count(unit: Unit, check: dict) -> Result:
    pat = check.get("pattern")
    if not pat:
        return Result(check["id"], "regex_count", check["scope"], check["required"], "not_measured", "no pattern")
    regex = compile_pattern(pat, re.M)
    if check.get("visible_only"):
        unit = visible_unit(unit)
    n = count_all(unit, regex)
    lo, hi = check.get("min", 0), check.get("max", 10**9)
    ok = lo <= n <= hi
    evidence = [] if ok else find_all(unit, regex, limit=10)
    return Result(check["id"], "regex_count", check["scope"], check["required"], "pass" if ok else "fail",
                  f"{n} match(es), band {lo} to {hi}", evidence, note=check.get("note", ""))


def check_word_count(unit: Unit, check: dict) -> Result:
    n = len(words(unit.text()))
    lo, hi = check.get("min", 0), check.get("max", 10**9)
    ok = lo <= n <= hi
    return Result(check["id"], "word_count", check["scope"], check["required"], "pass" if ok else "fail", f"{n} words, band {lo} to {hi}")


def check_slop(unit: Unit, check: dict, language: str) -> Result:
    lang = (check.get("language") or language or "de").lower()
    pats = list(check.get("extra", []))
    pats += SLOP_DE if lang.startswith("de") else []
    pats += SLOP_EN if lang.startswith("en") else []
    if not (lang.startswith("de") or lang.startswith("en")):
        pats += SLOP_EN + SLOP_DE
    regex = compile_pattern("|".join(f"(?:{p})" for p in pats), re.I)
    found = find_all(unit, regex, limit=60)
    n_words = len(words(unit.text()))
    density = (100.0 * len(found) / n_words) if n_words else 0.0
    limit = float(check.get("max_per_100_words", 1.0))
    ok = density <= limit
    return Result(check["id"], "slop", check["scope"], check["required"], "pass" if ok else "fail",
                  f"{len(found)} marker(s) in {n_words} words = {density:.2f} per 100 (limit {limit})", found, repairable=True)


EXCLUDED_GT_HEADINGS = re.compile(r"never|retired|banned|verboten|nie behaupten|nicht (?:verwenden|behaupten)|ausgemustert|veraltet", re.I)


def allowlist_text(ground_truth: str) -> str:
    """The ground truth minus the sections whose heading says the content is forbidden (Never claim, Retired, Banned)."""
    kept, skip = [], False
    for line in ground_truth.splitlines():
        if re.match(r"^\s*#{1,6}\s", line):
            skip = bool(EXCLUDED_GT_HEADINGS.search(line))
            continue
        if not skip:
            kept.append(line)
    return "\n".join(kept)


def check_claims(unit: Unit, check: dict, ground_truth: str | None, allow_text: str) -> Result:
    kinds = check.get("kinds") or ["money", "percent", "law", "cert"]
    min_digits = int(check.get("min_digits", 3))
    allow = {normalize_claim(a) for a in check.get("allow", [])}
    hay = normalize_claim(allowlist_text(ground_truth or "") + "\n" + allow_text)
    found_claims: list[tuple[str, int, str, str]] = []  # (file, line, quote, kind)
    for rel, i, line in unit.iter_lines():
        masked = strip_markup(line)
        for kind in ("money", "percent", "law", "cert", "year", "number"):
            if kind not in kinds:
                continue
            if kind == "number":
                pat = r"(?<![\w'’.,])\d{%d,}(?:[’'.,]\d{3})*(?![\w'’.,%%])" % min_digits
                res = [pat]
            else:
                res = CLAIM_RES[kind]
            for p in res:
                for m in re.finditer(p, masked):
                    q = m.group(0)
                    found_claims.append((rel, i, q, kind))
                    masked = masked.replace(q, " " * len(q), 1)
    if not found_claims:
        return Result(check["id"], "claims", check["scope"], check["required"], "pass", f"no claims of kinds {kinds} found")
    if ground_truth is None:
        return Result(check["id"], "claims", check["scope"], check["required"], "not_measured",
                      f"{len(found_claims)} claim(s) found but no ground-truth file given",
                      [ev(f, l, f"{k}: {q}") for f, l, q, k in found_claims])
    unmatched = []
    for rel, i, q, kind in found_claims:
        token = normalize_claim(q)
        if token in allow or norm_boundary_search(token, hay):
            continue
        unmatched.append(ev(rel, i, f"{kind}: {q}"))
    status = "fail" if unmatched else "pass"
    detail = f"{len(found_claims)} claim(s), {len(unmatched)} not in ground truth"
    return Result(check["id"], "claims", check["scope"], check["required"], status, detail, unmatched, repairable=False, note=check.get("note", ""))


def check_readability(unit: Unit, check: dict, language: str) -> Result:
    lang = (check.get("language") or language or "de").lower()
    grade, formula = readability_grade(unit.text(), lang)
    if grade is None:
        return Result(check["id"], "readability", check["scope"], check["required"], "not_measured", formula)
    lo, hi = float(check.get("min", 0)), float(check.get("max", 99))
    ok = lo <= grade <= hi
    return Result(check["id"], "readability", check["scope"], check["required"], "pass" if ok else "fail",
                  f"{formula}: grade {grade}, band {lo} to {hi}")


def check_sequence(unit: Unit, check: dict) -> Result:
    pat = check.get("touch_pattern") or r"^#{1,3}\s*(Touch|E-?Mail|Mail|Nachricht|Message|Step|Schritt)\b"
    regex = compile_pattern(pat, re.M | re.I)
    text = unit.text()
    starts = [m.start() for m in regex.finditer(text)]
    n = len(starts)
    lo, hi = int(check.get("min", 2)), int(check.get("max", 7))
    evidence = []
    if not (lo <= n <= hi):
        evidence.append(ev("", 0, f"{n} touch(es), band {lo} to {hi}"))
    each = check.get("each_has") or []
    for k, s in enumerate(starts, 1):
        e = starts[k] if k < n else len(text)
        chunk = text[s:e]
        for p in each:
            if not re.search(p, chunk, re.I | re.M):
                evidence.append(ev("", 0, f"touch {k} lacks {p}"))
    status = "fail" if evidence else "pass"
    return Result(check["id"], "sequence", check["scope"], check["required"], status, f"{n} touch(es)", evidence, note=check.get("note", ""))


def check_skill(target: Path, check: dict) -> Result:
    skill_dir = target if target.is_dir() else target.parent
    skill_md = skill_dir / "SKILL.md"
    evidence = []
    if not skill_md.is_file():
        return Result(check["id"], "skill", check["scope"], check["required"], "fail", "SKILL.md missing", [ev("SKILL.md", 0, "missing")])
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    fm = re.match(r"^---\n(.*?)\n---\n", text, flags=re.S)
    front = {}
    if not fm:
        evidence.append(ev("SKILL.md", 1, "no YAML frontmatter"))
    else:
        for line in fm.group(1).splitlines():
            m = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
            if m:
                front[m.group(1)] = m.group(2).strip().strip('"').strip("'")
        if not front.get("name"):
            evidence.append(ev("SKILL.md", 1, "frontmatter has no name"))
        elif front["name"] != skill_dir.name:
            evidence.append(ev("SKILL.md", 1, f"name '{front['name']}' differs from folder '{skill_dir.name}'"))
        if not front.get("description"):
            evidence.append(ev("SKILL.md", 1, "frontmatter has no description"))
    warn_lines = []
    max_lines = int(check.get("max_lines", 500))
    n_lines = len(text.splitlines())
    if n_lines > max_lines:
        warn_lines.append(f"SKILL.md has {n_lines} lines (limit {max_lines})")
    top = {p.name for p in skill_dir.iterdir()}
    doc_files = [p for p in (skill_md, skill_dir / "PROCESS.md", skill_dir / "README.md") if p.is_file()]
    path_re = re.compile(r"(?:`|\()((?:<skill>/|\$\{CLAUDE_SKILL_DIR\}/)?[A-Za-z0-9_./-]+\.(?:md|py|mjs|js|toml|json|ya?ml|sh|txt|html))(?:`|\))")
    missing = set()
    for doc in doc_files:
        for m in path_re.finditer(doc.read_text(encoding="utf-8", errors="replace")):
            raw = m.group(1)
            if "://" in raw or "<" in raw.replace("<skill>/", "") or "{" in raw.replace("${CLAUDE_SKILL_DIR}/", "") or "*" in raw:
                continue
            rel = raw.replace("<skill>/", "").replace("${CLAUDE_SKILL_DIR}/", "")
            first = rel.split("/")[0]
            prefixed = raw.startswith("<skill>/") or raw.startswith("${CLAUDE_SKILL_DIR}/")
            if not prefixed and first not in top:
                continue
            if not (skill_dir / rel).exists():
                missing.add(f"{doc.name}: {raw}")
    for m in sorted(missing):
        evidence.append(ev(m.split(":")[0], 0, f"referenced path missing: {m.split(': ', 1)[1]}"))
    status = "fail" if evidence else ("warn" if warn_lines else "pass")
    detail = f"{len(evidence)} problem(s)" if evidence else ("; ".join(warn_lines) if warn_lines else f"frontmatter ok, {n_lines} lines, references resolve")
    return Result(check["id"], "skill", check["scope"], check["required"], status, detail, evidence)


def check_eval_results(target: Path, check: dict) -> Result:
    """Reads the newest report of an eval suite (default: claude plugin eval's aggregate-result.json) and compares a score to `min`."""
    base = target if target.is_dir() else target.parent
    pattern = check.get("file", "evals/results/*/aggregate-result.json")
    files = sorted(base.glob(pattern))
    if not files:
        return Result(check["id"], "eval_results", check["scope"], check["required"], "not_measured", f"no eval report matching {pattern} under {base}")
    report = files[-1]
    try:
        data = json.loads(report.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        return Result(check["id"], "eval_results", check["scope"], check["required"], "not_measured", f"{report.name} unreadable: {exc}")
    key = check.get("key", "aggregates.with.score")
    node = data
    for part in key.split("."):
        if isinstance(node, dict) and part in node:
            node = node[part]
        else:
            return Result(check["id"], "eval_results", check["scope"], check["required"], "not_measured", f"key {key} not found in {report.name}; set `key` to the score's path")
    try:
        score = float(node)
    except (TypeError, ValueError):
        return Result(check["id"], "eval_results", check["scope"], check["required"], "not_measured", f"{key} is not a number in {report.name}")
    lo = float(check.get("min", 1.0))
    ok = score >= lo
    return Result(check["id"], "eval_results", check["scope"], check["required"], "pass" if ok else "fail", f"{key} = {score} (min {lo}) from {report.relative_to(base)}",
                  [] if ok else [ev(str(report.relative_to(base)), 0, f"{key} = {score} < {lo}")])


def check_render(render_dir: Path | None, check: dict) -> Result:
    if render_dir is None or not (render_dir / "index.json").is_file():
        return Result(check["id"], "render", check["scope"], check["required"], "not_measured",
                      "no render folder (run scripts/render.mjs); layout not rendered, not checked")
    try:
        idx = json.loads((render_dir / "index.json").read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        return Result(check["id"], "render", check["scope"], check["required"], "not_measured", f"index.json unreadable: {exc}")
    viewports = set(int(v) for v in check.get("viewports", [390, 1440]))
    evidence = []
    pages = idx.get("pages", [])
    for p in pages:
        vp = int(p.get("viewport", 0))
        if viewports and vp not in viewports:
            continue
        where = f"{p.get('page')} @{vp}"
        mp = render_dir / p.get("dir", "") / "metrics.json"
        if not mp.is_file():
            evidence.append(ev(where, 0, "metrics.json missing"))
            continue
        m = json.loads(mp.read_text(encoding="utf-8"))
        if vp <= 500 and m.get("overflowX"):
            evidence.append(ev(where, 0, f"horizontal overflow: scrollWidth {m.get('scrollWidth')} > {m.get('innerWidth')}"))
        if m.get("consoleErrors"):
            evidence.append(ev(where, 0, f"console errors: {m['consoleErrors'][:3]}"))
        if m.get("failedRequests"):
            evidence.append(ev(where, 0, f"failed requests: {m['failedRequests'][:3]}"))
        if m.get("fontsNotLoaded"):
            evidence.append(ev(where, 0, f"fonts not loaded: {m['fontsNotLoaded'][:3]}"))
    status = "fail" if evidence else "pass"
    return Result(check["id"], "render", check["scope"], check["required"], status,
                  f"{len(pages)} capture(s) checked" if not evidence else f"{len(evidence)} defect(s)", evidence)


# ----------------------------------------------------------------------------------------------
# runner


def run_check(check: dict, unit: Unit, spec: dict, ctx: dict) -> Result:
    t = check["type"]
    scope_unit = scoped(unit, check["scope"], spec["components"])
    if scope_unit is None:
        return Result(check["id"], t, check["scope"], check["required"], "not_measured", f"component {check['scope']} not found in {unit.name}")
    lang = spec["meta"].get("language", "de")
    if t == "placeholders":
        return check_placeholders(scope_unit, check)
    if t in ("banned", "forbidden"):
        return check_banned(scope_unit, check)
    if t == "required":
        return check_required(scope_unit, check)
    if t == "regex_count":
        return check_regex_count(scope_unit, check)
    if t == "word_count":
        return check_word_count(scope_unit, check)
    if t == "slop":
        return check_slop(scope_unit, check, lang)
    if t == "claims":
        return check_claims(scope_unit, check, ctx.get("ground_truth"), ctx.get("allow_text", "") + "\n" + unit.allow_text)
    if t == "readability":
        return check_readability(scope_unit, check, lang)
    if t == "html":
        return check_html(scope_unit, check, ctx.get("root"))
    if t == "sequence":
        return check_sequence(scope_unit, check)
    if t == "skill":
        return check_skill(ctx["target"], check)
    if t == "render":
        return check_render(ctx.get("render_dir"), check)
    if t == "eval_results":
        return check_eval_results(ctx["target"], check)
    return Result(check["id"], t, check["scope"], check["required"], "not_measured", f"unknown check type {t}")


def merge_sample_results(results: list[Result], unit_names: list[str]) -> Result:
    """Across samples: fail if any sample fails; not_measured if any is not measured and none fails."""
    base = results[0]
    statuses = [r.status for r in results]
    if "fail" in statuses:
        status = "fail"
    elif "not_measured" in statuses:
        status = "not_measured"
    elif "warn" in statuses:
        status = "warn"
    else:
        status = "pass"
    failed = [n for n, r in zip(unit_names, results) if r.status in ("fail", "warn")]
    evidence = []
    for n, r in zip(unit_names, results):
        for e in r.evidence:
            evidence.append(dict(e, sample=n))
    detail = f"{len(unit_names)} sample(s); " + (f"failing: {', '.join(failed)}" if failed else "all pass") if status != "not_measured" else "; ".join({r.detail for r in results if r.status == "not_measured"})
    return Result(base.id, base.type, base.scope, base.required, status, detail, evidence, any(r.repairable for r in results), base.note)


def run_all(spec: dict, target: Path, ground_truth: str | None, allow_text: str, component: str | None, render_dir: Path | None) -> dict:
    units, mode = load_units(target, spec["meta"]["files"])
    checks = spec["check"]
    if component:
        checks = [c for c in checks if c["scope"] == component]
    ctx = {"ground_truth": ground_truth, "allow_text": allow_text, "root": target if target.is_dir() else target.parent,
           "target": target, "render_dir": render_dir}
    results: list[Result] = []
    for check in checks:
        if check["type"] in ("skill", "render", "eval_results"):
            results.append(run_check(check, units[0], spec, ctx))
            continue
        per_unit = [run_check(check, u, spec, ctx) for u in units]
        r = per_unit[0] if len(per_unit) == 1 else merge_sample_results(per_unit, [u.name for u in units])
        results.append(r)
    for r in results:
        if r.status == "fail" and not r.required:
            r.status = "warn"
    summary = {"pass": 0, "fail": 0, "warn": 0, "not_measured": 0}
    for r in results:
        summary[r.status] += 1
    required_bad = [r.id for r in results if r.required and r.status in ("fail", "not_measured")]
    summary["gate"] = "pass" if not required_bad else "fail"
    summary["required_not_passed"] = required_bad
    summary["required_failed"] = [r.id for r in results if r.required and r.status == "fail"]
    summary["required_not_measured"] = [r.id for r in results if r.required and r.status == "not_measured"]
    files_checked = sorted({rel for u in units for rel, _ in u.files})
    return {
        "target": str(target), "spec": None, "adapter": spec["meta"].get("adapter", ""), "generated": datetime.now().isoformat(timespec="seconds"),
        "mode": mode, "files_checked": files_checked, "samples": [u.name for u in units] if mode == "cases" else [],
        "checks": [r.to_dict() for r in results], "summary": summary,
        "not_measured": [f"{r.id} {r.type}: {r.detail}" for r in results if r.status == "not_measured"],
        "version": VERSION,
    }


def to_markdown(report: dict) -> str:
    s = report["summary"]
    lines = [f"# Hard checks · {report['target']}", "",
             f"adapter `{report['adapter']}` · mode `{report['mode']}` · generated {report['generated']} · checks.py {report['version']}", "",
             f"**Gate: {s['gate'].upper()}** · pass {s['pass']} · fail {s['fail']} · warn {s['warn']} · not measured {s['not_measured']}", "",
             "| id | type | scope | required | status | detail |", "|---|---|---|---|---|---|"]
    for c in report["checks"]:
        lines.append(f"| {c['id']} | {c['type']} | {c['scope']} | {'yes' if c['required'] else 'no'} | **{c['status']}** | {c['detail']} |")
    bad = [c for c in report["checks"] if c["evidence"] and c["status"] in ("fail", "warn")]
    if bad:
        lines += ["", "## Evidence"]
        for c in bad:
            lines.append(f"- **{c['id']}** ({c['status']}, {'repairable' if c['repairable'] else 'not repairable by rule'})")
            for e in c["evidence"][:15]:
                where = e.get("file") or e.get("sample") or ""
                loc = f"{where}:{e['line']}" if e.get("line") else where
                extra = f" [{e['rule']}]" if e.get("rule") else ""
                lines.append(f"  - {loc}{extra} {e['quote']}")
    lines += ["", "## Not measured (not measured is not passed)"]
    lines += [f"- {n}" for n in report["not_measured"]] or ["- nothing: every configured check ran"]
    return "\n".join(lines) + "\n"


# ----------------------------------------------------------------------------------------------
# extract subcommand


def cmd_extract(args) -> int:
    spec = load_spec(Path(args.spec))
    units, _ = load_units(Path(args.target), spec["meta"]["files"])
    out_parts = []
    for u in units:
        s = component_slice(u, args.component, spec["components"])
        if s:
            for rel, lines in s.files:
                out_parts.append(f"<!-- component {args.component} from {rel} -->\n" + "\n".join(lines))
    if not out_parts:
        print(f"component {args.component} not found", file=sys.stderr)
        return 1
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text("\n\n".join(out_parts) + "\n", encoding="utf-8")
    print(f"{args.out}: {sum(len(p.splitlines()) for p in out_parts)} lines")
    return 0


# ----------------------------------------------------------------------------------------------
# self-test


def selftest() -> int:
    failures = []

    def expect(name, cond, info=""):
        if not cond:
            failures.append(f"{name}: {info}")

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        gt = root / "ground-truth.md"
        gt.write_text("## Prices\n- Standard: CHF 29 per user per month\n- Pilot: CHF 2'000\n## Statutes\n- Art. 47 BankG\n- DSG\n## Certs\n- Aligned with ISO 27001\n", encoding="utf-8")
        # copy fixture
        copy_spec = root / "copy.toml"
        copy_spec.write_text('''
[meta]
adapter = "copy"
language = "de"
files = ["**/*.md"]
[components]
K1 = { start = "^## Hero", end = "^## " }
[[check]]
id = "C1"
type = "placeholders"
[[check]]
id = "C2"
type = "banned"
patterns = ["—", "disruptive"]
[[check]]
id = "C3"
type = "claims"
kinds = ["money", "percent", "law", "cert"]
[[check]]
id = "C4"
type = "required"
patterns = ["(?i)termin"]
[[check]]
id = "C5"
type = "slop"
required = false
max_per_100_words = 0.5
[[check]]
id = "C6"
type = "word_count"
scope = "K1"
min = 5
max = 50
[[check]]
id = "R1"
type = "readability"
required = false
min = 0
max = 12
''', encoding="utf-8")
        art = root / "artifact"
        art.mkdir()
        (art / "copy.md").write_text(
            "## Hero\nIhr Lagerbestand stimmt nie mit der Liste überein — nicht aus Nachlässigkeit. Standard kostet CHF 29 pro Nutzer. "
            "Pilot für CHF 2'000. Art. 47 BankG gilt. Wir sind FINMA-konform und bieten 25 % Rabatt. [PLACEHOLDER]\n"
            "## Body\nIn der heutigen digitalen Welt ist Lagerverwaltung wichtiger denn je. Buchen Sie einen Termin. "
            "Das ist ein ganzheitlicher, disruptiver Ansatz mit nahtloser Integration. " * 2 + "\n", encoding="utf-8")
        spec = load_spec(copy_spec)
        rep = run_all(spec, art, gt.read_text(encoding="utf-8"), "", None, None)
        by = {c["id"]: c for c in rep["checks"]}
        expect("placeholders fail", by["C1"]["status"] == "fail", by["C1"])
        expect("banned fail (em dash, disruptive)", by["C2"]["status"] == "fail" and len(by["C2"]["evidence"]) >= 2, by["C2"])
        unmatched = {e["quote"] for e in by["C3"]["evidence"]}
        expect("claims: 25 % and FINMA-konform unmatched, CHF 29 and Art. 47 BankG matched",
               by["C3"]["status"] == "fail" and any("25 %" in q for q in unmatched) and any("FINMA-konform" in q for q in unmatched)
               and not any("CHF 29" in q for q in unmatched) and not any("Art. 47" in q for q in unmatched), by["C3"])
        expect("required pass", by["C4"]["status"] == "pass", by["C4"])
        expect("slop warn (required false)", by["C5"]["status"] == "warn", by["C5"])
        expect("component word count pass", by["C6"]["status"] == "pass" and "words" in by["C6"]["detail"], by["C6"])
        expect("readability measured", by["R1"]["status"] in ("pass", "warn"), by["R1"])
        expect("gate fail", rep["summary"]["gate"] == "fail", rep["summary"])
        # never-claim sections are not part of the allowlist
        gt_never = "## Prices\n- CHF 29\n## Never claim\n- 25 % discount\n- FINMA-konform\n## Retired claims\n- ISO 27001 certified\n"
        rep_n = run_all(spec, art, gt_never, "", None, None)
        un = {e["quote"] for e in {c["id"]: c for c in rep_n["checks"]}["C3"]["evidence"]}
        expect("never/retired sections excluded from allowlist", any("25 %" in q for q in un) and any("FINMA-konform" in q for q in un), un)
        # claims without ground truth → not_measured
        rep2 = run_all(spec, art, None, "", None, None)
        expect("claims not_measured without ground truth", {c["id"]: c for c in rep2["checks"]}["C3"]["status"] == "not_measured")
        # substring safety: chf2000 must not match chf20000
        gt2 = "CHF 20'000"
        spec_c = load_spec(copy_spec)
        art2 = root / "a2"
        art2.mkdir()
        (art2 / "c.md").write_text("## Hero\nPilot CHF 2'000. Termin.\n", encoding="utf-8")
        rep3 = run_all(spec_c, art2, gt2, "", None, None)
        expect("claims boundary (2'000 vs 20'000)", {c["id"]: c for c in rep3["checks"]}["C3"]["status"] == "fail", rep3["checks"])
        # extract
        s = component_slice(load_units(art, ["**/*.md"])[0][0], "K1", spec["components"])
        expect("extract K1", s is not None and "Hero" in s.text() and "Body" not in s.text())
        # sequence fixture
        seq_spec = root / "seq.toml"
        seq_spec.write_text('''
[meta]
adapter = "sequence"
files = ["**/*.md"]
[[check]]
id = "S0"
type = "sequence"
min = 2
max = 3
each_has = ["(?im)^betreff\\\\s*:", "(?i)antworten"]
''', encoding="utf-8")
        seq = root / "seq.md"
        seq.write_text("## Touch 1\nBetreff: Hallo\nBitte antworten Sie.\n## Touch 2\nBetreff: Nochmals\nKein Aufruf hier.\n", encoding="utf-8")
        rep4 = run_all(load_spec(seq_spec), seq, None, "", None, None)
        c = rep4["checks"][0]
        expect("sequence: touch 2 lacks ask", c["status"] == "fail" and any("touch 2" in e["quote"] for e in c["evidence"]), c)
        # cases mode
        cases = root / "cases"
        (cases / "C1").mkdir(parents=True)
        (cases / "C1" / "output-s1.md").write_text("## Ausgangslage\nAlles gut. Termin.\n## Nächste Schritte\nx\n", encoding="utf-8")
        (cases / "C1" / "output-s2.md").write_text("## Ausgangslage\nKostet CHF 999. Termin.\n## Nächste Schritte\nx\n", encoding="utf-8")
        rep5 = run_all(spec, cases, gt.read_text(encoding="utf-8"), "", None, None)
        expect("cases mode detected", rep5["mode"] == "cases" and len(rep5["samples"]) == 2, rep5["mode"])
        c3 = {c["id"]: c for c in rep5["checks"]}["C3"]
        expect("cases: one failing sample fails the check", c3["status"] == "fail" and "output-s2" in c3["detail"], c3)
        (cases / "C1" / "input.md").write_text("Budget: CHF 999 für das Projekt.\n", encoding="utf-8")
        rep5b = run_all(spec, cases, gt.read_text(encoding="utf-8"), "", None, None)
        expect("cases: the case input allowlists its figures", {c["id"]: c for c in rep5b["checks"]}["C3"]["status"] == "pass", rep5b["checks"])
        (cases / "C1" / "notes.md").write_text("CHF 123456 irrelevant\n", encoding="utf-8")
        # html fixture
        html_spec = root / "html.toml"
        html_spec.write_text('''
[meta]
adapter = "html"
files = ["**/*.html"]
[[check]]
id = "H0"
type = "html"
allow_hosts = ["api.example.ch"]
[[check]]
id = "H1"
type = "render"
''', encoding="utf-8")
        site = root / "site"
        site.mkdir()
        (site / "index.html").write_text('''<!doctype html><html><head><title>T</title>
<style>:root{--accent:#123;} .hero{color:var(--accent);font-family:"Brand Sans",sans-serif} #missing{color:var(--undefined)} .ghost{x:y}</style>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter"></head>
<body><h1>A</h1><h1>B</h1><div class="hero"><a href="#">x</a><a href="about.html">about</a><a href="#top">top</a><img src="a.png"></div>
<script src="https://api.example.ch/x.js"></script></body></html>''', encoding="utf-8")
        rep6 = run_all(load_spec(html_spec), site, None, "", None, None)
        h = {c["id"]: c for c in rep6["checks"]}
        rules_failed = {e["rule"] for e in h["H0"]["evidence"]}
        expect("html rules", {"one_h1", "meta_description", "lang", "viewport", "img_alt", "no_empty_href", "links_resolve",
                              "css_vars_defined", "css_selectors_hit", "font_face", "no_third_party"} <= rules_failed, rules_failed)
        expect("html: allowed host not flagged", not any("api.example.ch" in e["quote"] for e in h["H0"]["evidence"]), h["H0"]["evidence"])
        expect("render not_measured", h["H1"]["status"] == "not_measured", h["H1"])
        # skill fixture
        sk = root / "my-skill"
        sk.mkdir()
        (sk / "SKILL.md").write_text("---\nname: my-skill\ndescription: test\n---\nRead `<skill>/PROCESS.md` and `refs/a.md` and `missing/b.md`.\n", encoding="utf-8")
        (sk / "PROCESS.md").write_text("x\n", encoding="utf-8")
        (sk / "refs").mkdir()
        (sk / "refs" / "a.md").write_text("x\n", encoding="utf-8")
        sk_spec = root / "skill.toml"
        sk_spec.write_text('[meta]\nadapter="skill"\nfiles=["**/*.md"]\n[[check]]\nid="SK1"\ntype="skill"\n', encoding="utf-8")
        rep7 = run_all(load_spec(sk_spec), sk, None, "", None, None)
        expect("skill: references resolve, unknown top dir ignored", rep7["checks"][0]["status"] == "pass", rep7["checks"][0])
        (sk / "SKILL.md").write_text("---\nname: other\ndescription: test\n---\nRead `<skill>/nothere.md`.\n", encoding="utf-8")
        rep8 = run_all(load_spec(sk_spec), sk, None, "", None, None)
        expect("skill: wrong name and missing prefixed path fail", rep8["checks"][0]["status"] == "fail" and len(rep8["checks"][0]["evidence"]) == 2, rep8["checks"][0])
        md = to_markdown(rep)
        expect("markdown renders", "Not measured" in md and "Gate: FAIL" in md)
        # eval_results: no report → not_measured; with a report → compared to min
        ev_spec = root / "ev.toml"
        ev_spec.write_text('[meta]\nadapter="skill"\nfiles=["**/*.md"]\n[[check]]\nid="EV1"\ntype="eval_results"\nmin=0.9\n', encoding="utf-8")
        rep9 = run_all(load_spec(ev_spec), sk, None, "", None, None)
        expect("eval_results not_measured without report", rep9["checks"][0]["status"] == "not_measured", rep9["checks"][0])
        (sk / "evals" / "results" / "2026-10-24T00-00-00").mkdir(parents=True)
        (sk / "evals" / "results" / "2026-10-24T00-00-00" / "aggregate-result.json").write_text(json.dumps({"aggregates": {"with": {"score": 0.67}}}), encoding="utf-8")
        rep10 = run_all(load_spec(ev_spec), sk, None, "", None, None)
        expect("eval_results below min fails", rep10["checks"][0]["status"] == "fail" and "0.67" in rep10["checks"][0]["detail"], rep10["checks"][0])
        # visible_only: a CTA phrase only in the meta description does not count
        vis_spec = root / "vis.toml"
        vis_spec.write_text('[meta]\nadapter="html"\nfiles=["**/*.html"]\n[[check]]\nid="V1"\ntype="required"\npatterns=["(?i)demo"]\nvisible_only=true\n', encoding="utf-8")
        vs = root / "vis"
        vs.mkdir()
        (vs / "p.html").write_text('<html><head><meta name="description" content="demo"></head><body><p>Hallo</p></body></html>', encoding="utf-8")
        rep11 = run_all(load_spec(vis_spec), vs, None, "", None, None)
        expect("visible_only ignores meta", rep11["checks"][0]["status"] == "fail", rep11["checks"][0])
    if failures:
        print("SELFTEST FAILED")
        for f in failures:
            print(" -", f)
        return 1
    print("selftest ok: placeholders, banned, claims (match, boundary, never-claim exclusion, no ground truth), required, visible_only, slop, component scope, readability, sequence, cases mode, html rules (root-absolute links noted), render, skill, eval_results, markdown")
    return 0


# ----------------------------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd")
    ex = sub.add_parser("extract", help="write the text of one component")
    ex.add_argument("--spec", required=True)
    ex.add_argument("--target", required=True)
    ex.add_argument("--component", required=True)
    ex.add_argument("--out", required=True)
    ap.add_argument("--spec")
    ap.add_argument("--target")
    ap.add_argument("--ground-truth")
    ap.add_argument("--allow-file", action="append", default=[], help="extra allowlist text for claims (for example a case input)")
    ap.add_argument("--out")
    ap.add_argument("--md")
    ap.add_argument("--component", help="run only the checks scoped to this component")
    ap.add_argument("--render-dir", help="folder written by render.mjs; default: <target>/../render")
    ap.add_argument("--strict", action="store_true", help="exit 1 when the gate fails")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.cmd == "extract":
        return cmd_extract(args)
    if args.selftest:
        return selftest()
    if not (args.spec and args.target and args.out):
        ap.error("--spec, --target and --out are required (or --selftest, or the extract subcommand)")
    spec = load_spec(Path(args.spec))
    target = Path(args.target)
    gt = Path(args.ground_truth).read_text(encoding="utf-8", errors="replace") if args.ground_truth else None
    allow_text = "\n".join(Path(f).read_text(encoding="utf-8", errors="replace") for f in args.allow_file)
    render_dir = Path(args.render_dir) if args.render_dir else ((target if target.is_dir() else target.parent).parent / "render")
    report = run_all(spec, target, gt, allow_text, args.component, render_dir if render_dir.is_dir() else None)
    report["spec"] = str(args.spec)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    if args.md:
        Path(args.md).parent.mkdir(parents=True, exist_ok=True)
        Path(args.md).write_text(to_markdown(report), encoding="utf-8")
    s = report["summary"]
    print(f"{args.out}: gate {s['gate']} · pass {s['pass']} · fail {s['fail']} · warn {s['warn']} · not measured {s['not_measured']}"
          + (f" · required failed: {', '.join(s['required_failed'])}" if s["required_failed"] else "")
          + (f" · required not measured: {', '.join(s['required_not_measured'])}" if s["required_not_measured"] else ""))
    if args.strict and s["gate"] != "pass":
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
