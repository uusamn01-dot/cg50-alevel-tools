# stats.py - binomial, normal, hypothesis tests, data (A level Maths)
try:
    from ALEVEL import kit
except ImportError:
    import kit
import math
try:
    from ALEVEL.kit import (say, show, fmt, choose, num, nums, settings)
    from ALEVEL.kit import echo, readln
except ImportError:
    from kit import say, show, fmt, choose, num, nums, settings
    from kit import echo, readln


def f4(x):
    return fmt(x, 4)


def P4(x):
    return "%.4f" % x


def pm(x):
    return (" - " + f4(-x)) if x < 0 else (" + " + f4(x))


def nth(k):
    s = "th" if 10 <= k % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(k % 10, "th")
    return str(k) + s


# ---------------- distributions ----------------

def ncr(n, r):
    if r < 0 or r > n:
        return 0
    r = min(r, n - r)
    c = 1
    for i in range(r):
        c = c * (n - i) // (i + 1)
    return c


def bpmf(n, p, r):
    return ncr(n, r) * p ** r * (1 - p) ** (n - r)


def bcdf(n, p, r):
    if r < 0:
        return 0.0
    return min(1.0, sum([bpmf(n, p, k) for k in range(min(r, n) + 1)]))


def erfc(x):
    # Numerical Recipes erfc, fractional error < 1.2e-7
    z = abs(x)
    t = 1 / (1 + 0.5 * z)
    r = t * math.exp(-z * z - 1.26551223 + t * (1.00002368 + t * (0.37409196 + t * (
        0.09678418 + t * (-0.18628806 + t * (0.27886807 + t * (-1.13520398 + t * (
            1.48851587 + t * (-0.82215223 + t * 0.17087277)))))))))
    return r if x >= 0 else 2 - r


def phi(z):
    return 1 - 0.5 * erfc(z / math.sqrt(2))


def inv_phi(p):
    lo, hi = -10.0, 10.0
    for i in range(70):
        m = (lo + hi) / 2
        if phi(m) < p:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


