#!/usr/bin/env python3
"""把备考包的 Markdown 源文件检查一遍，并生成一个离线可看、可打印的 HTML。

用法：
    python3 build_pack.py 备考包.md                      # 生成同名 .html
    python3 build_pack.py 备考包.md --sources 提纲.md 2024卷.txt
    python3 build_pack.py 笔记.md --note                 # 普通笔记，只排版不查押题字段

只用标准库。生成的 HTML 不含脚本，不引用外部文件。
源文件格式见 references/exam-pack.md。
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

CSS_PATH = Path(__file__).resolve().parent.parent / "assets" / "pack.css"
HOME = "https://github.com/realhansguo-ai/examdoomer"

# ---------------------------------------------------------------- LaTeX → MathML

GREEK = dict(
    alpha="α", beta="β", gamma="γ", delta="δ", epsilon="ϵ", varepsilon="ε", zeta="ζ", eta="η",
    theta="θ", vartheta="ϑ", iota="ι", kappa="κ", lambda_="λ", mu="μ", nu="ν", xi="ξ", pi="π",
    rho="ρ", sigma="σ", tau="τ", upsilon="υ", phi="ϕ", varphi="φ", chi="χ", psi="ψ", omega="ω",
    Gamma="Γ", Delta="Δ", Theta="Θ", Lambda="Λ", Xi="Ξ", Pi="Π", Sigma="Σ", Phi="Φ", Psi="Ψ",
    Omega="Ω", ell="ℓ", infty="∞", partial="∂", nabla="∇", emptyset="∅", varnothing="∅", hbar="ℏ",
)
GREEK["lambda"] = GREEK.pop("lambda_")
OPS = dict(
    times="×", cdot="⋅", div="÷", pm="±", mp="∓", le="≤", leq="≤", ge="≥", geq="≥", ne="≠", neq="≠",
    leqslant="⩽", geqslant="⩾", approx="≈", equiv="≡", sim="∼", simeq="≃", cong="≅", propto="∝",
    to="→", rightarrow="→", leftarrow="←", Rightarrow="⇒", Leftarrow="⇐", Leftrightarrow="⇔",
    leftrightarrow="↔", iff="⟺", implies="⟹", longrightarrow="⟶", mapsto="↦", uparrow="↑", downarrow="↓",
    cap="∩", cup="∪", subset="⊂", subseteq="⊆", supset="⊃", supseteq="⊇", setminus="∖", notin="∉",
    forall="∀", exists="∃", neg="¬", land="∧", lor="∨", wedge="∧", vee="∨", mid="∣", parallel="∥",
    perp="⊥", angle="∠", triangle="△", circ="∘", bullet="∙", ast="∗", star="⋆", oplus="⊕", otimes="⊗",
    ldots="…", cdots="⋯", dots="…", vdots="⋮", ddots="⋱", prime="′", therefore="∴", because="∵",
    ll="≪", gg="≫", colon=":", lbrace="{", rbrace="}", langle="⟨", rangle="⟩", lfloor="⌊", rfloor="⌋",
    lceil="⌈", rceil="⌉", vert="|", Vert="‖", rightleftharpoons="⇌", degree="°",
)
OPS["in"] = "∈"
BIG = dict(sum="∑", prod="∏", int="∫", iint="∬", iiint="∭", oint="∮", bigcup="⋃", bigcap="⋂")
FUNCS = set("sin cos tan cot sec csc arcsin arccos arctan sinh cosh tanh ln log lg exp det dim ker arg gcd deg Pr".split())
LIMFUNCS = {"lim": "lim", "max": "max", "min": "min", "sup": "sup", "inf": "inf",
            "limsup": "lim sup", "liminf": "lim inf"}
ACCENTS = {"hat": "^", "widehat": "^", "bar": "‾", "overline": "‾", "tilde": "~", "widetilde": "~",
           "vec": "→", "dot": "˙", "ddot": "¨"}
VARIANTS = {"mathrm": "normal", "mathbf": "bold", "boldsymbol": "bold-italic", "bm": "bold-italic",
            "mathbb": "bb", "mathcal": "cal", "mathit": "italic", "operatorname": "normal"}
SPACES = {",": "0.17em", ":": "0.22em", ";": "0.28em", "!": "-0.17em", " ": "0.3em",
          "quad": "1em", "qquad": "2em"}
BB = dict(C="ℂ", H="ℍ", N="ℕ", P="ℙ", Q="ℚ", R="ℝ", Z="ℤ")
CAL = dict(B="ℬ", E="ℰ", F="ℱ", H="ℋ", I="ℐ", L="ℒ", M="ℳ", R="ℛ")
ENVS = {"matrix": ("", ""), "pmatrix": ("(", ")"), "bmatrix": ("[", "]"), "vmatrix": ("|", "|"),
        "Vmatrix": ("‖", "‖"), "Bmatrix": ("{", "}"), "cases": ("{", ""), "aligned": ("", ""),
        "align": ("", ""), "align*": ("", ""), "array": ("", ""), "gathered": ("", "")}
UNARY_AFTER = {"\\" + n for n in "le leq ge geq ne neq approx to in times cdot left big Big implies Rightarrow equiv".split()} | {r"\\"}
TOKEN = re.compile(r"\\[a-zA-Z]+|\\.|\d+(?:\.\d+)?|\s+|.", re.S)


class MathError(ValueError):
    pass


def esc(text: str) -> str:
    return html.escape(text, quote=True)


class Tex:
    """覆盖课程考试常用写法的 LaTeX 子集；不认识的命令直接报错，不悄悄丢掉。"""

    def __init__(self, src: str, display: bool):
        self.toks = TOKEN.findall(src.strip())
        self.i = 0
        self.display = display

    def peek(self):
        while self.i < len(self.toks) and self.toks[self.i].isspace():
            self.i += 1
        return self.toks[self.i] if self.i < len(self.toks) else None

    def next(self):
        tok = self.peek()
        if tok is None:
            raise MathError("公式提前结束，检查花括号或命令参数")
        self.i += 1
        return tok

    def raw_group(self) -> str:
        if self.next() != "{":
            raise MathError("命令后面缺少 {…}")
        depth, out = 1, []
        while self.i < len(self.toks):
            tok = self.toks[self.i]
            self.i += 1
            if tok == "{":
                depth += 1
            elif tok == "}":
                depth -= 1
                if depth == 0:
                    return "".join(out)
            out.append(tok)
        raise MathError("花括号没有配对")

    def arg(self) -> str:
        if self.peek() == "{":
            self.next()
            body = self.row({"}"})
            self.next()
            return body
        return self.atom()

    def row(self, stops) -> str:
        items = []
        while True:
            tok = self.peek()
            if tok is None:
                if None not in stops:
                    raise MathError("缺少 " + " 或 ".join(sorted(stops)))
                break
            if tok in stops:
                break
            items.append(self.scripted())
        return "<mrow>" + "".join(items) + "</mrow>"

    def scripted(self) -> str:
        head = self.peek()
        base = "<mrow></mrow>" if head in ("^", "_") else self.atom()
        name = head[1:] if head.startswith("\\") else ""
        sub = sup = None
        primes = ""
        while True:
            tok = self.peek()
            if tok == "_" and sub is None:
                self.next()
                sub = self.arg()
            elif tok == "^" and sup is None:
                self.next()
                sup = self.arg()
            elif tok == "'":
                self.next()
                primes += "′"
            elif tok in (r"\limits", r"\nolimits"):
                self.next()
            else:
                break
        if primes:
            mark = f"<mo>{primes}</mo>"
            sup = mark if sup is None else f"<mrow>{mark}{sup}</mrow>"
        under = name in LIMFUNCS or name in ("underbrace", "overbrace") or (
            self.display and name in BIG and "int" not in name)
        if sub and sup:
            tag = "munderover" if under else "msubsup"
            return f"<{tag}>{base}{sub}{sup}</{tag}>"
        if sub:
            tag = "munder" if under else "msub"
            return f"<{tag}>{base}{sub}</{tag}>"
        if sup:
            tag = "mover" if under else "msup"
            return f"<{tag}>{base}{sup}</{tag}>"
        return base

    def delim(self) -> str:
        tok = self.next()
        if tok == ".":
            return ""
        if tok in (r"\{", r"\}"):
            return tok[1]
        if tok == r"\|":
            return "‖"
        if tok.startswith("\\"):
            if tok[1:] in OPS:
                return OPS[tok[1:]]
            raise MathError(f"不认识的括号 {tok}")
        return tok

    def atom(self) -> str:
        tok = self.next()
        if tok == "{":
            body = self.row({"}"})
            self.next()
            return body
        if tok in ("}", "&"):
            raise MathError(f"多余的 {tok}")
        if tok[0].isdigit():
            return f"<mn>{tok}</mn>"
        if not tok.startswith("\\"):
            if tok.isascii() and tok.isalpha():
                return f"<mi>{tok}</mi>"
            if tok in "()[]|/":
                return f'<mo stretchy="false">{tok}</mo>'
            if tok in "+-":
                before = next((t for t in reversed(self.toks[:self.i - 1]) if not t.isspace()), None)
                unary = before is None or before in "=<>([{,;:&|^_+-*/" or before in UNARY_AFTER
                form = ' form="prefix"' if unary else ""
                return f"<mo{form}>{'−' if tok == '-' else '+'}</mo>"
            if tok == "~":
                return '<mspace width="0.3em"/>'
            if tok in "=<>,.:;!*%":
                return f"<mo>{esc(tok)}</mo>"
            return f"<mtext>{esc(tok)}</mtext>"
        name = tok[1:]
        if name in GREEK:
            normal = ' mathvariant="normal"' if name[0].isupper() or name in ("infty", "partial", "nabla") else ""
            return f"<mi{normal}>{GREEK[name]}</mi>"
        if name in OPS:
            return f"<mo>{esc(OPS[name])}</mo>"
        if name in BIG:
            return f"<mo>{BIG[name]}</mo>"
        if name in FUNCS:
            word = f"<mi>{name}</mi>"
            return word if self.peek() in ("^", "_", "(", None) else f'<mrow>{word}<mspace width="0.12em"/></mrow>'
        if name in LIMFUNCS:
            return f"<mo>{LIMFUNCS[name]}</mo>"
        if name in SPACES:
            return f'<mspace width="{SPACES[name]}"/>'
        if name in ("{", "}", "%", "$", "#", "&", "_"):
            return f'<mo stretchy="false">{esc(name)}</mo>'
        if name == "|":
            return "<mo>‖</mo>"
        if name in ("frac", "dfrac", "tfrac", "cfrac"):
            top, bottom = self.arg(), self.arg()
            frac = f"<mfrac>{top}{bottom}</mfrac>"
            return f'<mstyle displaystyle="true">{frac}</mstyle>' if name == "dfrac" else frac
        if name in ("binom", "dbinom", "tbinom"):
            top, bottom = self.arg(), self.arg()
            return f'<mrow><mo>(</mo><mfrac linethickness="0">{top}{bottom}</mfrac><mo>)</mo></mrow>'
        if name == "sqrt":
            if self.peek() == "[":
                self.next()
                index = self.row({"]"})
                self.next()
                return f"<mroot>{self.arg()}{index}</mroot>"
            return f"<msqrt>{self.arg()}</msqrt>"
        if name in ("text", "textbf", "mbox", "textrm"):
            return f"<mtext>{esc(self.raw_group())}</mtext>"
        if name in VARIANTS:
            return self.variant(name)
        if name in ACCENTS:
            stretchy = "true" if name.startswith(("wide", "over")) else "false"
            if name in ("bar", "overline"):  # accent 写法在 Chrome 里会贴住字母
                return f'<mover>{self.arg()}<mo stretchy="{stretchy}">‾</mo></mover>'
            return f'<mover accent="true">{self.arg()}<mo stretchy="{stretchy}">{ACCENTS[name]}</mo></mover>'
        if name == "underline":
            return f"<munder>{self.arg()}<mo>_</mo></munder>"
        if name == "underbrace":
            return f"<munder>{self.arg()}<mo>⏟</mo></munder>"
        if name == "overbrace":
            return f"<mover>{self.arg()}<mo>⏞</mo></mover>"
        if name in ("overset", "underset", "stackrel"):
            mark, base = self.arg(), self.arg()
            tag = "munder" if name == "underset" else "mover"
            return f"<{tag}>{base}{mark}</{tag}>"
        if name in ("xrightarrow", "xlongequal"):
            sign = "→" if name == "xrightarrow" else "="
            return f'<mover><mo stretchy="true" minsize="2em">{sign}</mo>{self.arg()}</mover>'
        if name == "boxed":
            return f'<mrow class="boxed">{self.arg()}</mrow>'
        if name == "not":
            return self.atom().replace("</mo>", "̸</mo>", 1)
        if name == "left":
            left = self.delim()
            body = self.row({r"\right"})
            self.next()
            right = self.delim()
            return (f'<mrow><mo stretchy="true">{esc(left)}</mo>{body}'
                    f'<mo stretchy="true">{esc(right)}</mo></mrow>')
        if name in ("big", "Big", "bigg", "Bigg", "bigl", "bigr", "Bigl", "Bigr", "biggl", "biggr"):
            size = "2.2em" if name.startswith("bigg") else "1.7em" if name.startswith("Big") else "1.3em"
            return f'<mo stretchy="true" minsize="{size}" maxsize="{size}">{esc(self.delim())}</mo>'
        if name in ("displaystyle", "textstyle", "nonumber", "notag"):
            return ""
        if name == "begin":
            return self.env()
        raise MathError(f"不支持的命令 {tok}，请换成常用写法")

    def variant(self, name: str) -> str:
        text = self.raw_group().strip() if self.peek() == "{" else self.next()
        kind = VARIANTS[name]
        if "\\" in text:
            return f'<mrow class="v-{kind}">{Tex(text, self.display).row({None})}</mrow>'
        if kind in ("bb", "cal"):
            special, start = (BB, 0x1D538) if kind == "bb" else (CAL, 0x1D49C)
            return "<mi>" + "".join(
                special.get(c, chr(start + ord(c) - 65) if "A" <= c <= "Z" else c) for c in text) + "</mi>"
        if kind == "normal":
            return f'<mi mathvariant="normal">{esc(text)}</mi>'
        return f'<mi class="v-{kind}">{esc(text)}</mi>'

    def env(self) -> str:
        name = self.raw_group()
        if name not in ENVS:
            raise MathError(f"不支持的环境 {name}")
        if name == "array" and self.peek() == "{":
            self.raw_group()
        rows, cells = [], []
        while True:
            cells.append(self.row({"&", r"\\", r"\end"}))
            tok = self.next()
            if tok == "&":
                continue
            rows.append(cells)
            cells = []
            if tok == r"\end":
                self.raw_group()
                break
        if rows and rows[-1] == ["<mrow></mrow>"]:
            rows.pop()
        body = "".join("<mtr>" + "".join(f"<mtd>{c}</mtd>" for c in r) + "</mtr>" for r in rows)
        klass = "al" if name.startswith("align") else "cs" if name == "cases" else "mx"
        style = ' displaystyle="true"' if klass == "al" else ""
        left, right = ENVS[name]
        opening = f'<mo stretchy="true">{left}</mo>' if left else ""
        closing = f'<mo stretchy="true">{right}</mo>' if right else ""
        return f'<mrow>{opening}<mtable class="{klass}"{style}>{body}</mtable>{closing}</mrow>'


BREAKS = {"=", "<", ">"} | {"\\" + n for n in "le leq ge geq ne neq approx Rightarrow to".split()}


def pieces(src: str):
    """把长的行内公式在最外层的等号、不等号前切开，手机上才能换行。"""
    out, depth = [""], 0
    for token in TOKEN.findall(src):
        if token in ("{", "(", "[") or token in ("\\left", "\\begin"):
            depth += 1
        elif token in ("}", ")", "]") or token in ("\\right", "\\end"):
            depth -= 1
        if depth == 0 and token in BREAKS and out[-1].strip() and out[-1].strip() not in BREAKS:
            out.append("")
        out[-1] += token
    return out if depth == 0 else [src]


def math(src: str, display: bool = False) -> str:
    body = Tex(src, display).row({None})
    mode = ' display="block"' if display else ""
    return f'<math xmlns="http://www.w3.org/1998/Math/MathML"{mode}>{body}</math>'


# ---------------------------------------------------------------- Markdown

FIELD_NAMES = "题目|题干|依据|考法|拿分|易错|把握|变式答案|变式|答案|得分点|示范|结果"
FIELD = re.compile(rf"^(?:\*\*)?({FIELD_NAMES})(?:\*\*)?[：:](?:\*\*)?\s*(.*)$")
HEAD = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
POINTS = re.compile(r"[（(]\s*(?:共\s*)?(\d+(?:\.\d+)?)\s*分\s*[)）]")
ITEM = re.compile(r"^(\s*)([-*+]|\d+[.、)])\s+(.*)$")
PAPER_TITLES = ("押题卷", "保底题", "模拟卷")
CARD_TITLES = ("速记", "考前速记")


def squash(text: str) -> str:
    return re.sub(r"[\s*_`#>|]+", "", text)


class Report:
    def __init__(self):
        self.errors, self.warnings = [], []

    def error(self, where, msg):
        self.errors.append(f"{where}：{msg}")

    def warn(self, where, msg):
        self.warnings.append(f"{where}：{msg}")


class Renderer:
    def __init__(self, report: Report, today: dt.date):
        self.report = report
        self.today = today
        self.where = "正文"
        self.card = 0

    def math(self, src, display=False):
        try:
            if display or len(src) < 24:
                return math(src, display)
            return "<wbr>".join(math(part) for part in pieces(src))
        except MathError as exc:
            self.report.error(self.where, f"公式 {src.strip()[:50]} 有问题，{exc}")
            return f"<code>{esc(src)}</code>"

    def inline(self, text: str) -> str:
        slots = []

        def keep(markup):
            slots.append(markup)
            return f"\x00{len(slots) - 1}\x00"

        text = re.sub(r"`([^`]+)`", lambda m: keep(f"<code>{esc(m.group(1))}</code>"), text)
        text = text.replace(r"\$", keep("$"))
        text = re.sub(r"\$\$(.+?)\$\$", lambda m: keep(self.math(m.group(1), True)), text)
        text = re.sub(r"\$([^$]+)\$", lambda m: keep(self.math(m.group(1))), text)
        if "$" in text:
            self.report.error(self.where, f"有没配对的 $：{text.strip()[:40]}")
        text = esc(text)
        # “作业 7-3”这样的编号不在连字符处断行
        text = re.sub(r"(?<![\w/.(-])(\d{1,2})-(\d{1,2})(?![\w/.-])", r'<span class="nb">\1-\2</span>', text)
        text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
        text = re.sub(r"\s*[＿_]{3,}\s*([，。；、）]?)", r'<span class="nb"><span class="gap"></span>\1</span>', text)
        text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+|#[^)\s]+|[^):\s]+)\)", r'<a href="\2">\1</a>', text)
        # 公式后为兼容 Markdown 留的空格，遇到全角标点时去掉
        text = re.sub(r"(\x00\d+\x00) +(?=[，。；：、）？！])", r"\1", text)
        def put(match):
            """括号和标点跟着公式走，不单独留在行尾或落到下一行开头。"""
            before, markup, after = match.group(1), slots[int(match.group(2))], match.group(3)
            if not before and not after:
                return markup
            parts = markup.split("<wbr>")
            parts[0] = before + parts[0]
            parts[-1] += after
            return "<wbr>".join(f'<span class="nb">{part}</span>' for part in parts)

        return re.sub(r"([（“]?)\x00(\d+)\x00([，。；：、）？！”]*)", put, text)

    def svg(self, src: str) -> str:
        try:
            root = ET.fromstring(src.strip())
        except ET.ParseError as exc:
            self.report.error(self.where, f"SVG 解析不了（{exc}）")
            return ""
        for node in root.iter():
            tag = str(node.tag).split("}")[-1].lower()
            bad = [k for k, v in node.attrib.items()
                   if k.lower().startswith("on") or ("href" in k.lower() and not v.startswith("#"))]
            if tag in ("script", "foreignobject", "image", "style") or bad:
                self.report.error(self.where, "SVG 里不能有脚本、样式表、外部图片或链接")
                return ""
        if "viewBox" not in root.attrib:
            self.report.error(self.where, "SVG 缺少 viewBox，手机上会显示不全")
        return f'<figure class="fig">{src.strip()}</figure>'

    @staticmethod
    def cells(line):
        guarded = re.sub(r"\$[^$]*\$", lambda m: m.group(0).replace("|", "\x01"), line.strip().strip("|"))
        return [c.strip().replace("\x01", "|") for c in re.split(r"(?<!\\)\|", guarded)]

    def table(self, rows, kind="") -> str:
        head = self.cells(rows[0])
        body = [self.cells(r) for r in rows[2:]]
        for row in body:
            if len(row) != len(head):
                self.report.error(self.where, f"表格这一行列数对不上：{' | '.join(row)[:50]}")
        if kind == "heat":
            return self.heat(head, body)
        if kind == "cards" and len(head) == 2:
            return self.cards(body)
        out = "".join(f"<th>{self.inline(c)}</th>" for c in head)
        lines = []
        for row in body:
            today = ' class="today"' if kind == "route" and is_today(row[0], self.today) else ""
            lines.append(f"<tr{today}>" + "".join(
                f'<td{" class=nb" if len(c) <= 6 else ""}>{self.inline(c)}</td>' for c in row) + "</tr>")
        return (f'<div class="scroll"><table class="{kind}"><thead><tr>{out}</tr></thead>'
                f"<tbody>{''.join(lines)}</tbody></table></div>")

    def cards(self, body) -> str:
        """两列表做成速记卡：先看左边自己说，点一下才露出右边。打印时两边都在。"""
        out = ""
        for row in body:
            self.card += 1
            out += (f'<li><input class="tick" type="checkbox" id="c{self.card}"><label for="c{self.card}">'
                    f"<b>{self.inline(row[0])}</b><span>{self.inline(row[-1])}</span></label></li>")
        return f'<ul class="cards">{out}</ul>'

    def heat(self, head, body) -> str:
        def score(cell):
            return sum(float(n) for n in re.findall(r"(\d+(?:\.\d+)?)\s*分", cell))

        years = [i for i, c in enumerate(head) if i and not c.startswith("今年")]
        peak = max([score(row[i]) for row in body for i in years if i < len(row)] + [1])
        out = "".join(f'<th class="bet">{self.inline(c)}</th>' if c.startswith("今年") else
                      f"<th>{self.inline(c)}</th>" for c in head)
        lines = []
        for row in body:
            short = ' class="nb"' if len(row[0]) <= 6 else ""
            cells = [f'<th scope="row"{short}>{self.inline(row[0])}</th>']
            for col, cell in enumerate(row[1:], 1):
                cell = re.sub(r"(\d) +分", "\\1\u00a0分", cell)
                value = score(cell)
                if col < len(head) and head[col].startswith("今年"):
                    cells.append(f'<td class="bet">{self.inline(cell)}</td>')
                elif value:
                    level = min(5, max(1, round(value / peak * 5)))
                    cells.append(f'<td class="h{level}">{self.inline(cell)}</td>')
                elif re.match(r"★+(?:[\s/（(、，]|$)", cell):
                    cells.append(f'<td class="stars">{self.inline(cell)}</td>')
                else:
                    empty = ' class="none"' if cell in ("", "—", "-", "–", "无") else ""
                    cells.append(f"<td{empty}>{self.inline(cell)}</td>")
            lines.append("<tr>" + "".join(cells) + "</tr>")
        return (f'<div class="scroll"><table class="heat"><thead><tr>{out}</tr></thead>'
                f"<tbody>{''.join(lines)}</tbody></table></div>")

    def items(self, lines) -> str:
        first = ITEM.match(lines[0])
        base, tag = len(first.group(1)), "ul" if first.group(2) in "-*+" else "ol"
        groups = []
        for line in lines:
            match = ITEM.match(line)
            if match and len(match.group(1)) <= base:
                groups.append([match.group(3)])
            else:
                groups[-1].append(line)
        out = []
        for group in groups:
            nested = group[1:]
            at = next((i for i, l in enumerate(nested) if ITEM.match(l)), len(nested))
            text = "<br>".join(self.inline(l.strip()) for l in [group[0]] + nested[:at])
            out.append(f"<li>{text}{self.items(nested[at:]) if at < len(nested) else ''}</li>")
        return f"<{tag}>{''.join(out)}</{tag}>"

    def blocks(self, lines, table_kind="") -> str:
        out, i = [], 0
        while i < len(lines):
            line = lines[i]
            bare = line.strip()
            if not bare:
                i += 1
                continue
            if bare.startswith("```"):
                lang, j = bare[3:].strip(), i + 1
                while j < len(lines) and not lines[j].strip().startswith("```"):
                    j += 1
                if j >= len(lines):
                    self.report.error(self.where, "代码块没有结束的 ```")
                body = "\n".join(lines[i + 1:j])
                out.append(self.svg(body) if lang == "svg" else f"<pre><code>{esc(body)}</code></pre>")
                i = j + 1
            elif bare == "$$":
                j = i + 1
                while j < len(lines) and lines[j].strip() != "$$":
                    j += 1
                if j >= len(lines):
                    self.report.error(self.where, "块级公式没有结束的 $$")
                out.append('<div class="eq">' + self.math("\n".join(lines[i + 1:j]), True) + "</div>")
                i = j + 1
            elif bare.startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:|-]+\|?\s*$", lines[i + 1]):
                j = i
                while j < len(lines) and lines[j].strip().startswith("|"):
                    j += 1
                out.append(self.table(lines[i:j], table_kind))
                i = j
            elif bare.startswith(">"):
                j = i
                while j < len(lines) and lines[j].strip().startswith(">"):
                    j += 1
                inner = [re.sub(r"^\s*>\s?", "", l) for l in lines[i:j]]
                out.append(f"<blockquote>{self.blocks(inner)}</blockquote>")
                i = j
            elif HEAD.match(bare):
                match = HEAD.match(bare)
                level = len(match.group(1))
                out.append(f"<h{level}>{self.inline(match.group(2))}</h{level}>")
                i += 1
            elif re.match(r"^(-{3,}|\*{3,})$", bare):
                out.append("<hr>")
                i += 1
            elif ITEM.match(line):
                j = i
                while j < len(lines) and lines[j].strip() and (
                        ITEM.match(lines[j]) or lines[j].startswith((" ", "\t"))):
                    j += 1
                out.append(self.items(lines[i:j]))
                i = j
            else:
                j = i
                while j < len(lines) and lines[j].strip() and not (
                        j > i and (lines[j].strip().startswith(("|", ">", "```", "#")) or
                                   lines[j].strip() == "$$" or ITEM.match(lines[j]))):
                    j += 1
                out.append("<p>" + "<br>".join(self.inline(l.strip()) for l in lines[i:j]) + "</p>")
                i = j
        return "".join(out)


def is_today(cell: str, today: dt.date) -> bool:
    match = re.search(r"(\d{1,2})\s*[/月-]\s*(\d{1,2})(?!\d)", re.sub(r"\d{4}[-/年]", "", cell))
    return bool(match) and (int(match.group(1)), int(match.group(2))) == (today.month, today.day)


def split_heads(lines, level):
    """按指定级别的标题切开；代码块里的 # 不算标题。返回 (开头, [(标题, 内容)…])。"""
    head, parts, fence = [], [], False
    for line in lines:
        if line.strip().startswith("```"):
            fence = not fence
        match = None if fence else HEAD.match(line)
        if match and len(match.group(1)) == level:
            parts.append((match.group(2), []))
        elif parts:
            parts[-1][1].append(line)
        else:
            head.append(line)
    return head, parts


