# kit.py - shared screen/input helpers for every tool (fx-CG50)
# Working lines are collected with say() and shown a page at a time.

import math

PAGE = 6      # rows of working per screen (the CG50 shell shows 8 rows
WIDTH = 21    # of 21 characters; the pause line is the 7th, one spare)
SF = 4        # sig figs used in working
ANG = "deg"   # angle unit for typed numbers: "deg" or "rad"
OUT = []
LN10 = math.log(10)


# Casio's math module may leave some functions out, so each one used
# here has a stand-in (built only from sin/cos/atan/log/pi)
def _floor(x):
    i = int(x)
    return i - 1 if x < i else i


def _atan2(y, x):
    if x > 0:
        return math.atan(y / x)
    if x < 0:
        return math.atan(y / x) + (math.pi if y >= 0 else -math.pi)
    return math.pi / 2 if y > 0 else (-math.pi / 2 if y < 0 else 0.0)


rad = getattr(math, "radians", None) or (lambda d: d * math.pi / 180)
deg = getattr(math, "degrees", None) or (lambda r: r * 180 / math.pi)
atan2 = getattr(math, "atan2", None) or _atan2
floor = getattr(math, "floor", None) or _floor
ceil = getattr(math, "ceil", None) or (lambda x: -_floor(-x))

# data-sheet constants (OCR B style values)
CONST = {
    "g": (9.81, "g", "N/kg"), "c": (3.00e8, "speed of light", "m/s"),
    "h": (6.63e-34, "Planck", "Js"), "qe": (1.60e-19, "e charge", "C"),
    "me": (9.11e-31, "e mass", "kg"), "mp": (1.673e-27, "p mass", "kg"),
    "u": (1.661e-27, "atomic mass unit", "kg"), "G": (6.67e-11, "G", "Nm^2/kg^2"),
    "kB": (1.38e-23, "Boltzmann", "J/K"), "NA": (6.02e23, "Avogadro", "/mol"),
    "R": (8.31, "gas constant", "J/mol/K"), "eps0": (8.85e-12, "eps0", "F/m"),
    "kC": (8.98e9, "1/(4pi eps0)", "Nm^2/C^2"), "mu0": (1.26e-6, "mu0", "H/m"),
}


# Test hooks: when SCRIPT is a list, readln() takes answers from it and
# echo() writes to LOG instead of the screen (used by test.py).
SCRIPT = None
LOG = None
AUTO = True   # a tool runs itself when opened from the file list


# "ALEVEL." when the tools are in the ALEVEL folder and were opened
# from menu.py outside it; "" when the files are loose
PKG = __name__[:-3] if __name__.endswith(".kit") else ""


def load(name):
    # import one of the tool files, wherever they are kept
    m = __import__(PKG + name)
    return getattr(m, name) if PKG else m


def unload(name):
    # forget a tool so its memory can be reused
    try:
        import sys
        sys.modules.pop(PKG + name, None)
    except ImportError:
        pass
    # (the ALEVEL folder keeps its own link to the tool: removing that
    # crashes MicroPython 1.9.4, so it is left; reopening replaces it)
    try:
        import gc
        gc.collect()
    except ImportError:
        pass


try:
    _CX = complex          # Casio's Python may not have complex numbers
except NameError:
    _CX = None


def tname(o):
    # Casio's type objects have no __name__: read it from str() instead
    t = str(type(o))
    i = t.find("'")
    return t[i + 1:t.rfind("'")] if i >= 0 else t


class Done(BaseException):
    pass


class Home(BaseException):
    # M typed anywhere: straight back to the main menu
    pass


UI = [None]   # Run-Matrix 2.0 screen layer (PythonExtra), if running
CNT = [0]   # rows printed since the reader last pressed EXE


def wrap(s):
    # split a line into screen rows (at spaces where possible) so
    # nothing is ever cut off; carried-on rows are indented 2 spaces
    w = WIDTH - 1
    out = []
    for part in str(s).split("\n"):
        while len(part) > w:
            # break before a + - = between terms if one is near the
            # end of the row, so terms stay whole; else at a space
            cut = max(part.rfind(" + ", 3, w), part.rfind(" - ", 3, w),
                      part.rfind(" = ", 3, w))
            if cut < w // 2:
                cut = part.rfind(" ", 3, w + 1)
            if cut < 3:
                cut = w
                head, part = part[:cut], part[cut:]
            else:
                head, part = part[:cut], part[cut + 1:]
            out.append(head)
            part = "  " + part
        out.append(part)
    return out


