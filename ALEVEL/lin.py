# lin.py - simultaneous linear equations with full elimination working
# Used by circ.py (Kirchhoff), quad.py and coord.py.

try:
    from ALEVEL.kit import say, fmt
    from ALEVEL.frac import Q, toQ
except ImportError:
    from kit import say, fmt
    from frac import Q, toQ


def cs(c):
    # coefficient text: exact fraction or tidy decimal
    if isinstance(c, Q):
        return str(c)
    return fmt(c, 6)


def cb(c):
    s = cs(c)
    return "(" + s + ")" if ("/" in s or s.startswith("-")) else s


def mul(a, b):
    return a.times(b) if isinstance(a, Q) else a * b


def dv(a, b):
    return a.over(b) if isinstance(a, Q) else a / b


def ng(a):
    return a.negate() if isinstance(a, Q) else -a


def zero(c):
    return c.zero() if isinstance(c, Q) else abs(c) < 1e-12


def neg(c):
    return c.neg() if isinstance(c, Q) else c < 0


def one(c):
    return c.eq(1) if isinstance(c, Q) else abs(c - 1) < 1e-12


def eqn(row, rhs, names):
    s = ""
    for c, n in zip(row, names):
        if zero(c):
            continue
        a = ng(c) if neg(c) else c
        t = ("" if one(a) else cs(a)) + n
        if s == "":
            s = ("-" if neg(c) else "") + t
        else:
            s += (" - " if neg(c) else " + ") + t
    return (s or "0") + " = " + cs(rhs)


def solve(A, b, names, labels=None):
    # A: list of rows, b: list. Exact if every entry is int/Q.
    n = len(b)
    ex = all([isinstance(x, (int, Q)) for r in A for x in r] +
             [isinstance(x, (int, Q)) for x in b])
    if ex:
        M = [[toQ(x) for x in A[i]] + [toQ(b[i])] for i in range(n)]
    else:
        M = [[float(x) for x in A[i]] + [float(b[i])] for i in range(n)]
    lab = labels or ["(" + str(i + 1) + ")" for i in range(n)]
    for i in range(n):
        say(" " + lab[i] + " " + eqn(M[i][:n], M[i][n], names))
    say("Eliminate:")
    for c in range(n):
        piv = None
        for r in range(c, n):
            if not zero(M[r][c]):
                piv = r
                break
        if piv is None:
            say("No unique solution (the equations are dependent or inconsistent).")
            return None
        if piv != c:
            M[c], M[piv] = M[piv], M[c]
            lab[c], lab[piv] = lab[piv], lab[c]
        for r in range(c + 1, n):
            if zero(M[r][c]):
                continue
            f = dv(M[r][c], M[c][c])
            M[r] = [M[r][k] - mul(f, M[c][k]) for k in range(n + 1)]
            new = "(" + str(r + 1) + "')"
            op = " + " + cb(ng(f)) if neg(f) else " - " + cb(f)
            say(" " + lab[r] + op + "*" + lab[c] + " -> " + new)
            lab[r] = new
            say("   " + eqn(M[r][:n], M[r][n], names))
    say("Back-substitute:")
    x = [None] * n
    for r in range(n - 1, -1, -1):
        s = M[r][n]
        txt = cs(M[r][n])
        for k in range(r + 1, n):
            if not zero(M[r][k]):
                s = s - mul(M[r][k], x[k])
                c = M[r][k]
                txt += (" + " + cb(ng(c)) if neg(c) else " - " + cb(c)) + "*" + cb(x[k])
        x[r] = dv(s, M[r][r])
        if txt != cs(M[r][n]):
            say(" " + names[r] + " = (" + txt + ")/" + cb(M[r][r]))
            say("   = " + cs(x[r]))
        else:
            say(" " + names[r] + " = " + cb(M[r][n]) + "/" + cb(M[r][r]) + " = " + cs(x[r]))
    return x
