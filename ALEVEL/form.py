# form.py - formula engine for the physics tools (fx-CG50)
# Shows: the formula, the rearranging step by step, the numbers
# substituted in, and the answer with units and sig figs.
# Values you type are remembered, so multi-step questions chain.

import math
try:
    from ALEVEL import kit
    from ALEVEL import core as cas
    from ALEVEL.kit import (say, show, choose, fmt, sig, p)
    from ALEVEL.core import (parse, simp, pr, isolate, subst, ev, has)
    from ALEVEL.kit import echo, readln
except ImportError:
    import kit
    import core as cas
    from kit import say, show, choose, fmt, sig, p
    from core import parse, simp, pr, isolate, subst, ev, has
    from kit import echo, readln

CONST = kit.CONST
MEM = {}


def ask_val(name, desc, unit):
    last = MEM.get(name)
    tip = " [" + fmt(last) + "]" if last is not None else ""
    while True:
        s = readln(name + " " + desc + " (" + unit + ")" + tip + " = ").strip()
        if s == "" and last is not None:
            return last
        try:
            return kit.evals(s)
        except Exception:
            echo("Need a number, e.g. 4.7e-6")


def un(u):
    return "" if u in ("-", "") else " " + u


def names_of(vs):
    return sorted(vs, key=lambda s: -len(s))


def parse_eq(eq, names):
    cas.NODIST[0] = True
    try:
        L, R = eq.split("=")
        return simp(parse(L, names, False)), simp(parse(R, names, False))
    finally:
        cas.NODIST[0] = False


def vars_in(e, out):
    t = e[0]
    if t == "v":
        if e[1] not in out:
            out.append(e[1])
    elif t in ("+", "*"):
        for a in e[1]:
            vars_in(a, out)
    elif t == "^":
        vars_in(e[1], out)
        vars_in(e[2], out)
    elif t == "f":
        vars_in(e[2], out)
    return out


def literal(e, vals):
    # replace each variable by its number, for the substitution line
    for k in vals:
        e = subst(e, k, ("l", p(vals[k]), vals[k]))
    return e


def nsolve(f, ind=" "):
    # all real roots of f(x) = 0 searched over +/- 1e-15..1e15
    kit.busy()
    pts = []
    x = 1e-15
    while x < 1e15:
        pts.append(x)
        x *= 1.3
    xs = [-a for a in reversed(pts)] + [0.0] + pts
    roots = []
    prev = None
    for x in xs:
        try:
            y = f(x)
        except Exception:
            prev = None
            continue
        if prev is not None and prev[1] * y < 0:
            a, b, fa = prev[0], x, prev[1]
            try:
                for i in range(80):
                    m = (a + b) / 2
                    fm = f(m)
                    if fa * fm <= 0:
                        b = m
                    else:
                        a, fa = m, fm
                r = (a + b) / 2
                if abs(f(r)) < 1e-6 * (1 + abs(fa)):
                    roots.append(r)
            except Exception:
                pass
        prev = (x, y)
    return roots