def pause():
    # hold the screen until EXE so nothing scrolls off unread
    if UI[0]:
        return
    a = input("EXE:")
    CNT[0] = 0
    if a.strip().lower() == "m":
        raise Home()


def room(n):
    # about to print n rows (then a prompt): if that would push rows
    # the reader hasn't seen off the top of the screen, pause first
    if SCRIPT is None and PAGE and CNT[0] and CNT[0] + n + 1 > PAGE + 2:
        pause()


def _out(rs):
    for r in rs:
        room(1)
        print(r)
        CNT[0] += 1


def echo(s=""):
    if UI[0] and LOG is None:
        UI[0].echo(str(s))
        return
    if LOG is None:
        rs = wrap(s)
        room(min(len(rs), PAGE + 1))
        _out(rs)
    else:
        LOG.append(str(s))


def _read(prompt):
    if UI[0] and SCRIPT is None:
        return UI[0].ask(prompt)
    if SCRIPT is None:
        rs = wrap(prompt)
        room(len(rs) - 1)
        _out(rs[:-1])
        a = input(rs[-1])
        CNT[0] = 0
        return a
    if not SCRIPT:
        raise Done()
    a = SCRIPT.pop(0)
    LOG.append(prompt + a)
    return a


def settle():
    # menus pause by themselves when they would hide unread rows
    pass


def readln(prompt=""):
    # every question comes through here. On its own, Q backs out of
    # the question (like AC/ON, which Python reports as
    # KeyboardInterrupt) and M goes straight to the main menu
    s = _read(prompt)
    c = s.strip().lower()
    if c == "q" or c == "m":
        del OUT[:]
        if c == "m":
            raise Home()
        raise KeyboardInterrupt
    return s


def start(main):
    # run a tool opened straight from the Python file list
    if AUTO:
        try:
            main()
        except (Home, KeyboardInterrupt):
            del OUT[:]
        bye()


def bye():
    echo("Ended. EXIT = files;")
    echo("run menu to restart.")


def say(s=""):
    OUT.append(s)


def rows(s):
    # screen rows a line takes
    return len(wrap(s))


def show():
    # the working, a screen at a time: EXE = next screen, - = back a
    # screen, Q = jump to the last screen. The last screen waits for
    # EXE too, so the answer is never pushed off by the next menu.
    if LOG is not None:
        for s in OUT:
            LOG.append(str(s))
        del OUT[:]
        return
    if UI[0]:
        lines = [str(s) for s in OUT]
        del OUT[:]
        if lines:
            UI[0].view(lines)
        return
    groups = [wrap(s) for s in OUT]
    del OUT[:]
    if not groups:
        return
    if not PAGE:
        for g in groups:
            for r in g:
                print(r)
        return
    # fill each screen with whole lines; a line is only split when
    # it is longer than a screen by itself. The first screen is
    # shorter if rows printed just before it are still unread.
    cap = min(PAGE, PAGE + 1 - CNT[0])
    if cap < 3:
        pause()
        cap = PAGE
    pages = []
    cur = []
    for g in groups:
        if cur and len(cur) + len(g) > cap:
            pages.append(cur)
            cur = []
            cap = PAGE
        while len(g) > cap:
            pages.append(g[:cap])
            g = g[cap:]
            cap = PAGE
        cur = cur + g
    if cur:
        pages.append(cur)
    last = len(pages) - 1
    i = 0
    while True:
        _out(pages[i])
        if last == 0:
            c = _read("EXE done:")
        elif i < last:
            c = _read("EXE more, - back:")
        else:
            c = _read("EXE done, - back:")
        c = c.strip().lower()
        if c == "m":
            raise Home()
        if c in ("-", "--", "(-)") and i > 0:
            i -= 1
        elif c == "-":
            pass
        elif c == "q":
            if i == last:
                return
            i = last
        elif c == "0" or i == last:
            return
        else:
            i += 1


