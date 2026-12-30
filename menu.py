# menu.py - START HERE: A level Maths + OCR B Physics tools (fx-CG50).
# All the other files live in the ALEVEL folder; keep this one outside
# it. (If the files are loose, all in one place, this still works.)
try:
    from ALEVEL import kit
except ImportError:
    try:
        import kit
    except ImportError:
        kit = None
if kit is None:
    print("Can't find the tools.")
    print("Open the ALEVEL")
    print("folder and run start")
    print("from there instead.")
else:
    kit.AUTO = False   # the tools wait to be opened from the menu
    if kit.PKG:
        from ALEVEL import start
    else:
        import start
    start.main()
