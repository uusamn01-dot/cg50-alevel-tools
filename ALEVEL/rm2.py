# rm2.py - Run-Matrix 2.0 screens for PythonExtra (gint): coloured title
# bar, highlighted lists, F1-F6 tabs, a Casio-style typing line with
# coloured brackets, and scrollable coloured working.
# kit.py hands every menu, question and screen of working to UI below.
import gint as G

W = G.DWIDTH
H = G.DHEIGHT
TOP = 22            # title bar height
FKH = 20            # F-key bar height
LH = 14             # text line height
BODY0 = TOP + 3
BODY1 = H - FKH - 2
ROWS = (BODY1 - BODY0) // LH

C = G.C_RGB
NAVY = C(2, 6, 15)
SEL = C(5, 14, 28)
GREY = C(25, 25, 25)
DARK = C(8, 8, 8)
BLUE = C(0, 6, 26)
RED = C(26, 2, 2)
GREEN = C(0, 15, 4)
PURPLE = C(16, 2, 18)
HEAD = C(0, 12, 16)
BRK = [C(26, 2, 2), C(0, 8, 28), C(0, 18, 4), C(20, 4, 20), C(24, 12, 0)]

SYM = [True]        # draw x as a times sign, sqrt as the root sign, pi as pi


def tw(s):
    try:
        return G.dsize(s, None)[0]
    except Exception:
        return 7 * len(s)


def pretty(s):
    # how text is drawn: Casio symbols and even spacing round =
    if not SYM[0]:
        return s
    out = []
    i = 0
    n = len(s)
    while i < n:
        if s.startswith("sqrt", i):
            out.append("√")
            i += 4
            continue
        if s.startswith("pi", i) and (i == 0 or not s[i - 1].isalpha()) and \
                (i + 2 >= n or not s[i + 2].isalpha()):
            out.append("π")
            i += 2
            continue
        ch = s[i]
        if ch == "*":
            out.append("×")
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def spaced(s):
    # one space either side of a lone '=' (not ==, <=, >=, !=)
    out = []
    n = len(s)
    for i in range(n):
        ch = s[i]
        if ch == "=" and (i == 0 or s[i - 1] not in "=<>!") and \
                (i + 1 >= n or s[i + 1] != "="):
            if out and out[-1] != " ":
                out.append(" ")
            out.append("=")
            if i + 1 < n and s[i + 1] != " ":
                out.append(" ")
        else:
            out.append(ch)
    return "".join(out)


def draw_coloured(x, y, s, fg, depth0=0):
    # text with each bracket pair in its own colour; returns end x, depth
    d = depth0
    seg = ""
    for ch in s:
        if ch == "(" or ch == ")":
            if seg:
                G.dtext(x, y, fg, seg)
                x += tw(seg)
                seg = ""
            if ch == ")":
                d -= 1
            col = BRK[d % len(BRK)] if d >= 0 else RED
            G.dtext(x, y, col, ch)
            x += tw(ch)
            if ch == "(":
                d += 1
        else:
            seg += ch
    if seg:
        G.dtext(x, y, fg, seg)
        x += tw(seg)
    return x, d


def kind(s):
    t = s.strip()
    u = t.upper()
    w0 = t.split(" ")[0]
    if u.startswith("ANSWER:") or u.startswith("ANSWER ") or "ANSWER:" in u or \
            u.startswith("SOLUTION") or u.startswith("MODEL:") or \
            (w0.isalpha() and w0.isupper() and len(w0) > 2 and " = " in t and
             any([c.isdigit() for c in t.split(" = ")[-1]])):
        return "ans"
    if u.startswith("PROBLEM") or u.startswith("WARNING") or u.startswith("NO "):
        return "bad"
    if t.endswith(":") and len(t) < 34:
        return "head"
    w = t.split(" ")[0]
    if len(w) > 3 and w.isupper() and "=" not in t:
        return "head"
    return ""


COL = {"ans": BLUE, "bad": RED, "head": HEAD, "": G.C_BLACK}