def t_cdf(t, v):
    # P(T <= t), Student t with integer v (A&S 26.7.3/4)
    th = math.atan(abs(t) / math.sqrt(v))
    s, c = math.sin(th), math.cos(th)
    if v % 2 == 0:
        term, tot = 1.0, 1.0
        for k in range(1, (v - 2) // 2 + 1):
            term *= c * c * (2 * k - 1) / (2 * k)
            tot += term
        A = s * tot
    else:
        if v == 1:
            A = 2 * th / math.pi
        else:
            term, tot = c, c
            for k in range(1, (v - 3) // 2 + 1):
                term *= c * c * (2 * k) / (2 * k + 1)
                tot += term
            A = 2 / math.pi * (th + s * tot)
    return 0.5 + A / 2 if t >= 0 else 0.5 - A / 2


# ---------------- inputs ----------------

def alpha_in():
    while True:
        s = readln("significance level (e.g. 5%) = ").strip().replace("%", "")
        try:
            a = kit.evals(s)
            a = a / 100 if a >= 1 else a
            if 0 < a < 0.5:
                return a
        except Exception:
            pass
        echo("Type e.g. 5% or 0.05")


def tail_in(par):
    return choose("H1:", [par + " < value", par + " > value", par + " != value"])


# ---------------- binomial ----------------

def m_binom():
    n = kit.whole("n = ", 1, 1000)
    p = num("p = ")
    say("X ~ B(" + str(n) + ", " + fmt(p, 6) + ")")
    say("mean = np = " + f4(n * p) + ", var = np(1-p) = " + f4(n * p * (1 - p)))
    show()
    while True:
        k = choose("Find:", ["P(X = r)", "P(X <= r)", "P(X >= r)", "P(a <= X <= b)"], True)
        if k == 0:
            return
        if k == 1:
            r = kit.whole("r = ", 0, n)
            say("P(X = " + str(r) + ") = " + str(n) + "C" + str(r) + " p^" + str(r) + " (1-p)^" + str(n - r))
            say(" = " + str(ncr(n, r)) + " * " + fmt(p, 6) + "^" + str(r) + " * " + fmt(1 - p, 6) + "^" + str(n - r))
            say(" = " + P4(bpmf(n, p, r)))
        elif k == 2:
            r = kit.whole("r = ", 0, n)
            cum(n, p, r)
        elif k == 3:
            r = kit.whole("r = ", 0, n)
            say("P(X >= " + str(r) + ") = 1 - P(X <= " + str(r - 1) + ")")
            c = cum(n, p, r - 1)
            say(" = 1 - " + P4(c) + " = " + P4(1 - c))
        else:
            a = kit.whole("a = ", 0, n)
            b = kit.whole("b = ", 0, n)
            say("P(" + str(a) + " <= X <= " + str(b) + ") = P(X <= " + str(b) + ") - P(X <= " + str(a - 1) + ")")
            hb = bcdf(n, p, b)
            ha = bcdf(n, p, a - 1)
            say(" = " + P4(hb) + " - " + P4(ha) + " = " + P4(hb - ha))
        show()


def cum(n, p, r):
    # narrated P(X <= r)
    say("P(X <= " + str(r) + ") = P(X=0) + ... + P(X=" + str(r) + ")")
    tot = 0.0
    for k in range(0, min(r, n) + 1):
        t = bpmf(n, p, k)
        tot += t
        if r <= 12:
            say(" P(X=" + str(k) + ") = " + str(ncr(n, k)) + " * " + fmt(p, 4) + "^" + str(k) + " * " + fmt(1 - p, 4) + "^" + str(n - k) + " = " + P4(t))
    say(" total = " + P4(tot))
    return tot


# ---------------- normal ----------------

def m_normal():
    mu = num("mean mu = ")
    sd = num("standard deviation sigma = ")
    say("X ~ N(" + fmt(mu, 6) + ", " + fmt(sd, 6) + "^2)")
    show()
    while True:
        k = choose("Find:", ["P(X < a)", "P(X > a)", "P(a < X < b)", "a: P(X < a) = p",
                             "a: P(X > a) = p"], True)
        if k == 0:
            return
        if k in (1, 2):
            a = num("a = ")
            z = (a - mu) / sd
            say("z = (a - mu)/sigma = (" + fmt(a, 6) + " - " + fmt(mu, 6) + ")/" + fmt(sd, 6) + " = " + f4(z))
            pz = phi(z)
            if k == 1:
                say("P(X < " + fmt(a, 6) + ") = P(Z < " + f4(z) + ") = " + P4(pz))
            else:
                say("P(X > " + fmt(a, 6) + ") = 1 - P(Z < " + f4(z) + ")")
                say(" = 1 - " + P4(pz) + " = " + P4(1 - pz))
        elif k == 3:
            a = num("a = ")
            b = num("b = ")
            za = (a - mu) / sd
            zb = (b - mu) / sd
            say("z1 = (" + fmt(a, 6) + " - " + fmt(mu, 6) + ")/" + fmt(sd, 6) + " = " + f4(za))
            say("z2 = (" + fmt(b, 6) + " - " + fmt(mu, 6) + ")/" + fmt(sd, 6) + " = " + f4(zb))
            say("P = P(Z < " + f4(zb) + ") - P(Z < " + f4(za) + ")")
            say(" = " + P4(phi(zb)) + " - " + P4(phi(za)) + " = " + P4(phi(zb) - phi(za)))
        else:
            p = num("p = ")
            pp = p if k == 4 else 1 - p
            if k == 5:
                say("P(X > a) = " + fmt(p, 6) + " -> P(X < a) = " + fmt(pp, 6))
            z = inv_phi(pp)
            say("Inverse normal: z = " + f4(z))
            say("a = mu + z sigma = " + fmt(mu, 6) + pm(z) + " * " + fmt(sd, 6))
            say(" = " + f4(mu + z * sd))
        show()


def m_findparams():
    k = choose("Unknown:", ["mu (sigma known)", "sigma (mu known)", "both (2 conditions)"])
    if k < 3:
        known = num("sigma = " if k == 1 else "mu = ")
    say("Use conditions P(X < a) = p:")
    conds = []
    for i in range(1 if k < 3 else 2):
        a = num("a" + str(i + 1) + " = ")
        p = num("P(X < a" + str(i + 1) + ") = ")
        z = inv_phi(p)
        say(" P(Z < z) = " + fmt(p, 6) + " -> z = " + f4(z))
        say(" (" + fmt(a, 6) + " - mu)/sigma = " + f4(z))
        conds.append((a, z))
    if k == 1:
        a, z = conds[0]
        mu = a - z * known
        say("mu = a - z sigma = " + fmt(a, 6) + pm(-z) + " * " + fmt(known, 6) + " = " + f4(mu))
    elif k == 2:
        a, z = conds[0]
        sd = (a - known) / z
        say("sigma = (a - mu)/z = (" + fmt(a, 6) + " - " + fmt(known, 6) + ")/" + f4(z) + " = " + f4(sd))
    else:
        (a1, z1), (a2, z2) = conds
        say("mu + " + f4(z1) + " sigma = " + fmt(a1, 6) + "  (1)")
        say("mu + " + f4(z2) + " sigma = " + fmt(a2, 6) + "  (2)")
        sd = (a2 - a1) / (z2 - z1)
        say("(2)-(1): " + f4(z2 - z1) + " sigma = " + fmt(a2 - a1, 6))
        say(" sigma = " + f4(sd))
        mu = a1 - z1 * sd
        say(" mu = " + fmt(a1, 6) + " - " + f4(z1) + " * " + f4(sd) + " = " + f4(mu))
    show()


# ---------------- hypothesis tests ----------------

def m_btest():
    n = kit.whole("n = ", 1, 1000)
    p0 = num("p under H0 = ")
    t = tail_in("p")
    a = alpha_in()
    xs = readln("observed x (blank: just the\ncritical region) = ").strip()
    sym = ["<", ">", "!="][t - 1]
    say("H0: p = " + fmt(p0, 6) + "   H1: p " + sym + " " + fmt(p0, 6))
    say("Under H0, X ~ B(" + str(n) + ", " + fmt(p0, 6) + ")")
    aa = a / 2 if t == 3 else a
    if t == 3:
        say("Two-tailed: " + fmt(a, 6) + "/2 = " + fmt(aa, 6) + " in each tail")
    crit = []
    if t in (1, 3):
        c = -1
        while c + 1 <= n and bcdf(n, p0, c + 1) <= aa:
            c += 1
        say("Lower tail:")
        if c >= 0:
            say(" P(X <= " + str(c) + ") = " + P4(bcdf(n, p0, c)) + " <= " + fmt(aa, 6))
        say(" P(X <= " + str(c + 1) + ") = " + P4(bcdf(n, p0, c + 1)) + " > " + fmt(aa, 6))
        if c >= 0:
            say(" critical region X <= " + str(c))
            crit.append(("<=", c, bcdf(n, p0, c)))
        else:
            say(" no lower critical region")
    if t in (2, 3):
        c = n + 1
        while c - 1 >= 0 and 1 - bcdf(n, p0, c - 2) <= aa:
            c -= 1
        say("Upper tail:")
        if c <= n:
            say(" P(X >= " + str(c) + ") = " + P4(1 - bcdf(n, p0, c - 1)) + " <= " + fmt(aa, 6))
        say(" P(X >= " + str(c - 1) + ") = " + P4(1 - bcdf(n, p0, c - 2)) + " > " + fmt(aa, 6))
        if c <= n:
            say(" critical region X >= " + str(c))
            crit.append((">=", c, 1 - bcdf(n, p0, c - 1)))
        else:
            say(" no upper critical region")
    if crit:
        say("Actual significance level = " + P4(sum([x[2] for x in crit])))
    if xs:
        try:
            x = int(round(kit.evals(xs)))
        except Exception:
            echo("x must be a whole number")
            show()
            return
        lower = (t == 1) or (t == 3 and x < n * p0)
        if lower:
            pv = bcdf(n, p0, x)
            say("p-value: P(X <= " + str(x) + ") = " + P4(pv))
        else:
            pv = 1 - bcdf(n, p0, x - 1)
            say("p-value: P(X >= " + str(x) + ") = 1 - P(X <= " + str(x - 1) + ") = " + P4(pv))
        verdict(pv, aa)
    show()


def verdict(pv, aa):
    if pv <= aa:
        say(P4(pv) + " <= " + fmt(aa, 6) + ": significant.")
        say("REJECT H0 - there is evidence to support H1 (in context).")
    else:
        say(P4(pv) + " > " + fmt(aa, 6) + ": not significant.")
        say("Do NOT reject H0 - insufficient evidence to support H1.")


def m_ntest():
    mu0 = num("mu under H0 = ")
    sd = num("sigma (population) = ")
    n = kit.whole("sample size n = ", 1)
    xb = num("sample mean = ")
    t = tail_in("mu")
    a = alpha_in()
    sym = ["<", ">", "!="][t - 1]
    say("H0: mu = " + fmt(mu0, 6) + "   H1: mu " + sym + " " + fmt(mu0, 6))
    se = sd / math.sqrt(n)
    say("Under H0, Xbar ~ N(" + fmt(mu0, 6) + ", " + fmt(sd, 6) + "^2/" + str(n) + ")")
    say(" standard error = " + fmt(sd, 6) + "/sqrt(" + str(n) + ") = " + f4(se))
    z = (xb - mu0) / se
    say("z = (" + fmt(xb, 6) + " - " + fmt(mu0, 6) + ")/" + f4(se) + " = " + f4(z))
    aa = a / 2 if t == 3 else a
    if t == 1 or (t == 3 and z < 0):
        pv = phi(z)
        say("p-value = P(Z < " + f4(z) + ") = " + P4(pv))
        zc = inv_phi(aa)
    else:
        pv = 1 - phi(z)
        say("p-value = P(Z > " + f4(z) + ") = " + P4(pv))
        zc = inv_phi(1 - aa)
    say("critical z = " + f4(zc) + " -> critical mean")
    say(" = " + fmt(mu0, 6) + pm(zc) + " * " + f4(se) + " = " + f4(mu0 + zc * se))
    if t == 3:
        say("Two-tailed: compare the tail")
        say(" probability with " + fmt(aa, 4) + " (half of " + fmt(a, 4) + ")")
        say("Critical region: xbar < " + f4(mu0 - abs(zc) * se))
        say(" or xbar > " + f4(mu0 + abs(zc) * se))
    verdict(pv, aa)
    show()


def r_crit(n, a, two):
    v = n - 2
    aa = a / 2 if two else a
    lo, hi = 0.0, 1000.0
    for i in range(80):
        m = (lo + hi) / 2
        if 1 - t_cdf(m, v) > aa:
            lo = m
        else:
            hi = m
    t = (lo + hi) / 2
    return t / math.sqrt(t * t + v)


def m_rtest():
    k = choose("Data:", ["I have r", "Calculate r"])
    if k == 1:
        r = num("r = ")
        n = kit.whole("n = ", 3, 10000)
    else:
        r, n = pmcc(True)
    t = choose("H1:", ["rho < 0", "rho > 0", "rho != 0"])
    a = alpha_in()
    say("H0: rho = 0   H1: rho " + ["< 0", "> 0", "!= 0"][t - 1])
    rc = r_crit(n, a, t == 3)
    say("Critical value (n = " + str(n) + ", " + fmt(100 * a, 4) + "% " + ("two" if t == 3 else "one") + "-tailed)")
    say(" = " + P4(rc))
    sig = (t == 1 and r < -rc) or (t == 2 and r > rc) or (t == 3 and abs(r) > rc)
    say("r = " + P4(r) + (" is beyond " if sig else " is not beyond ") + ("-" if t == 1 else "") + P4(rc))
    if sig:
        say("REJECT H0: evidence of " + ["negative", "positive", "some"][t - 1])
        say("correlation.")
    else:
        say("Do NOT reject H0: no significant evidence of correlation.")
    show()


# ---------------- data ----------------

def quartile(s, frac):
    # Edexcel rule: position n*frac; not whole -> round up; whole -> average
    n = len(s)
    pos = n * frac
    if abs(pos - round(pos)) < 1e-9:
        k = int(round(pos))
        return (s[k - 1] + s[k]) / 2, nth(k) + " & " + nth(k + 1) + " avg"
    k = int(kit.floor(pos)) + 1
    return s[k - 1], nth(k) + " value"


def m_data():
    xs = nums("Data (commas):\n")
    s = sorted(xs)
    n = len(s)
    Sx = sum(s)
    Sxx = sum([x * x for x in s])
    say("n = " + str(n) + ", Sx = " + fmt(Sx, 6) + ", Sx^2 = " + fmt(Sxx, 6))
    m = Sx / n
    say("mean = Sx/n = " + fmt(m, 6))
    var = Sxx / n - m * m
    say("variance = Sx^2/n - mean^2")
    say(" = " + fmt(Sxx / n, 6) + " - " + fmt(m, 6) + "^2 = " + fmt(var, 6))
    sd = math.sqrt(max(var, 0))
    say("sd = " + fmt(sd, 6))
    if n > 1:
        say("(sample s, divide by n-1: " + fmt(math.sqrt(max(var, 0) * n / (n - 1)), 6) + ")")
    say("Ordered: " + ", ".join([fmt(x, 5) for x in s]))
    q1, w1 = quartile(s, 0.25)
    q2, w2 = quartile(s, 0.5)
    q3, w3 = quartile(s, 0.75)
    say("Q1 = " + fmt(q1, 6) + " (" + w1 + ")")
    say("median = " + fmt(q2, 6) + " (" + w2 + ")")
    say("Q3 = " + fmt(q3, 6) + " (" + w3 + ")")
    iqr = q3 - q1
    say("IQR = " + fmt(iqr, 6))
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    say("Outlier fences Q1-1.5IQR, Q3+1.5IQR:")
    say(" " + fmt(lo, 6) + " and " + fmt(hi, 6))
    out = [x for x in s if x < lo or x > hi]
    say(" outliers: " + (", ".join([fmt(x, 6) for x in out]) if out else "none"))
    out2 = [x for x in s if abs(x - m) > 2 * sd]
    say("mean +/- 2sd: " + fmt(m - 2 * sd, 6) + " to " + fmt(m + 2 * sd, 6))
    say(" outside: " + (", ".join([fmt(x, 6) for x in out2]) if out2 else "none"))
    show()


def m_grouped():
    echo("Each class: lower,upper,freq")
    k = kit.whole("number of classes = ", 1, 30)
    rows = []
    for i in range(k):
        v = nums("class " + str(i + 1) + ": ")
        rows.append(v)
    n = sum([r[2] for r in rows])
    Sfx = 0.0
    Sfx2 = 0.0
    say("class | mid x | f | fx")
    for lo, hi, f in rows:
        x = (lo + hi) / 2
        Sfx += f * x
        Sfx2 += f * x * x
        say(" " + fmt(lo, 5) + "-" + fmt(hi, 5) + " | " + fmt(x, 5) + " | " + fmt(f, 5) + " | " + fmt(f * x, 6))
    m = Sfx / n
    say("n = " + fmt(n, 6) + ", Sfx = " + fmt(Sfx, 6) + ", Sfx^2 = " + fmt(Sfx2, 6))
    say("mean = Sfx/n = " + fmt(m, 6))
    var = Sfx2 / n - m * m
    say("sd = sqrt(Sfx^2/n - mean^2) = " + fmt(math.sqrt(max(var, 0)), 6))
    for lab, fr in (("Q1", 0.25), ("median", 0.5), ("Q3", 0.75)):
        pos = n * fr
        cf = 0.0
        for lo, hi, f in rows:
            if cf + f >= pos:
                val = lo + (pos - cf) / f * (hi - lo)
                say(lab + ": position " + fmt(pos, 5) + " in " + fmt(lo, 5) + "-" + fmt(hi, 5))
                say(" " + fmt(lo, 5) + " + (" + fmt(pos, 5) + " - " + fmt(cf, 5) + ")/" + fmt(f, 5) + " * " + fmt(hi - lo, 5) + " = " + fmt(val, 6))
                break
            cf += f
    show()


def pmcc(quiet=False):
    xs = nums("x values: ")
    ys = nums("y values: ")
    n = len(xs)
    Sx, Sy = sum(xs), sum(ys)
    Sxx = sum([x * x for x in xs]) - Sx * Sx / n
    Syy = sum([y * y for y in ys]) - Sy * Sy / n
    Sxy = sum([x * y for x, y in zip(xs, ys)]) - Sx * Sy / n
    say("Sxx = Sx^2 - (Sx)^2/n = " + fmt(Sxx, 6))
    say("Syy = " + fmt(Syy, 6) + ", Sxy = " + fmt(Sxy, 6))
    r = Sxy / math.sqrt(Sxx * Syy)
    say("r = Sxy/sqrt(Sxx Syy) = " + P4(r))
    if not quiet:
        b = Sxy / Sxx
        a = Sy / n - b * Sx / n
        say("Regression y = a + bx:")
        say(" b = Sxy/Sxx = " + fmt(b, 6))
        say(" a = ybar - b xbar = " + fmt(a, 6))
        show()
    return r, n


def main():
    kit.menu("== STATISTICS ==", [("Binomial", m_binom), ("Normal", m_normal),
                                  ("Find mu or sigma", m_findparams),
                                  ("Binomial test", m_btest),
                                  ("Normal mean test", m_ntest),
                                  ("Correlation test", m_rtest),
                                  ("Data summary", m_data),
                                  ("Grouped data", m_grouped),
                                  ("PMCC + regression", pmcc)])


kit.start(main)   # menu.py and test.py start tools themselves
