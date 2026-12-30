# check.py - health check of the calculator's Python, and a key test
# that marks itself: each key either says OK or shows what it typed.
# Open it from the main menu (5: Checks) or run it on its own.


def depth(n):
    try:
        return depth(n + 1) if n < 150 else n
    except RuntimeError:
        return n


def getkit():
    try:
        from ALEVEL import kit
    except ImportError:
        try:
            import kit
        except ImportError:
            return None
    return kit


# (what to press, the value it should give)
KEYS = [("2 [^] 3", 8.0),
        ("5 [x2]", 25.0),
        ("SHIFT[x2] 16", 4.0),            # square root
        ("3 [div] 4", 0.75),
        ("3 [times] 4", 12.0),
        ("[(-)]5 [+] 2", -3.0),
        ("2 [x10^x] 3", 2000.0),
        ("SHIFT[x10^x]", 3.141592653589793),   # pi
        ("[ln] 10", 2.302585092994046),
        ("[log] 100", 2.0),
        ("SHIFT[ln] 2", 7.38905609893065),     # e^x
        ("[sin] 30", 0.5),
        ("4 SHIFT[)]", 0.25),             # x^-1
        ("3 [frac key] 4", 0.75)]


def keys(kit):
    kit.ANG = "deg"
    kit.echo("KEY TEST: press the")
    kit.echo("keys shown, then")
    kit.echo("EXE. Brackets close")
    kit.echo("by themselves. EXE")
    kit.echo("alone skips a key.")
    bad = []
    done = 0
    for i in range(len(KEYS)):
        how, want = KEYS[i]
        s = kit.readln(str(i + 1) + ") " + how + ": ")
        if not s.strip():
            continue
        done += 1
        try:
            v = kit.evals(s)
        except Exception:
            v = None
        ok = v is not None and abs(v - want) < 1e-6 * (1 + abs(want))
        if ok:
            kit.echo("  OK")
        else:
            kit.echo("  NO - it typed " + repr(s))
            bad.append(str(i + 1) + ") typed " + repr(s))
    kit.say("KEYS: " + str(done - len(bad)) + "/" + str(done) + " work")
    for b in bad:
        kit.say(b)
    if bad:
        kit.say("Tell Claude these")
        kit.say("lines.")
    kit.show()


def health(kit):
    out = ["HEALTH CHECK"]
    have = []
    for m in ("sys", "gc", "time"):
        try:
            __import__(m)
            have.append(m)
        except ImportError:
            pass
    out.append("modules: " + (" ".join(have) or "none extra"))
    import math
    gone = [f for f in ("sqrt", "exp", "log", "sin", "cos", "tan", "asin",
                        "acos", "atan", "atan2", "radians", "degrees",
                        "floor", "ceil", "pi", "e") if not hasattr(math, f)]
    out.append("math: " + ("OK" if not gone else "lacks " + " ".join(gone)))
    try:
        ok = eval("2+3*4", {}) == 14
    except Exception:
        ok = False
    out.append("eval: " + ("OK" if ok else "PROBLEM"))
    d = depth(0)
    out.append("call depth: " + str(d) + ("+" if d >= 150 else "") +
               (" OK" if d >= 50 else " PROBLEM"))
    if kit is None:
        out.append("kit.py: MISSING")
    else:
        out.append("files: " + ("ALEVEL folder" if kit.PKG else "loose"))
        try:
            try:
                from ALEVEL.cas import simp, parse, der, pr
            except ImportError:
                from cas import simp, parse, der, pr
            r = pr(der(simp(parse("x^2 sin(x)")), "x"))
            out.append("engine: " + ("OK" if "cos" in r else "PROBLEM " + r))
        except Exception as ex:
            out.append("engine PROBLEM: " + str(ex))
    try:
        import gc
        gc.collect()
        out.append("free memory: " + str(gc.mem_free() // 1024) + " KB")
    except Exception:
        # no mem_free: measure by filling memory (freed after)
        blocks = []
        try:
            while len(blocks) < 400:
                blocks.append(bytearray(8192))
        except MemoryError:
            pass
        kb = len(blocks) * 8
        blocks = None
        out.append("free memory: ~" + str(kb) + " KB" + ("+" if kb >= 3200 else ""))
    return out


def main():
    kit = getkit()
    out = health(kit)
    if kit is None:
        for t in out:
            print(t)
        return
    for t in out:
        kit.say(t)
    kit.show()
    try:
        keys(kit)
    except KeyboardInterrupt:
        kit.echo("-- key test stopped --")
    kit.echo("Last: press AC/ON")
    try:
        input("now (not EXE): ")
        kit.echo("AC/ON: just typed")
    except KeyboardInterrupt:
        kit.echo("AC/ON cancels: OK")
    kit.CNT[0] = 0
    kit.echo("Check finished.")


_k = getkit()
if _k is None or _k.AUTO:   # the main menu starts it itself
    main()
