# gas.py - kinetic theory, Boltzmann factor, thermal (OCR B)
try:
    from ALEVEL import kit
except ImportError:
    import kit
import math
try:
    from ALEVEL import form
    from ALEVEL.kit import num, say, show, fmt, sig, choose
    from ALEVEL.kit import echo, readln
except ImportError:
    import form
    from kit import num, say, show, fmt, sig, choose
    from kit import echo, readln

VARS = {
    "p": ("pressure", "Pa"), "V": ("volume", "m^3"), "n": ("moles", "mol"),
    "T": ("temperature", "K"), "N": ("number of molecules", "-"),
    "m": ("molecule mass", "kg"), "crms": ("rms speed", "m/s"),
    "Ek": ("mean KE per molecule", "J"), "E": ("energy", "J"),
    "f": ("Boltzmann factor", "-"), "M": ("mass", "kg"),
    "c": ("specific heat cap.", "J/kg/K"), "dT": ("temp change", "K"),
    "L": ("specific latent heat", "J/kg"), "P": ("power", "W"),
    "t": ("time", "s"), "p1": ("pressure 1", "Pa"), "V1": ("volume 1", "m^3"),
    "T1": ("temperature 1", "K"), "p2": ("pressure 2", "Pa"),
    "V2": ("volume 2", "m^3"), "T2": ("temperature 2", "K"),
}

SECTIONS = [
    ("Gas laws", [
        ("Ideal gas (n)", "p*V = n*R*T"),
        ("Ideal gas (N)", "p*V = N*kB*T"),
        ("Kinetic theory", "p*V = 1/3*N*m*crms^2"),
        ("Two states", "p1*V1/T1 = p2*V2/T2"),
        ("N from moles", "N = n*NA")]),
    ("Molecules", [
        ("Mean KE", "Ek = 3/2*kB*T"),
        ("rms speed", "1/2*m*crms^2 = 3/2*kB*T")]),
    ("Boltzmann", [
        ("Boltzmann factor", "f = e^(-E/(kB*T))")]),
    ("Heating", [
        ("Specific heat", "E = M*c*dT"),
        ("Latent heat", "E = M*L"),
        ("Electric heater", "P*t = M*c*dT")]),
]


def two_temps():
    echo("Boltzmann factor at two temps")
    E = num("energy E (J) [or eV*1.6e-19] = ")
    T1 = num("T1 (K) = ")
    T2 = num("T2 (K) = ")
    k = form.CONST["kB"][0]
    f1 = math.exp(-E / (k * T1))
    f2 = math.exp(-E / (k * T2))
    for T, f in ((T1, f1), (T2, f2)):
        say("T = " + fmt(T) + " K:")
        say(" E/kT = " + fmt(E) + "/(" + fmt(k) + " * " + fmt(T) + ")")
        say("      = " + fmt(E / (k * T)))
        say(" f = e^(-" + fmt(E / (k * T)) + ") = " + fmt(f))
    say("Ratio f2/f1 = " + fmt(f2 / f1))
    say("(rate of the process rises by about this factor)")
    show()


def celsius():
    C = num("temperature (deg C) = ")
    say("T = theta + 273")
    say("  = " + fmt(C) + " + 273 = " + fmt(C + 273) + " K")
    show()


def dflt(prompt, d):
    v = num(prompt + " [" + fmt(d) + "] = ", True)
    return d if v is None else v


def stages():
    echo("HEAT FOR A CHANGE OF STATE")
    echo("(water; EXE keeps [value])")
    m = num("mass (kg) = ")
    T1 = num("start temp (deg C) = ")
    T2 = num("end temp (deg C) = ")
    cool = T2 < T1
    if cool:
        T1, T2 = T2, T1

    def phase(T, word):
        if T < 0:
            return 0
        if T > 100:
            return 2
        if T == 0:
            return choose("At 0 C " + word + ":", ["ice", "water"]) - 1
        if T == 100:
            return choose("At 100 C " + word + ":", ["water", "steam"])
        return 1
    sp = phase(T1, "colder end is")
    ep = phase(T2, "hotter end is")
    ci = dflt("c ice", 2100.0) if sp == 0 else 0
    cw = dflt("c water", 4180.0) if sp <= 1 <= ep else 0
    cs = dflt("c steam", 2010.0) if ep == 2 else 0
    Lf = dflt("L fusion (melt)", 3.34e5) if sp == 0 < ep else 0
    Lv = dflt("L vaporise", 2.26e6) if sp < 2 == ep else 0
    say("E = m c dT to warm; E = m L to")
    say(" change state (temp stays fixed)")
    rng = [(-1e9, 0.0, ci, "ice"), (0.0, 100.0, cw, "water"), (100.0, 1e9, cs, "steam")]
    tot = 0.0
    n = 0
    for p in range(sp, ep + 1):
        lo = max(T1, rng[p][0])
        hi = min(T2, rng[p][1])
        if hi > lo:
            n += 1
            E = m * rng[p][2] * (hi - lo)
            say(str(n) + ") warm " + rng[p][3] + " " + fmt(lo) + " to " + fmt(hi) + " C:")
            say(" E = mc dT = " + fmt(m) + " * " + fmt(rng[p][2]) + " * " + fmt(hi - lo))
            say("   = " + fmt(E) + " J")
            tot += E
        if p < ep:
            n += 1
            L = Lf if p == 0 else Lv
            E = m * L
            say(str(n) + ") " + ("melt at 0 C" if p == 0 else "boil at 100 C") + ":")
            say(" E = mL = " + fmt(m) + " * " + fmt(L))
            say("   = " + fmt(E) + " J")
            tot += E
    if n > 1:
        say("Add the stages up:")
    say("TOTAL ENERGY = " + sig(tot) + " J")
    if cool:
        say("(cooling: this much is given OUT)")
    show()
    P = num("power (W) for time [skip] = ", True)
    if P:
        say("time = E/P = " + fmt(tot) + "/" + fmt(P) + " = " + sig(tot / P) + " s")
    show()