def choose(title, opts, back=False, zero="Back"):
    if UI[0] and SCRIPT is None:
        k = UI[0].menu(title, opts)
        if k == 0 and not back:
            raise KeyboardInterrupt
        return k
    if len(title) > WIDTH - 1 and title.startswith("== "):
        title = title[3:].rstrip("= ").strip()
    # numbered menu a screen at a time; EXE alone = next page.
    # 0 = back: returns 0 if back=True, otherwise cancels the question
    space = (PAGE + 1 - rows(title)) if PAGE else 999
    pages = []
    i = 0
    while i < len(opts):
        used = 0
        j = i
        while j < len(opts):
            r = rows(str(j + 1) + ":" + opts[j])
            if j > i and used + r > space:
                break
            used += r
            j += 1
        pages.append((i, j))
        i = j
    pg = 0
    ask = "0=" + zero + (" EXE=more: " if len(pages) > 1 else ": ")
    while True:
        a, b = pages[pg]
        need = rows(title) + rows(ask)
        for i in range(a, b):
            need += rows(str(i + 1) + ":" + opts[i])
        # unread rows above would scroll away under the menu: hold them
        room(need - 1)
        echo(title)
        for i in range(a, b):
            echo(str(i + 1) + ":" + opts[i])
        s = readln(ask).strip()
        ask = "0=" + zero + (" EXE=more: " if len(pages) > 1 else ": ")
        if s == "":
            pg = (pg + 1) % len(pages)
            continue
        if s == "0":
            if back:
                return 0
            raise KeyboardInterrupt
        try:
            k = int(s)
            if 1 <= k <= len(opts):
                return k
        except ValueError:
            pass
        ask = "Type 1-" + str(len(opts)) + " or 0: "


HOOKS = []   # run before every menu action (reset shared state)
BUSY = [False]


def busy():
    # once per question, before a slow search, so the screen
    # doesn't look frozen
    if not BUSY[0]:
        BUSY[0] = True
        echo("Working...")


def friendly(ex):
    # plain words for what went wrong (technical note in brackets)
    m = str(ex)
    if isinstance(ex, ZeroDivisionError) or "x/0" in m or "0^neg" in m:
        t = "it needs a division by zero"
    elif isinstance(ex, OverflowError) or "infinity" in m or "range" in m:
        t = "the numbers get too big"
    elif "domain" in m or "neg root" in m or "complex" in m:
        t = "not possible with these numbers (log or root of a negative?)"
    elif isinstance(ex, IndexError):
        t = "not enough values were typed"
    elif isinstance(ex, (SyntaxError, NameError)) or "convert" in m:
        t = "a value couldn't be read"
    else:
        t = m or "that didn't work (" + tname(ex) + ")"
    return t + (" (" + m + ")" if m and m not in t else "")


def menu(title, items, extra=None):
    # standard tool menu. items = [(label, function)]; a Settings
    # entry is added. 0 leaves the tool; Q or AC/ON while answering
    # (or a long calculation) comes back here; errors are reported
    # here instead of stopping the program.
    while True:
        try:
            k = choose(title() if callable(title) else title,
                       [x[0] for x in items] + ["Settings"], True)
        except KeyboardInterrupt:
            k = 0
        if k == 0:
            return
        BUSY[0] = False
        for h in HOOKS:
            h()
        try:
            if k > len(items):
                settings(extra)
            else:
                items[k - 1][1]()
        except KeyboardInterrupt:
            del OUT[:]
            echo("-- back --")
            CNT[0] = 0   # just a note: fine if the menu covers it
        except MemoryError:
            del OUT[:]
            say("Out of memory: try a simpler question")
            show()
        except Exception as ex:
            say("Problem: " + friendly(ex))
            say("(check the values you typed)")
            show()
        settle()


def log10(x):
    # math.log10 may be missing on the calculator, so build it from log
    return math.log(x) / LN10


