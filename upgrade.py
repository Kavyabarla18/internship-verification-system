from pathlib import Path
p = Path("app/features.py")
s = p.read_text(encoding="utf-8")
old = '    text = " ".join(texts)\n'
new = old + '''    if len(text) < 500:
        try:
            from .render import render_text
            text = render_text(url)
        except Exception as e:
            print("RENDER ERROR:", repr(e))
'''
if "render_text" in s: print("Already upgraded")
elif old in s:
    p.write_text(s.replace(old, new), encoding="utf-8"); print("Upgraded")
else: print("NOT FOUND: send me app/features.py")