def solve(title, eq, VARS, find=None):
    # one formula: pick the unknown, enter the rest, full working
    names = names_of(list(VARS.keys()) + list(CONST.keys()))
    L, R = parse_eq(eq, names)
    vs = [v for v in vars_in(R, vars_in(L, [])) if v not in CONST or v in VARS]
    cs = [v for v in vars_in(R, vars_in(L, [])) if v in CONST and v not in VARS]
    if find is None:
        # the formula heads the menu, so it stays on screen with it
        k = choose("Find? " + pr(L) + " = " + pr(R),
                   [(v + ": " + VARS[v][0])[:17] for v in vs])
        X = vs[k - 1]
    else:
        echo(title + ":  " + pr(L) + " = " + pr(R))
        X = find
    vals = {}
    for v in vs:
        if v != X:
            vals[v] = ask_val(v, VARS[v][0], VARS[v][1])
            MEM[v] = vals[v]
    for c in cs:
        vals[c] = CONST[c][0]
    say(title)
    say(" " + pr(L) + " = " + pr(R))
    for v in vs:
        if v != X:
            say(" " + v + " = " + fmt(vals[v]) + un(VARS[v][1]))
    for c in cs:
        say(" " + c + " = " + fmt(CONST[c][0]) + " " + CONST[c][2] + " (constant)")
    unit = VARS[X][1]
    if count_x(L, R, X) == 0:
        say(X + " is not in this formula")
        show()
        return None
    expr = None
    if pr(L) != X or has(R, X):
        say("Make " + X + " the subject:")
        expr = isolate(L, R, X)
    else:
        expr = R
    if expr is not None:
        lit = literal(expr, vals)
        say("Substitute:")
        say(" " + X + " = " + pr(lit))
        try:
            res = ev(lit, {})
        except Exception:
            say(" not possible with these")
            say(" values (e.g. sqrt of a negative, or /0)")
            show()
            return None
        roots = [res]
    else:
        say(X + " appears more than once,")
        say("so solve numerically:")
        Ll = literal(L, vals)
        Rl = literal(R, vals)
        say(" " + pr(Ll) + " = " + pr(Rl))
        roots = nsolve(lambda x: ev(Ll, {X: x}) - ev(Rl, {X: x}))
        if not roots:
            say(" no solution found")
            show()
            return None
    for r in roots:
        say(" " + X + " = " + fmt(r) + un(unit))
        say(" = " + sig(r) + un(unit) + " (3 s.f.)")
    if len(roots) > 1:
        say("(More than one root - pick the one that makes sense.)")
    MEM[X] = roots[-1]
    show()
    return roots[-1]


def count_x(L, R, X):
    return cas.count(L, X) + cas.count(R, X)


def any_formula():
    echo("Type a formula, e.g.")
    echo("  E = 1/2*m*v^2")
    echo("Multi-letter names: list them, e.g. Q0,lam (or blank)")
    eq = readln("Formula: ").strip()
    extra = readln("Names: ").strip()
    if "=" not in eq:
        echo("Needs an = sign")
        return
    names = [n.strip() for n in extra.split(",") if n.strip()]
    try:
        L, R = parse_eq(eq, names_of(names))
    except Exception as ex:
        echo("Can't read: " + str(ex))
        return
    VARS = {}
    for v in vars_in(R, vars_in(L, [])):
        VARS[v] = ("", "")
    solve("Formula", eq, VARS)


def iterate(title, name, unit, x0, dt, steps, rate_txt, rate, exact=None):
    # OCR B style iterative model: new = old + (rate x dt), row by row
    say("Iterative model: " + title)
    say(" change = (" + rate_txt + ") * dt")
    say(" new value = old + change")
    say(" dt = " + fmt(dt))
    x = x0
    t = 0.0
    every = max(1, steps // 12)
    say(" t | " + name + " | change")
    for i in range(steps + 1):
        ch = rate(x) * dt
        if i % every == 0 or i == steps:
            say(" " + fmt(t, 3) + " | " + fmt(x) + " | " + fmt(ch))
        if i < steps:
            x += ch
            t += dt
    say("After " + fmt(t) + ": " + name + " = " + fmt(x) + " " + unit)
    if exact is not None:
        ex = exact(t)
        say("Exact formula gives " + fmt(ex))
        if ex != 0:
            say(" difference " + fmt(100 * abs(x - ex) / abs(ex), 3) + "%")
        say("(smaller dt -> closer)")
    show()


def topic(title, VARS, SECTIONS, extras=None):
    # SECTIONS = [(name, [(title, equation), ...]), ...]
    # extras = [(menu label, function)]
    kit.ANG = "deg"

    def section(sec):
        def go():
            j = choose(sec[0], [f[0] for f in sec[1]])
            solve(sec[1][j - 1][0], sec[1][j - 1][1], VARS)
        return go
    kit.menu("== " + title + " ==",
             [(s[0], section(s)) for s in SECTIONS] + (extras or []) +
             [("Any formula", any_formula)])