def split_fields(lines):
    stem, fields, current, fence = [], {}, None, False
    for line in lines:
        if line.strip().startswith("```"):
            fence = not fence
        match = None if fence else FIELD.match(line.strip())
        if match:
            current = match.group(1)
            if current in ("题目", "题干"):
                stem.append(match.group(2))
                current = None
                continue
            fields.setdefault(current, [])
            if match.group(2):
                fields[current].append(match.group(2))
        elif current:
            fields[current].append(line)
        else:
            stem.append(line)
    return stem, fields


def num(value: float) -> str:
    return str(int(value)) if value == int(value) else f"{value:g}"


# ---------------------------------------------------------------- 备考包

class Pack:
    def __init__(self, meta, title, lead, sections, today, sources):
        self.meta, self.title, self.lead, self.sections = meta, title, lead, sections
        self.today, self.sources = today, sources
        self.report = Report()
        self.r = Renderer(self.report, today)
        self.done = []

    def quote_check(self, where, text):
        """依据里引号内的原话，能在材料文本里逐字找到才算数。"""
        if not self.sources:
            return
        for quote in re.findall(r"“([^”]{4,})”", text):
            parts = [squash(p) for p in re.split(r"…+|\.\.\.", quote) if squash(p)]
            if not all(p in self.sources for p in parts):
                self.report.error(where, f"材料里找不到这句原话：“{quote}”。核对原文，或去掉引号改成转述")

    def star(self, title, lines):
        where = self.r.where = f"重点「{title}」"
        stem, fields = split_fields(lines)
        level = title.count("★")
        name = title.replace("★", "").strip()
        basis = "\n".join(fields.get("依据", []))
        if not basis.strip():
            self.report.error(where, "没写依据")
        self.quote_check(where, basis)
        if "必考" in name + basis and "“" not in basis:
            self.report.error(where, "写了“必考”，但依据里没有老师或考纲的原话")
        rows = "".join(
            f"<dt>{label}</dt><dd>{self.r.blocks(fields[key])}</dd>"
            for key, label in (("考法", "会怎么考"), ("拿分", "怎么拿分"), ("易错", "最容易丢分"))
            if key in fields)
        why = f'<div class="pen">{self.r.blocks(fields["依据"])}</div>' if "依据" in fields else ""
        return (f'<article class="point s{level}"><h3><span class="star">{"★" * level}</span>'
                f"{self.r.inline(name)}</h3>{why}{self.r.blocks(stem)}"
                f"{'<dl>' + rows + '</dl>' if rows else ''}</article>")

    def question(self, heading, lines, qid, strict):
        where = self.r.where = f"第 {heading[:16]} 题"
        stem, fields = split_fields(lines)
        match = POINTS.search(heading)
        points = float(match.group(1)) if match else 0
        label = POINTS.sub("", heading).strip().rstrip(".、")
        if not match:
            self.report.error(where, "标题里没写分值，例如“#### 1（15 分）”")
        if not "".join(stem).strip():
            self.report.error(where, "没有题干。题干写在标题下面，不要写进标题")
        for need in ("依据", "把握", "答案"):
            if not "".join(fields.get(need, [])).strip():
                self.report.error(where, f"缺少“{need}：”")
        basis = "\n".join(fields.get("依据", []))
        self.quote_check(where, basis)
        sure = "".join(fields.get("把握", [])).strip()[:1]
        if sure and sure not in "高中低":
            self.report.error(where, "把握只能写高、中、低")
        if sure == "高" and "经验推测" in basis:
            self.report.error(where, "依据是经验推测，把握不能写高")
        if strict and points >= 10 and "变式" not in fields:
            self.report.error(where, "10 分以上的题要附一个变式")
        if "得分点" in fields:
            gained = [float(p) for line in fields["得分点"] for p in POINTS.findall(line)]
            if gained and points and abs(sum(gained) - points) > 0.01:
                self.report.error(where, f"得分点加起来是 {num(sum(gained))} 分，题目是 {num(points)} 分")
        elif points >= 6:
            self.report.error(where, "6 分以上的题要写得分点")

        mark = ""
        if "结果" in fields:
            text = "\n".join(fields["结果"]).strip()
            got = re.match(r"(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)[\s，,；;。]*(.*)", text, re.S)
            if got:
                self.done.append((float(got.group(1)), points))
                if points and (float(got.group(2)) != points or float(got.group(1)) > points):
                    self.report.error(where, f"结果写的是 {got.group(1)}/{got.group(2)}，这道题满分 {num(points)} 分")
                note = self.r.blocks(got.group(3).split("\n")) if got.group(3).strip() else ""
                mark = f'<div class="graded"><span class="score">{got.group(1)}</span>{note}</div>'
            else:
                self.report.error(where, "结果要写成“结果：11/15 漏了……”")

        panel = ""
        for key, name in (("答案", "答案"), ("得分点", "得分点"), ("易错", "最容易丢分"),
                          ("变式", "换个问法再来一次"), ("变式答案", "变式的答案")):
            if key in fields:
                panel += f'<section class="f-{key}"><h5>{name}</h5>{self.r.blocks(fields[key])}</section>'
        demo = ""
        if "示范" in fields:
            demo = f'<section class="demo"><h5>先看一道示范</h5>{self.r.blocks(fields["示范"])}</section>'
        why = ""
        if basis.strip():
            chip = f'<span class="sure sure-{sure}">把握{sure}</span>' if sure and sure in "高中低" else ""
            why = f'<div class="pen why">{chip}{self.r.blocks(fields["依据"])}</div>'
        score = f'<span class="pts">（{num(points)} 分）</span>' if points else ""
        return points, (
            f'<article class="q">{demo}<div class="stem"><b class="no">{self.r.inline(label)}.</b>{score}'
            f"{self.r.blocks(stem)}</div>{mark}{why}"
            f'<input class="tick" type="checkbox" id="{qid}"><label class="open" for="{qid}">'
            f'<span class="on">看答案和得分点</span><span class="off">收起答案</span></label>'
            f'<div class="ans">{panel}</div></article>')

    def original(self, heading, lines, qid):
        """老师出过的原题：题干露出来，解答折起来。"""
        where = self.r.where = f"原题「{heading[:16]}」"
        stem, fields = split_fields(lines)
        if not "".join(stem).strip():
            self.report.error(where, "没有题干")
        if not "".join(fields.get("答案", [])).strip():
            self.report.error(where, "缺少“答案：”")
        self.quote_check(where, "\n".join(fields.get("依据", [])))
        why = f'<div class="pen">{self.r.blocks(fields["依据"])}</div>' if "依据" in fields else ""
        panel = "".join(f'<section class="f-{key}"><h5>{name}</h5>{self.r.blocks(fields[key])}</section>'
                        for key, name in (("答案", "解答"), ("易错", "最容易丢分")) if key in fields)
        return (f'<article class="plain origin"><h3>{self.r.inline(heading)}</h3>{why}'
                f'<div class="stem">{self.r.blocks(stem)}</div>'
                f'<input class="tick" type="checkbox" id="{qid}"><label class="open" for="{qid}">'
                f'<span class="on">看解答</span><span class="off">收起解答</span></label>'
                f'<div class="ans">{panel}</div></article>')

    def paper(self, title, lines, index):
        strict = title.startswith(("押题卷", "模拟卷"))
        intro, groups = split_heads(lines, 3)
        body, ledger = "", []
        for g, (name, content) in enumerate(groups):
            note, questions = split_heads(content, 4)
            before, total, inner = len(self.done), 0, ""
            for q, (heading, qlines) in enumerate(questions):
                points, markup = self.question(heading, qlines, f"a{index}-{g}-{q}", strict)
                total += points
                inner += markup
            self.r.where = f"大题「{name}」"
            stated = re.search(r"共\s*(\d+(?:\.\d+)?)\s*分", name)
            if questions and stated and abs(float(stated.group(1)) - total) > 0.01:
                self.report.error(self.r.where, f"标题写共 {stated.group(1)} 分，小题加起来是 {num(total)} 分")
            if not questions:
                self.report.error(self.r.where, "下面没有题目。每道题用“#### 题号（分值）”开头")
            got = self.done[before:]
            ledger.append((re.split(r"[、.．\s]", name)[0][:3], total,
                           [sum(x) for x in zip(*got)] if got else None))
            body += f"<h3>{self.r.inline(name)}</h3>{self.r.blocks(note)}{inner}"
        full = sum(t for _, t, _ in ledger)
        declared = re.sub(r"[^\d.]", "", self.meta.get("full", ""))
        if strict and declared and abs(float(declared) - full) > 0.01:
            self.report.error(title, f"整卷加起来是 {num(full)} 分，满分写的是 {declared}")
        self.r.where = title
        if strict:
            def mark(got, whole):
                """只批了一部分时写成 15/36，免得看成 100 分里只得了 15 分。"""
                if not got:
                    return ""
                return num(got[0]) if abs(got[1] - whole) < 0.01 else f"{num(got[0])}/{num(got[1])}"

            graded = [g for _, _, g in ledger if g]
            total = mark([sum(x) for x in zip(*graded)] if graded else None, full)
            head = (
                f'<header class="cover"><p class="exam">{esc(self.meta.get("course", ""))}</p>'
                f'<h2 id="s{index}">{self.r.inline(title)}</h2>'
                f'<p class="rules">{esc(self.meta.get("format", ""))}</p>'
                '<p class="blank"><span>姓名</span><span>学号</span><span>用时</span></p>'
                "<table><tr><th>题号</th>" + "".join(f"<td>{esc(n)}</td>" for n, _, _ in ledger) + "<td>总分</td></tr>"
                "<tr><th>满分</th>" + "".join(f"<td>{num(t)}</td>" for _, t, _ in ledger) + f"<td>{num(full)}</td></tr>"
                "<tr><th>得分</th>"
                + "".join(f'<td class="red">{mark(g, t)}</td>' for _, t, g in ledger)
                + f'<td class="red">{total}</td></tr></table></header>')
        else:
            head = f'<h2 id="s{index}">{self.r.inline(title)}</h2>'
        return f'<section class="paper{" sealed" if strict else ""}">{head}{self.r.blocks(intro)}{body}</section>'

    def countdown(self):
        raw = self.meta.get("exam", "")
        match = re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})(?:[ T]+(\d{1,2}:\d{2}))?", raw)
        if not match:
            return f'<div class="count"><p><b class="word">待定</b></p><span>{esc(raw.replace("待定", "").strip()) or "考试日期还不知道"}</span></div>'
        date = dt.date(int(match.group(1)), int(match.group(2)), int(match.group(3)))
        left = (date - self.today).days
        when = f"{date.month} 月 {date.day} 日 周{'一二三四五六日'[date.weekday()]} {match.group(4) or ''}".strip()
        if left > 1:
            big = f"<b>{left}</b><i>天后开考</i>"
        elif left >= 0:
            big = f'<b class="word">{"明天" if left else "今天"}</b><i>开考</i>'
        else:
            big = '<b class="word">已考完</b>'
        return f'<div class="count"><p>{big}</p><span>{esc(when)}</span></div>'

    def reverse(self, lines, index):
        """逆向报告：第一屏上能单独截图的一块，每条发现都带凭据。"""
        where = self.r.where = "逆向报告"
        rows = [l for l in lines if l.strip().startswith("|")][2:]
        out = ""
        for line in rows:
            cells = self.r.cells(line)
            if len(cells) != 3:
                self.report.error(where, f"每行要有三格：逆向出什么｜发现｜凭据。这行不对：{line.strip()[:40]}")
                continue
            big, finding, proof = cells
            if not (big and finding and proof):
                self.report.error(where, f"三格都要填，没有凭据就不写进来：{line.strip()[:40]}")
            if "经验推测" in proof:
                self.report.error(where, "只收能翻回材料查到的发现，经验推测不要写进来")
            if sum(1 if c.isascii() else 2 for c in big) > 8:
                self.report.error(where, f"第一格太长，最多 4 个汉字或 8 个数字字母：“{big}”")
            for name, cell, limit in (("发现", finding, 30), ("凭据", proof, 45)):
                size = len(re.sub(r"[\s*$]", "", cell))
                if size > limit:
                    self.report.error(where, f"“{big}”的{name}有 {size} 字，最多 {limit} 字，手机截图才放得下")
            self.quote_check(where, finding + proof)
            out += (f"<li><b>{self.r.inline(big)}</b><div><p>{self.r.inline(finding)}</p>"
                    f'<p class="proof">{self.r.inline(proof)}</p></div></li>')
        if not 3 <= len(rows) <= 5:
            self.report.error(where, f"写了 {len(rows)} 条，要 3—5 条。凑不出 3 条就删掉这一节")
        return (f'<section class="reverse"><header><h2 id="s{index}">逆向报告</h2><span>考试终结者.skill</span></header>'
                f"<ol>{out}</ol></section>")

    def build(self):
        self.r.where = "标题"
        if not self.title:
            self.report.error("标题", "第一行大标题要写最重要的一句发现")
        elif len(self.title) > 40:
            self.report.warn("标题", f"大标题 {len(self.title)} 个字，超过 40 字手机上会占满一屏")
        for key in ("course", "format", "basis"):
            if not self.meta.get(key):
                self.report.error("文件头", f"缺少 {key}")
        parts, nav, papers = [], [], 0
        for index, (title, lines) in enumerate(self.sections, 1):
            self.r.where = title
            nav.append(f'<a href="#s{index}">{esc(re.split("[：（]", title)[0])}</a>')
            if title == "逆向报告":
                if index != 1:
                    self.report.error(title, "要放在大标题后面、其他各节前面")
                parts.append(("reverse", self.reverse(lines, index)))
                continue
            if title.startswith(PAPER_TITLES):
                papers += 1
                parts.append(("paper", self.paper(title, lines, index)))
                continue
            kind = ("heat" if title.startswith(("出题规律", "老师在强调")) else
                    "cards" if title.startswith(CARD_TITLES) else
                    "route" if re.search("路线|时间表|安排", title) else "")
            intro, subs = split_heads(lines, 3)
            inner = self.r.blocks(intro, kind)
            for n, (name, content) in enumerate(subs):
                if title.startswith("原题"):
                    inner += self.original(name, content, f"o{index}-{n}")
                elif name.startswith("★"):
                    inner += self.star(name, content)
                else:
                    self.r.where = name
                    inner += (f'<article class="plain"><h3>{self.r.inline(name)}</h3>'
                              f"{self.r.blocks(content, kind)}</article>")
            klass = {"heat": "first", "route": "part route-box", "cards": "part card-box"}.get(kind, "part")
            if kind == "cards":
                inner = '<p class="hint">先看左边，自己说一遍，再点开对答案。</p>' + inner
            parts.append((kind, f'<section class="{klass}"><h2 id="s{index}">{self.r.inline(title)}</h2>{inner}</section>'))
        if not papers:
            self.report.error("全文", "没有“## 押题卷”或“## 保底题”")
        self.r.where = "文件头"
        rows = (("看过", "basis"), ("没看到", "missing"), ("假设", "assume"))
        seen = "".join(f"<li><b>{label}</b><span>{self.r.inline(self.meta[key])}</span></li>"
                       for label, key in rows if self.meta.get(key))
        progress = ""
        if self.done:
            got, full = sum(s for s, _ in self.done), sum(p for _, p in self.done)
            progress = (f'<p class="progress">已批改 {len(self.done)} 题，拿到 <b>{num(got)}</b> 分，'
                        f"满分 {num(full)} 分。丢分的地方用红笔写在题目下面。</p>")
        self.r.where = "标题"
        finding = re.sub(r"<strong>([^<]{1,10})</strong>", r'<strong class="keep">\1</strong>', self.r.inline(self.title))
        hero = (
            f'<header class="hero"><div class="top"><p class="course">{esc(self.meta.get("course", ""))}'
            f'<small>{esc(self.meta.get("format", ""))}</small></p>{self.countdown()}</div>'
            f"<h1>{finding}</h1>{self.r.blocks(self.lead)}{progress}</header>")
        first = ""
        for kind in ("reverse", "heat"):
            if parts and parts[0][0] == kind:
                first += parts.pop(0)[1]
        body = (f'{hero}{first}<ul class="seen">{seen}</ul><nav>{"".join(nav)}</nav>'
                + "".join(markup for _, markup in parts))
        return page(self.meta.get("course", "") + " 备考包", body, self.today, True)