def slope(ts, ms):
    n = len(ts)
    mt = sum(ts) / n
    mm = sum(ms) / n
    return sum([(t - mt) * (x - mm) for t, x in zip(ts, ms)]) / sum([(t - mt) ** 2 for t in ts])


def lexpt():
    echo("LATENT HEAT EXPERIMENT")
    echo("Kettle/heater in water on a")
    echo("balance; mass falls as it boils")
    k = choose("Power from:", ["P given (W)", "V and I", "Joulemeter + time",
                               "Two powers (no loss)"])
    if k == 4:
        say("Two runs at different power:")
        say(" P1 = (dm/dt)1 L + h,")
        say(" P2 = (dm/dt)2 L + h (h = loss)")
        P1 = num("P1 (W) = ")
        r1 = num("rate 1 (kg/s) = ")
        P2 = num("P2 (W) = ")
        r2 = num("rate 2 (kg/s) = ")
        L = (P1 - P2) / (r1 - r2)
        say("Subtract: L = (P1 - P2)/(r1 - r2)")
        say(" = " + fmt(P1 - P2) + "/" + fmt(r1 - r2))
        say("L = " + sig(L) + " J/kg")
        say("heat loss h = " + sig(P1 - r1 * L) + " W")
        show()
        return
    if k == 1:
        P = num("P (W) = ")
    elif k == 2:
        V = num("V (V) = ")
        I = num("I (A) = ")
        P = V * I
        say("P = VI = " + fmt(V) + " * " + fmt(I) + " = " + fmt(P) + " W")
    else:
        E = num("energy E (J) = ")
        t = num("time t (s) = ")
        P = E / t
        say("P = E/t = " + fmt(E) + "/" + fmt(t) + " = " + fmt(P) + " W")
    if choose("Mass readings:", ["two readings", "table of t, m"]) == 1:
        v = kit.numsn("first: time(s),mass(kg) = ", 2)
        t1, m1 = v[0], v[-1]
        v = kit.numsn("later: time(s),mass(kg) = ", 2)
        t2, m2 = v[0], v[-1]
        r = (m1 - m2) / (t2 - t1)
        say("Mass boiled off = " + fmt(m1) + " - " + fmt(m2) + " = " + fmt(m1 - m2) + " kg")
        say(" in " + fmt(t2 - t1) + " s")
        say("Rate dm/dt = " + fmt(m1 - m2) + "/" + fmt(t2 - t1) + " = " + fmt(r) + " kg/s")
    else:
        ts = [0]
        while len(ts) < 2 or ts[0] == ts[-1]:
            ts = kit.nums("times (s) = ")
        ms = kit.numsn("masses (kg) = ", len(ts))
        r = -slope(ts, ms)
        say("Gradient of m against t (best fit)")
        say(" = " + fmt(-r) + " kg/s")
        say("Rate dm/dt = " + fmt(r) + " kg/s")
    say("Energy in = energy to boil:")
    say(" P t = m L, so P = (dm/dt) L")
    say(" L = P/(dm/dt) = " + fmt(P) + "/" + fmt(r))
    L = P / r
    say("L = " + sig(L) + " J/kg")
    say("(water: 2.26E6 J/kg) Heat lost to")
    say(" the air makes L come out TOO BIG.")
    say("Mass over time: m = m0 - (P/L) t")
    say(" falls by " + sig(r) + " kg every second")
    show()
    m0 = num("start mass m0 for a time [skip] = ", True)
    if m0:
        t = num("time t (s) = ")
        say("m = m0 - (P/L)t = " + fmt(m0) + " - " + fmt(r) + " * " + fmt(t))
        say(" = " + sig(m0 - r * t) + " kg")
        say("Boils dry after m0/rate = " + sig(m0 / r) + " s")
        show()