def mag(a):
    # power of ten of a > 0, exact even where log10 rounds (100 -> 2)
    e = int(floor(log10(a)))
    if 10.0 ** (e + 1) <= a:
        e += 1
    elif 10.0 ** e > a:
        e -= 1
    return e


def fmt(x, sf=None):
    if _CX is not None and type(x) is _CX:
        raise ValueError("no real answer (a negative under a root or power)")
    # tidy number: sf sig figs, no trailing zeros, E notation if huge/tiny
    if sf is None:
        sf = SF
    if x == 0:
        return "0"
    a = abs(x)
    if 1 <= a < 1e6 and abs(x - round(x)) < 1e-9 * a:
        return str(int(round(x)))
    if a >= 1e6 or a < 1e-3:
        e = mag(a)
        m = x / 10 ** e
        if abs(round(m, sf - 1)) >= 10:
            m /= 10
            e += 1
        return fmt(m, sf) + "E" + str(e)
    d = sf - 1 - mag(a)
    s = ("%." + str(max(d, 0)) + "f") % x
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def sig(x, n=3):
    if _CX is not None and type(x) is _CX:
        raise ValueError("no real answer (a negative under a root or power)")
    # exactly n sig figs, keeping zeros (final answers)
    if x == 0:
        return "0"
    a = abs(x)
    if a >= 1e6 or a < 1e-3:
        e = mag(a)
        m = x / 10 ** e
        if abs(round(m, n - 1)) >= 10:
            m /= 10
            e += 1
        return ("%." + str(n - 1) + "f") % m + "E" + str(e)
    d = n - 1 - mag(a)
    if d < 0:
        return str(int(round(x, d)))
    s = ("%." + str(d) + "f") % x
    if len(s.replace("-", "").replace(".", "").lstrip("0")) > n and "." in s:
        s = s[:-1].rstrip(".")
    return s


def p(x):
    # number in brackets if negative or in E form (for substitution lines)
    s = fmt(x)
    return "(" + s + ")" if (x < 0 or "E" in s) else s


def implicit(s):
    # 3x -> 3*x, 2(x+1) -> 2*(x+1), (a)(b) -> (a)*(b); keeps 1e-3
    o = ""
    n = len(s)
    for i in range(n):
        c = s[i]
        if o:
            q = o[-1]
            sci = (c in "eE" and q.isdigit() and i + 1 < n and
                   (s[i + 1].isdigit() or s[i + 1] in "+-"))
            if (q.isdigit() or q in ".)") and ((c.isalpha() and not sci) or c == "("):
                o += "*"
            elif q == ")" and (c.isdigit() or c == "."):
                o += "*"
        o += c
    return o


def _trig(f):
    return lambda x: f(rad(x)) if ANG == "deg" else f(x)


def _atrig(f):
    return lambda x: deg(f(x)) if ANG == "deg" else f(x)


def _keymap():
    # symbols a calculator key might type, turned into plain text
    # (built with chr so this file stays plain ASCII)
    out = []
    for code, txt in ((0x2c9, "-"), (0x207b, "^-"), (0xb9, "1"),
                      (0xd7, "*"), (0xf7, "/"), (0x2212, "-"),
                      (0x2013, "-"), (0xb2, "^2"), (0xb3, "^3"),
                      (0x221a, "sqrt"), (0x3c0, "pi"), (0x1d07, "e"),
                      (0x2044, "/"), (0x2215, "/"), (0x231f, "/"),
                      (0xb0, ""), (0x2219, "*"), (0xb7, "*")):
        try:
            out.append((chr(code), txt))
        except Exception:
            pass
    return out


KEYMAP = _keymap()
try:
    ROOT = chr(0x221a)
except Exception:
    ROOT = None


def _root(s, r):
    # root sign: sqrt(..) as typed, or sqrt of the number/letter after it
    while r in s:
        i = s.index(r)
        j = k = i + len(r)
        if s[j:j + 1] != "(":
            while k < len(s) and (s[k].isdigit() or s[k] == "."):
                k += 1
            if k == j and k < len(s) and s[k].isalpha():
                k += 1
            s = s[:i] + "sqrt(" + s[j:k] + ")" + s[k:]
        else:
            s = s[:i] + "sqrt" + s[j:]
    return s