def page(title, body, today, pack):
    css = CSS_PATH.read_text(encoding="utf-8")
    toggle = ('<input class="tick" type="checkbox" id="all"><label class="all" for="all">'
              '<span class="on">显示全部答案</span><span class="off">隐藏全部答案</span></label>') if pack else ""
    note = ("<p>押题依据上面列出的材料推断，不保证押中。直接打印是一张没有答案的卷子；"
            "先点“显示全部答案”再打印，会带上答案。</p>") if pack else ""
    return (
        '<!DOCTYPE html>\n<html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{esc(title)}</title><style>\n{css}\n</style></head><body>{toggle}<main>{body}</main>"
        f"<footer>{note}<p>{today.year} 年 {today.month} 月 {today.day} 日更新 · "
        f'<a href="{HOME}">考试终结者.skill</a> 生成'
        f'{"，帮到你的话，点个 ⭐ 让更多同学看到" if pack else ""}</p></footer></body></html>\n')


def read_source(path: Path):
    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    meta = {}
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if match:
        for line in match.group(1).split("\n"):
            pair = re.match(r"^([A-Za-z_]+)\s*:\s*(.*)$", line)
            if pair:
                meta[pair.group(1)] = pair.group(2).strip().strip("\"'")
        text = text[match.end():]
    return meta, text


