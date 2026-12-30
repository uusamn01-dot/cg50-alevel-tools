# start.py - the main menu: opens every tool from one place (fx-CG50)
# Run menu.py (outside the ALEVEL folder), or this file from inside it.
try:
    from ALEVEL import kit
    from ALEVEL import frac
    from ALEVEL.kit import echo, choose, say, show
except ImportError:
    import kit
    import frac
    from kit import echo, choose, say, show

PHYS = [("SUVAT", "suvat"), ("Uncertainty", "unc"), ("Log graphs", "loggr"),
        ("Capacitors", "cap"), ("SHM", "shm"), ("Gravity + circular", "grav"),
        ("Fields + induction", "elec"), ("Nuclear", "nuc"),
        ("Latent heat + gas", "gas"), ("Space+relativity", "space"),
        ("Circuits", "circ"), ("Waves + quantum", "waves"),
        ("Momentum+forces", "matmo"), ("Units + constants", "units")]
MATHS = [("Sequences", "seq"), ("Differentiation", "diff"),
         ("Integration", "integ"), ("Numerical methods", "numeth"),
         ("Trig", "trig"), ("Functions", "func"), ("Algebra", "alg"),
         ("Quadratics", "quad"), ("Exp + logs", "expo"),
         ("Statistics", "stats"), ("Mechanics", "mech"),
         ("Coords + vectors", "coord")]

LOADED = {}
CUR = [None]


def drop(name):
    # forget a tool so its memory can be reused
    LOADED.pop(name, None)
    kit.unload(name)


def run(label, name):
    # keep only the tool in use in memory; reopening it is instant
    if CUR[0] and CUR[0] != name:
        drop(CUR[0])
    CUR[0] = name
    echo(("Opening " + label if len(label) < 10 else label) + "...")
    kit.CNT[0] = 0   # loading note: fine if the tool's menu covers it
    try:
        m = LOADED.get(name)
        if m is None:
            kit.AUTO = False
            m = kit.load(name)
            LOADED[name] = m
        m.main()
    except MemoryError:
        drop(name)
        CUR[0] = None
        echo("Out of memory: quit")
        echo("(0) and run menu")
        echo("again.")
    except KeyboardInterrupt:
        del kit.OUT[:]
    except ImportError as ex:
        drop(name)
        m = str(ex)
        if "name" in m and "module" not in m:
            echo("Problem loading " + name + ":")
            echo(" " + m)
        else:
            echo("Missing file: " + m)
            echo("(copy the ALEVEL")
            echo(" folder again)")
    except Exception as ex:
        drop(name)
        echo("Problem: " + kit.friendly(ex))


def help_():
    # each block stays together on one screen
    for t in ["HOW TO USE",
              "Menus: type the\n number, then EXE.\n 0 = back a level.\n"
              " EXE alone = more\n options.",
              "Working: EXE = next\n screen, - = back a\n screen, Q = answer.",
              "Q at a question =\n cancel it.",
              "M anywhere = this\n main menu.\nMain menu 0 = quit.",
              "KEYS: [^] [x2] [x]\n [/] [(-)] [ln]\n [log] [sin] all OK.\n"
              " SHIFT [x2] = root\n [x10^x] = E",
              "Fractions: 3/4 with\n the [/] key.\nBrackets left open\n"
              " close themselves.",
              "ln( or log( = ln,\n log10( or lg( =\n log base 10.",
              "[5] after a question\n = EXE alone keeps 5",
              "Constants as values:\n g c h qe me u NA R",
              "Calculator: option 3\nKey test: option 5\nSettings: in each\n"
              " tool's menu.",
              "No stored programs\n in exams: delete\n them before one!"]:
        say(t)
    show()


def calc():
    # a calculator inside the program: exact fractions and surds,
    # powers, roots, trig in degrees, and ans for the last answer
    try:
        from ALEVEL import core
    except ImportError:
        import core
    kit.ANG = "deg"
    echo("CALCULATOR (degrees)")
    echo("e.g. 3/4+5/6, 2^10,")
    echo(" sqrt(50), 20sin(30)")
    echo("ans = last answer.")
    echo("EXE alone = back")
    ans = None
    atxt = None
    while True:
        s = kit.readln("calc: ").strip()
        if s == "":
            return
        t = s.lower()
        if atxt is not None:
            t = t.replace("ans", "(" + atxt + ")")
        elif "ans" in t:
            echo("No answer yet")
            continue
        try:
            v = kit.evals(t)
        except Exception:
            echo("Can't work that out")
            continue
        exact = None
        trig = False
        for f in ("sin", "cos", "tan", "sec", "cot"):
            if f in t:
                trig = True
        if not trig:
            try:
                e = core.simp(core.parse(t))
                core.ev(e, {})
                exact = core.pr(e)
            except Exception:
                exact = None
        if exact is None:
            q = frac.frac_of(v, 1000)
            if abs(q.f() - v) < 1e-12 * (1 + abs(v)) and not q.isint():
                exact = str(q)
        dec = kit.fmt(v, 10)
        echo(" = " + (exact + " = " if exact and exact != dec else "") + dec)
        ans = v
        atxt = exact if (exact and "." not in exact) else repr(v)


def main():
    while True:
        try:
            s = choose("== A LEVEL TOOLS ==",
                       ["Physics", "Maths", "Calculator", "How to use",
                        "Checks"], True, "Quit")
        except kit.Home:
            continue
        except KeyboardInterrupt:
            s = 0
        if s == 0:
            kit.bye()
            return
        try:
            if s == 3:
                calc()
                continue
            if s == 4:
                help_()
                continue
            if s == 5:
                k = choose("CHECKS", ["Health + key test",
                                      "Self-test (slow)"], True)
                if k:
                    run(("Health check", "Self-test")[k - 1],
                        ("check", "test")[k - 1])
                continue
            items = PHYS if s == 1 else MATHS
            while True:
                try:
                    k = choose("== " + ("PHYSICS" if s == 1 else "MATHS") + " ==",
                               [x[0] for x in items], True)
                except KeyboardInterrupt:
                    k = 0
                if k == 0:
                    break
                run(items[k - 1][0], items[k - 1][1])
                kit.settle()
        except (KeyboardInterrupt, kit.Home):
            del kit.OUT[:]


if kit.AUTO:   # menu.py and test.py start it themselves
    main()
