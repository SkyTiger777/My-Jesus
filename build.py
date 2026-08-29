# -*- coding: utf-8 -*-
"""Складання index.html із модулів у parts/.

   Порядок частин важливий: head → css → розмітка → графіка → застосунок.
   Після склеювання число молитов у мета-теґах підставляється з самих даних,
   щоб заголовок ніколи не розходився з тим, що лежить у data/.
"""
import io, os, re, json, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)

PARTS = ["01-head.html", "02-css.html", "03-body.html", "05-webgl.html", "06-app.html"]

def build():
    out = []
    for name in PARTS:
        path = os.path.join("parts", name)
        if not os.path.exists(path):
            raise SystemExit("Немає частини: " + path)
        out.append(io.open(path, encoding="utf-8").read())
    s = "".join(out)

    n = count_prayers()
    if n:
        s = re.sub(r"1\d{3} молитов",  "%d молитов" % n, s)
        s = re.sub(r"1\d{3} текстів",  "%d текстів" % n, s)

    v = data_version()
    s = stamp(s, v)

    with io.open("index.html", "w", encoding="utf-8") as f:
        f.write(s)

    build_sw(v)
    report(s, n)

def stamp(text, v):
    """__V__ — мітка для адрес (?v=…), __VERSION__ — гола мітка для імен сховищ."""
    return text.replace("__V__", "?v=" + v if v else "").replace("__VERSION__", v or "dev")

def build_sw(v):
    src = os.path.join("parts", "07-sw.js")
    if not os.path.exists(src):
        print("! parts/07-sw.js не знайдено — sw.js не складаю")
        return
    with io.open("sw.js", "w", encoding="utf-8") as f:
        f.write(stamp(io.open(src, encoding="utf-8").read(), v))
    print("sw.js: %.1f КБ" % (os.path.getsize("sw.js") / 1024))

def data_version():
    """Коротка мітка за вмістом усього data/. Змінюється лише тоді, коли
       справді змінилися дані, тож кеш браузера не скидається дарма."""
    if not os.path.isdir("data"):
        return ""
    h = hashlib.sha1()
    for name in sorted(os.listdir("data")):
        path = os.path.join("data", name)
        h.update(name.encode("utf-8"))
        h.update(str(os.path.getsize(path)).encode("ascii"))
        with io.open(path, "rb") as f:
            h.update(f.read())
    return h.hexdigest()[:10]

def count_prayers():
    path = os.path.join("data", "index.js")
    if not os.path.exists(path):
        print("! data/index.js не знайдено — число молитов у метаданих лишаю як є")
        return 0
    src = io.open(path, encoding="utf-8").read()
    m = re.search(r"items:(\[.*\])\};", src, re.S)
    return len(json.loads(m.group(1))) if m else 0

def report(s, n):
    print("index.html: %.0f КБ" % (len(s.encode("utf-8")) / 1024))
    if n:
        print("молитов у метаданих: %d" % n)
    m = re.search(r'data/index\.js\?v=(\w+)', s)
    if m:
        print("мітка версії даних: %s" % m.group(1))
    if os.path.isdir("data"):
        files = os.listdir("data")
        total = sum(os.path.getsize(os.path.join("data", f)) for f in files)
        print("data/: %.2f МБ у %d файлах" % (total / 1048576, len(files)))

if __name__ == "__main__":
    build()