def norm(s):
    # what the CG50 keys may type -> what the tools read:
    # x (times) -> *, x^2 key -> ^2, sqrt sign -> sqrt, pi -> pi,
    # ** -> ^, math.sin( -> sin(, log10( -> lg(, spaces kept
    s = str(s)
    if ROOT and ROOT in s:
        s = _root(s, ROOT)
    for a, b in KEYMAP:
        if a in s:
            s = s.replace(a, b)
    return _close(s.replace("math.", "").replace("**", "^"))


def _close(s):
    # keys like [sin] [ln] type an opening bracket: close any left open
    if "=" in s:
        return "=".join([_close(p) for p in s.split("=")])
    d = s.count("(") - s.count(")")
    return s + ")" * d if d > 0 else s


def clean(s):
    # log( stays log( (Python's log = ln, as the [ln] key types it)
    return norm(s).lower().replace("log10", "lg")


NS = {"sqrt": math.sqrt, "pi": math.pi, "e": math.e, "ln": math.log,
      "log": math.log, "lg": log10, "exp": math.exp, "abs": abs,
      "sin": _trig(math.sin), "cos": _trig(math.cos), "tan": _trig(math.tan),
      "asin": _atrig(math.asin), "acos": _atrig(math.acos),
      "atan": _atrig(math.atan)}
for _k in CONST:
    # typing is lower-cased, so g (9.81) wins over G (6.67E-11)
    if _k.lower() not in NS:
        NS[_k.lower()] = CONST[_k][0]


def evals(s, extra=None):
    # evaluate a typed number like 3/2, 2sqrt(3), 20sin(30), 6.6e-34
    s = implicit(clean(s).replace("^", "**"))
    ns = NS
    if extra:
        ns = dict(NS)
        for k in extra:
            ns[k] = extra[k]
    return float(eval(s, ns))


def num(prompt, blank=False, extra=None):
    while True:
        s = readln(prompt).strip()
        if s == "" or s == "?":
            if blank:
                return None
            echo("Need a value")
            continue
        try:
            return evals(s, extra)
        except Exception:
            echo("Not a number - try again")


def whole(prompt, lo=None, hi=None, default=None):
    # a whole number in [lo, hi]; EXE alone gives the default
    while True:
        v = num(prompt, default is not None)
        if v is None:
            return default
        if (abs(v - round(v)) < 1e-9 and (lo is None or v >= lo) and
                (hi is None or v <= hi)):
            return int(round(v))
        if lo is not None and hi is not None:
            echo("Whole number, " + str(lo) + " to " + str(hi))
        elif lo is not None:
            echo("Whole number, at least " + str(lo))
        else:
            echo("Whole number please")


def nums(prompt):
    while True:
        s = readln(prompt).strip()
        try:
            v = [evals(t) for t in s.split(",") if t.strip()]
            if v:
                return v
        except Exception:
            pass
        echo("Use commas: 1.2,1.3,1.25")


def numsn(prompt, n):
    # exactly n numbers with commas
    while True:
        v = nums(prompt)
        if len(v) == n:
            return v
        echo("Type " + str(n) + " numbers with commas")


def yes(prompt):
    return readln(prompt + " (y/n) ").strip().lower().startswith("y")


def settings(extra=None):
    # shared settings screen; extra = [(label, function)] or a
    # function returning that list (so labels show current values)
    global PAGE, SF, ANG
    while True:
        ex = (extra() if callable(extra) else extra) or []
        opts = ["Rows per screen: " + str(PAGE),
                "Working s.f.: " + str(SF),
                "Angles: " + ANG + " (swap)"] + [x[0] for x in ex]
        k = choose("Settings", opts, True)
        if k == 0:
            return
        if k == 1:
            # the screen holds 8 rows: 6 of working + the EXE line
            v = whole("rows (3-6, 0=all) = ", 0, 6, 6)
            PAGE = v if v == 0 or v >= 3 else 3
        elif k == 2:
            SF = whole("sig figs (2-10) = ", 2, 10, 4)
        elif k == 3:
            ANG = "rad" if ANG == "deg" else "deg"
        else:
            ex[k - 4][1]()