def main() -> int:
    parser = argparse.ArgumentParser(description="检查备考包并生成 HTML")
    parser.add_argument("source", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--sources", nargs="*", type=Path, default=[], help="材料的文本文件，用来核对依据里的原话")
    parser.add_argument("--note", action="store_true", help="普通笔记，只排版")
    parser.add_argument("--today", help="YYYY-MM-DD，默认系统日期")
    args = parser.parse_args()
    today = dt.date.fromisoformat(args.today) if args.today else dt.date.today()
    output = args.output or args.source.with_suffix(".html")
    meta, text = read_source(args.source)

    head, titles = split_heads(text.split("\n"), 1)
    title, rest = titles[0] if titles else ("", head)
    if args.note:
        report = Report()
        renderer = Renderer(report, today)
        body = f'<section class="part note"><h1>{renderer.inline(title)}</h1>{renderer.blocks(rest)}</section>'
        result = page(title or args.source.stem, body, today, False)
    else:
        lead, sections = split_heads(rest, 2)
        texts = "".join(p.read_text(encoding="utf-8", errors="replace") for p in args.sources)
        pack = Pack(meta, title, lead, sections, today, squash(texts))
        result = pack.build()
        report = pack.report
        for word in ("押中率", "包过", "保证通过", "保过", "稳过"):
            if word in text:
                report.error("全文", f"不能写“{word}”")
        for word in ("待补全", "TODO", "【填"):
            if word in text:
                report.error("全文", f"还有没填完的地方：{word}")

    for line in report.warnings:
        print("提醒 " + line)
    if report.errors:
        print("\n".join("要改 " + line for line in report.errors))
        print(f"没有生成 HTML：{len(report.errors)} 处要改")
        return 1
    output.write_text(result, encoding="utf-8")
    print(f"已生成 {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