def shc():
    echo("SPECIFIC HEAT EXPERIMENT")
    k = choose("Data:", ["V, I, t, mass, temps", "Power + graph gradient"])
    m = num("mass (kg) = ")
    if k == 1:
        V = num("V (V) = ")
        I = num("I (A) = ")
        t = num("time (s) = ")
        T1 = num("start temp (C) = ")
        T2 = num("end temp (C) = ")
        E = V * I * t
        say("E = VIt = " + fmt(V) + " * " + fmt(I) + " * " + fmt(t) + " = " + fmt(E) + " J")
        say("E = mc dT, so c = E/(m dT)")
        say(" = " + fmt(E) + "/(" + fmt(m) + " * " + fmt(T2 - T1) + ")")
        c = E / (m * (T2 - T1))
    else:
        P = num("power P (W) = ")
        gr = num("gradient of T vs t (K/s) = ")
        say("P = mc (dT/dt), so c = P/(m * gradient)")
        say(" = " + fmt(P) + "/(" + fmt(m) + " * " + fmt(gr) + ")")
        c = P / (m * gr)
    say("c = " + sig(c) + " J/kg/K")
    say("Heat loss makes c TOO BIG: insulate,")
    say(" lid, start below room temp")
    show()


def mixing():
    echo("MIXING: final temperature")
    echo("(no change of state)")
    m1 = num("mass 1 (kg) = ")
    c1 = num("c1 [4180] = ", True) or 4180.0
    T1 = num("temp 1 (C) = ")
    m2 = num("mass 2 (kg) = ")
    c2 = num("c2 [4180] = ", True) or 4180.0
    T2 = num("temp 2 (C) = ")
    say("Heat lost by hot = heat gained by cold")
    say(" m1 c1 (T1 - T) = m2 c2 (T - T2)")
    T = (m1 * c1 * T1 + m2 * c2 * T2) / (m1 * c1 + m2 * c2)
    say(" T = (m1c1T1 + m2c2T2)/(m1c1 + m2c2)")
    say(" = " + fmt(m1 * c1 * T1 + m2 * c2 * T2) + "/" + fmt(m1 * c1 + m2 * c2))
    say("T = " + sig(T) + " C")
    show()


def method():
    j = choose("Method (6 marks):", ["Latent heat (boil)", "Latent heat (melt)",
                                     "Specific heat cap."])
    if j == 1:
        L = ["L OF VAPORISATION:",
             "1 Kettle/immersion heater in water",
             " on a top-pan balance; joulemeter",
             " (or V, I) measures energy.",
             "2 Bring to the boil FIRST, then",
             " start timing (only boiling now).",
             "3 Record mass m and energy E (or",
             " time t) at regular intervals.",
             "4 Plot m against E: gradient = 1/L",
             " (or rate dm/dt; L = P/(dm/dt)).",
             "5 Repeat at a different power to",
             " cancel heat loss: L = dP/d(rate).",
             "ERRORS: heat lost to air makes L",
             " too big; steam condensing back.",
             "SAFETY: steam scalds, keep wires dry"]
    elif j == 2:
        L = ["L OF FUSION:",
             "1 Crushed ice at 0 C in a funnel",
             " with a heater; beaker below.",
             "2 Control funnel with NO heater to",
             " find melting from the room.",
             "3 Switch on for time t; collect",
             " and weigh the melted water.",
             "4 m = (mass with heater) - (mass",
             " in control); E = VIt.",
             "5 L = E/m.",
             "ERRORS: room heat melts ice (the",
             " control corrects), wet ice."]
    else:
        L = ["SPECIFIC HEAT CAPACITY:",
             "1 Weigh the block/water (m).",
             "2 Heater + thermometer in holes,",
             " oil for contact; insulate.",
             "3 Record V, I and start temp;",
             " time with a stopwatch.",
             "4 Record temp every 30 s; plot T",
             " against t (straight part).",
             "5 c = P/(m * gradient), P = VI.",
             "ERRORS: heat loss -> c too big;",
             " thermometer lag (keep reading",
             " after switching off)."]
    for t in L:
        say(t)
    show()


def main():
    form.topic("GASES/THERMAL", VARS, SECTIONS, [("Boltzmann 2 temps", two_temps),
                                                 ("deg C to K", celsius),
                                                 ("Change of state", stages),
                                                 ("Latent heat expt", lexpt),
                                                 ("Specific heat expt", shc),
                                                 ("Mixing", mixing),
                                                 ("Method (6 marks)", method)])


kit.start(main)   # menu.py and test.py start tools themselves