def wrap_px(s, width):
    # split into rows that fit width pixels, breaking at spaces
    rows = []
    first = True
    while True:
        pre = "" if first else "  "
        if tw(pre + s) <= width:
            rows.append(pre + s)
            return rows
        cut = min(len(s), max(1, (width - tw(pre)) // 7 + 2))
        while cut > 1 and tw(pre + s[:cut]) > width:
            cut -= 1
        while cut < len(s) and tw(pre + s[:cut + 1]) <= width:
            cut += 1
        sp = s.rfind(" ", 1, cut + 1)
        if sp > cut // 3:
            cut = sp
        rows.append(pre + s[:cut])
        s = s[cut:].lstrip(" ")
        first = False
        if not s:
            return rows


# ---------------- key events -> text ----------------

def _k(name):
    return getattr(G, "KEY_" + name, None)


PLAIN = {}
SHIFTED = {}
ALPHA = {}
for _n, _t in (("ADD", "+"), ("SUB", "-"), ("MUL", "*"), ("DIV", "/"),
               ("DOT", "."), ("EXP", "E"), ("NEG", "-"), ("LEFTP", "("),
               ("RIGHTP", ")"), ("COMMA", ","), ("POWER", "^"),
               ("SQUARE", "^2"), ("XOT", "x"), ("LOG", "lg("),
               ("LN", "ln("), ("SIN", "sin("), ("COS", "cos("),
               ("TAN", "tan("), ("FRAC", "/"), ("FD", "/")):
    if _k(_n) is not None:
        PLAIN[_k(_n)] = _t
for _d in range(10):
    PLAIN[_k(str(_d))] = str(_d)
for _n, _t in (("SQUARE", "sqrt("), ("EXP", "pi"), ("LN", "e^("),
               ("LOG", "10^("), ("SIN", "asin("), ("COS", "acos("),
               ("TAN", "atan("), ("RIGHTP", "^-1"), ("LEFTP", "^(1/3)"),
               ("POWER", "^(1/"), ("NEG", "ans"), ("DOT", "=")):
    if _k(_n) is not None:
        SHIFTED[_k(_n)] = _t
for _n, _t in (("XOT", "a"), ("LOG", "b"), ("LN", "c"), ("SIN", "d"),
               ("COS", "e"), ("TAN", "f"), ("FRAC", "g"), ("FD", "h"),
               ("LEFTP", "i"), ("RIGHTP", "j"), ("COMMA", "k"),
               ("ARROW", "l"), ("7", "m"), ("8", "n"), ("9", "o"),
               ("4", "p"), ("5", "q"), ("6", "r"), ("MUL", "s"),
               ("DIV", "t"), ("1", "u"), ("2", "v"), ("3", "w"),
               ("ADD", "x"), ("SUB", "y"), ("0", "z"), ("SQUARE", "r"),
               ("POWER", "theta"), ("DOT", " "), ("EXP", '"')):
    if _k(_n) is not None:
        ALPHA[_k(_n)] = _t


def key_text(ev):
    if ev.alpha and ev.key in ALPHA:
        return ALPHA[ev.key]
    if ev.shift and ev.key in SHIFTED:
        return SHIFTED[ev.key]
    return PLAIN.get(ev.key)


def fnum(ev):
    for i in range(6):
        if ev.key == _k("F" + str(i + 1)):
            return i + 1
    return 0


def getkey():
    while True:
        ev = G.getkey()
        if ev.type == G.KEYEV_DOWN or ev.type == getattr(G, "KEYEV_HOLD", -9):
            return ev


# ---------------- the screen layer ----------------

class UI:
    def __init__(self):
        self.title = "RUN-MATRIX 2.0"
        self.notes = []          # lines echoed since the last screen
        self.hist = []           # (title, working) of recent answers
        self.inputs = []         # typed answers, for UP recall

    # -- frame --
    def frame(self, title, fkeys):
        G.dclear(G.C_WHITE)
        G.drect(0, 0, W - 1, TOP - 1, NAVY)
        G.dtext(6, 5, G.C_WHITE, title)
        G.dhline(TOP, DARK)
        self.fbar(fkeys)

    def fbar(self, fkeys):
        w = W // 6
        y0 = H - FKH
        for i in range(6):
            lab = fkeys[i] if i < len(fkeys) else ""
            if not lab:
                continue
            x0 = i * w + 1
            G.drect(x0, y0, x0 + w - 3, H - 1, G.C_BLACK)
            t = lab[:6]
            G.dtext(x0 + (w - 2 - tw(t)) // 2, y0 + 4, G.C_WHITE, t)

    # -- echo: notes shown above the next question --
    def echo(self, s):
        self.notes.append(s)
        if len(self.notes) > 40:
            self.notes = self.notes[-40:]

    # -- list menu --
    def menu(self, title, opts, fkeys=None, sel=0, tab=0):
        # returns 1..n, 0 for EXIT, -f for an F-key when fkeys given
        title = " ".join(title.replace("==", " ").split())
        if self.notes:
            self.show_notes()
        auto = fkeys is None
        if auto:
            fkeys = [shortlab(o) for o in opts[:6]]
        top = 0
        pend = 0
        while True:
            if sel < top:
                top = sel
            if sel >= top + ROWS:
                top = sel - ROWS + 1
            self.frame(title, fkeys)
            if tab:
                w = W // 6
                G.drect((tab - 1) * w + 1, H - FKH, tab * w - 2, H - 1, SEL)
                t = fkeys[tab - 1][:6]
                G.dtext((tab - 1) * w + 1 + (w - 2 - tw(t)) // 2, H - FKH + 4, G.C_WHITE, t)
            for r in range(ROWS):
                i = top + r
                if i >= len(opts):
                    break
                y = BODY0 + r * LH
                lab = str(i + 1) + ":" + opts[i]
                if i == sel:
                    G.drect(0, y - 1, W - 8, y + LH - 2, SEL)
                    G.dtext(6, y + 1, G.C_WHITE, lab)
                else:
                    G.dtext(6, y + 1, G.C_BLACK, lab)
            if len(opts) > ROWS:          # scroll bar
                h = BODY1 - BODY0
                y0 = BODY0 + h * top // len(opts)
                y1 = BODY0 + h * min(len(opts), top + ROWS) // len(opts)
                G.drect(W - 5, BODY0, W - 2, BODY1, GREY)
                G.drect(W - 5, y0, W - 2, y1, DARK)
            G.dupdate()
            ev = getkey()
            k = ev.key
            f = fnum(ev)
            if k == G.KEY_UP:
                sel = (sel - 1) % len(opts)
            elif k == G.KEY_DOWN:
                sel = (sel + 1) % len(opts)
            elif k == G.KEY_EXE or k == G.KEY_RIGHT:
                return sel + 1
            elif k == G.KEY_EXIT or k == G.KEY_LEFT:
                return 0
            elif f:
                if f <= len(fkeys) and fkeys[f - 1]:
                    return f if auto else -f
            else:
                d = -1
                for j in range(10):
                    if k == _k(str(j)):
                        d = j
                if d < 0:
                    pend = 0
                    continue
                if pend and pend * 10 + d <= len(opts):
                    return pend * 10 + d
                pend = 0
                if 1 <= d <= len(opts):
                    if d * 10 > len(opts):
                        return d
                    # two-digit lists: 1 then 3 = 13; 1 then EXE = 1
                    sel = d - 1
                    pend = d

    # -- notes screen (messages before a menu) --
    def show_notes(self):
        lines = self.notes
        self.notes = []
        lines = [s for s in lines if s[:1] != "\x01" and not s.endswith("...")
                 and s != "-- back --"]
        if lines:
            self.view(lines, keep=False)

    # -- typing line --
    def ask(self, prompt):
        toks = []
        cur = 0
        hi = len(self.inputs)
        p = prompt.replace("\n", " ")
        # notes above, newest at the bottom (wrapped once, not per key)
        rows0 = []
        for s in self.notes[-ROWS:]:
            if s[:1] == "\x01":
                rows0 += [(r, "") for r in wrap_px(pretty(s[1:]), W - 10)]
            else:
                rows0 += [(r, kind(s)) for r in wrap_px(pretty(spaced(s)), W - 10)]
        prow = wrap_px(p, W - 10)
        space = ROWS - len(prow) - 1
        rows0 = rows0[-space:] if space > 0 else []
        while True:
            self.frame(self.title, ["x", "t", "pi", "e", ",", "ANS"])
            rows = rows0
            y = BODY0
            for r, kd in rows:
                if r.lstrip().startswith("= "):      # results sit on the right
                    r = r.strip()
                    draw_coloured(W - 8 - tw(r), y + 1, r, BLUE)
                else:
                    draw_coloured(5, y + 1, r, COL[kd])
                y += LH
            for r in prow:
                G.dtext(5, y + 1, DARK, r)
                y += LH
            # the typed line, scrolled so the cursor shows
            text = "".join(toks)
            before = pretty("".join(toks[:cur]))
            shown = pretty(text)
            x0 = 8
            avail = W - 16
            off = 0
            while tw(before[off:]) > avail - 10:
                off += 1
            G.drect(2, y - 1, W - 3, y + LH, C(30, 30, 31))
            # depth of brackets before the visible part keeps colours right
            d0 = 0
            for ch in shown[:off]:
                if ch == "(":
                    d0 += 1
                elif ch == ")":
                    d0 -= 1
            draw_coloured(x0, y + 1, shown[off:], G.C_BLACK, d0)
            cx = x0 + tw(before[off:])
            G.drect(cx, y, cx + 1, y + LH - 2, G.C_BLACK)
            G.dupdate()
            ev = getkey()
            k = ev.key
            f = fnum(ev)
            if k == G.KEY_EXE:
                s = "".join(toks)
                if s.strip():
                    self.inputs.append(s)
                self.notes.append("\x01" + p + s)   # \x01 = something typed
                return s
            if k == G.KEY_EXIT:
                self.notes = []
                raise KeyboardInterrupt
            if k == G.KEY_ACON:
                if toks:
                    toks = []
                    cur = 0
                    continue
                self.notes = []
                raise KeyboardInterrupt
            if k == G.KEY_DEL:
                if cur > 0:
                    toks.pop(cur - 1)
                    cur -= 1
                continue
            if k == G.KEY_LEFT:
                cur = max(0, cur - 1)
                continue
            if k == G.KEY_RIGHT:
                cur = min(len(toks), cur + 1)
                continue
            if k == G.KEY_UP or k == G.KEY_DOWN:
                if self.inputs:
                    hi = max(0, hi - 1) if k == G.KEY_UP else min(len(self.inputs), hi + 1)
                    s = self.inputs[hi] if hi < len(self.inputs) else ""
                    toks = list(s)
                    cur = len(toks)
                continue
            t = None
            if f:
                t = ["x", "t", "pi", "e", ",", "ans"][f - 1]
                if f == 6:
                    t = self.inputs[-1] if self.inputs else ""
            else:
                t = key_text(ev)
            if t:
                toks.insert(cur, t)
                cur += 1

    # -- scrolling working --
    def view(self, lines, keep=True, plain=False):
        rows = []
        for s in lines:
            kd = "" if plain else kind(s)
            for r in wrap_px(pretty(spaced(s)), W - 14):
                rows.append((r, kd))
        if keep:
            self.hist.append((self.title, list(lines)))
            if len(self.hist) > 12:
                self.hist.pop(0)
        top = 0
        while True:
            self.frame(self.title, ["TOP", "", "", "", "", "DONE"])
            for r in range(ROWS):
                i = top + r
                if i >= len(rows):
                    break
                t, kd = rows[i]
                y = BODY0 + r * LH + 1
                draw_coloured(5, y, t, COL[kd])
                if kd == "ans":
                    draw_coloured(6, y, t, COL[kd])
            if len(rows) > ROWS:
                h = BODY1 - BODY0
                G.drect(W - 5, BODY0, W - 2, BODY1, GREY)
                G.drect(W - 5, BODY0 + h * top // len(rows), W - 2,
                        BODY0 + h * min(len(rows), top + ROWS) // len(rows), DARK)
                if top + ROWS < len(rows):
                    G.dtext(W - 60, BODY1 - LH, GREEN, "more ▼")
            G.dupdate()
            ev = getkey()
            k = ev.key
            f = fnum(ev)
            last = max(0, len(rows) - ROWS)
            if k == G.KEY_DOWN:
                top = min(last, top + 1)
            elif k == G.KEY_UP:
                top = max(0, top - 1)
            elif k == G.KEY_RIGHT:
                top = min(last, top + ROWS - 1)
            elif k == G.KEY_LEFT:
                top = max(0, top - ROWS + 1)
            elif f == 1:
                top = 0
            elif k == G.KEY_EXE:
                if top < last:
                    top = min(last, top + ROWS - 1)
                else:
                    return
            elif k == G.KEY_EXIT or f == 6 or k == G.KEY_ACON:
                return


def shortlab(o):
    w = o.replace("(", " ").replace("+", " ").replace("/", " ").split()
    if not w:
        return ""
    s = w[0]
    if len(s) <= 6:
        return s
    return s[:5] + "."
