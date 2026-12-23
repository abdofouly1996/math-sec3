#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Builds the math-sec3 site: lesson pages + index from content/*.py"""
import glob, html, importlib.util, json, os, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = ROOT
SITE = "منهج الثانوي"

SECTIONS = [
    ("pure", "الرياضيات البحتة", "رياضيات بحتة · علمي علوم وعلمي رياضة", [
        ("u1", "الوحدة الأولى: نظرية ذات الحدين"),
        ("u2", "الوحدة الثانية: الأعداد المركبة"),
        ("u3", "الوحدة الثالثة: الهندسة والقياس في بعدين وثلاثة أبعاد"),
        ("u4", "الوحدة الرابعة: الخطوط المستقيمة والمستويات في الفراغ"),
        ("u5", "الوحدة الأولى: الاشتقاق وتطبيقاته"),
        ("u6", "الوحدة الثانية: سلوك الدالة ورسم المنحنيات"),
        ("u7", "الوحدة الثالثة: التكامل المحدد وتطبيقاته"),
    ]),
    ("applied", "الرياضيات التطبيقية", "رياضيات تطبيقية · علمي رياضة", [
        ("s1", "الاستاتيكا · الوحدة الأولى: العزوم"),
        ("s2", "الاستاتيكا · الوحدة الثانية: القوى المستوية"),
        ("s3", "الاستاتيكا · الوحدة الثالثة: الازدواجات"),
        ("d1", "الديناميكا · الوحدة الأولى: الحركة في خط مستقيم"),
        ("d2", "الديناميكا · الوحدة الثانية: تطبيقات على قوانين نيوتن"),
        ("d3", "الديناميكا · الوحدة الثالثة: الشغل والطاقة والقدرة"),
    ]),
]

HEAD = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#1d4ed8">
<title>{title} | الرياضيات — الثالث الثانوي</title>
<link rel="stylesheet" href="styles.css?v=4">
</head>
<body>
<header class="appbar">
  <a class="back" href="index.html" aria-label="رجوع">›</a>
  <span class="ttl">الرياضيات · الثالث الثانوي</span>
  <div class="crumbs">{crumbs}</div>
</header>
<main class="container">
"""

FOOT = """  <p class="foot">
    <b>شرح من تأليفنا</b> مبني على منهج وزارة التربية والتعليم المصرية للصف الثالث الثانوي 2026 / 2027 — {ref}.<br>
    النص مش منقول من كتاب الوزارة، والموقع مش بينشر ملفات الوزارة.
  </p>
  <p class="designer">تم التصميم بواسطة Abdulrahman El-Fouly</p>
</main>
<script src="player.js"></script>
<script>window.QUIZ = {quiz};</script>
<script src="quiz.js"></script>
</body>
</html>
"""

PLAYER = """  <section class="player">
    <div class="top">
      <span class="ic"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><path d="M4 14v-2a8 8 0 0 1 16 0v2"/><path d="M4 14h2.5a1 1 0 0 1 1 1v4a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1zM20 14h-2.5a1 1 0 0 0-1 1v4a1 1 0 0 0 1 1H19a1 1 0 0 0 1-1z"/></svg></span>
      <div>
        <b>الشرح الصوتي</b>
        <small>صوت مدرس مصري · نفس الدرس بالعامية المصرية</small>
      </div>
    </div>
    <div class="row">
      <button class="pbtn" id="playBtn" aria-label="تشغيل">▶</button>
      <div class="pbody">
        <div class="bars" id="bars"></div>
        <input type="range" id="seek" min="0" max="100" value="0" step="0.1" aria-label="موضع التشغيل">
        <div class="ptime"><span id="cur">0:00</span><span id="dur">--:--</span></div>
      </div>
      <button class="speed" id="speed">1×</button>
    </div>
    <audio id="audio" src="audio/lesson{n}.mp3" preload="metadata"></audio>
  </section>

  <article>
{body}
  </article>

  <section class="quiz" id="quiz">
    <div class="quiz-head">
      <h2>اختبر نفسك</h2>
      <span class="cnt" id="cnt">0 من 5</span>
    </div>
    <p class="quiz-sub">5 أسئلة اختيار من متعدد · التصحيح فوري مع تفسير لكل إجابة</p>
    <div id="qlist"></div>
    <div class="result" id="result">
      <div class="ring" id="ring"><b id="score">0/5</b></div>
      <h3 id="rTitle">خلصت الأسئلة</h3>
      <p id="rText"></p>
      <div class="actions">
        <button class="btn primary" id="again">أعد المحاولة</button>
        <button class="btn ghost" id="review">راجع الدرس</button>
      </div>
    </div>
  </section>

"""


def load_lessons():
    lessons = []
    for path in sorted(glob.glob(os.path.join(ROOT, "content", "*.py"))):
        spec = importlib.util.spec_from_file_location("lesson_mod", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        lessons.append(mod.LESSON)
    lessons.sort(key=lambda x: x["n"])
    return lessons


def audio_dur(n):
    path = os.path.join(ROOT, "audio", "lesson%d.mp3" % n)
    if not os.path.exists(path):
        return None
    try:
        import subprocess
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                              "-of", "default=nw=1:nk=1", path],
                             capture_output=True, text=True, timeout=20).stdout.strip()
        sec = int(round(float(out)))
        return "%d:%02d" % (sec // 60, sec % 60)
    except Exception:
        return None


def build_lesson(l):
    quiz = json.dumps(l["quiz"], ensure_ascii=False)
    page = HEAD.format(title=l["title"],
                       crumbs="%s / <b>الدرس %d</b>" % (l["crumb"], l["n"]))
    page += "  <h1>%s</h1>\n" % l["title"]
    d = audio_dur(l["n"]) or "لسه بيتجهز"
    page += '  <p class="lesson-meta">%s · %d أسئلة · صوت %s</p>\n' % (l["unit_short"], len(l["quiz"]), d)
    page += PLAYER.format(n=l["n"], body=l["body"])
    page += FOOT.format(ref=l["ref"], quiz=quiz)
    with open(os.path.join(OUT, "lesson%d.html" % l["n"]), "w", encoding="utf-8") as f:
        f.write(page)


UNIT_KEY = {}
for _skey, _sname, _ssub, _units in SECTIONS:
    for _ukey, _uname in _units:
        UNIT_KEY[_uname] = _ukey


def build_index(lessons):
    by_unit = {}
    for l in lessons:
        by_unit.setdefault(UNIT_KEY.get(l["unit"], l["unit"]), []).append(l)

    total = len(lessons)
    body = []
    body.append("""  <section class="hero">
    <h1>الرياضيات — الصف الثالث الثانوي<br><span>شرح مكتوب، صوت، وأسئلة</span></h1>
    <p>المنهج الرسمي 2026 / 2027 — شعبة علمي رياضة: الرياضيات البحتة (جبر وهندسة فراغية + تفاضل وتكامل) والرياضيات التطبيقية (استاتيكا + ديناميكا). كل درس فيه شرح مكتوب بالخطوات، شرح صوتي، و5 أسئلة بتصحيح فوري.</p>
  </section>
  <div class="meta-row">
    <span class="pill">%d درس متاح</span>
    <span class="pill">منهج 2026 / 2027</span>
    <span class="pill">كتاب الوزارة</span>
  </div>""" % total)

    for skey, sname, ssub, units in SECTIONS:
        body.append('  <section class="subj-hero">\n    <div class="subj-top">\n      <div>\n        <h1>%s</h1>\n        <div class="cls">%s</div>\n      </div>\n    </div>\n  </section>' % (sname, ssub))
        for ukey, uname in units:
            ls = by_unit.get(ukey, [])
            body.append('  <h2 class="unit">%s</h2>' % uname)
            if not ls:
                body.append('  <p class="hint">الدروس بتتنزل هنا أول ما تخلص.</p>')
                continue
            body.append('  <div class="lessons">')
            for l in ls:
                body.append("""    <a class="lesson now" href="lesson{n}.html">
      <span class="num">{n}</span>
      <span class="body">
        <b>{t}</b>
        <span>{s} · 5 أسئلة</span>
      </span>
      <span class="go">ابدأ</span>
    </a>""".format(n=l["n"], t=l["title"], s=l["short"]))
            body.append('  </div>')

    body.append("""  <p class="note">المحتوى مبني على كتب وزارة التربية والتعليم للعام الدراسي 2026 / 2027: كتاب الرياضيات البحتة (203 صفحة) وكتاب الرياضيات التطبيقية (162 صفحة)، وبنفس ترتيب وحدات الكتاب ودروسه. مفيش نص منقول من الكتاب ولا ملفات الوزارة مرفوعة على الموقع.</p>""")

    page = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#1d4ed8">
<title>الرياضيات — الصف الثالث الثانوي | منهج الثانوي</title>
<link rel="stylesheet" href="styles.css?v=4">
</head>
<body>
<header class="appbar">
  <div class="brand">
    <span class="logo">ر</span>
    <div>
      <strong>الرياضيات · الثالث الثانوي</strong>
      <small>منهج مصر · 2026 / 2027</small>
    </div>
  </div>
</header>
<main class="container">
%s
  <p class="designer">تم التصميم بواسطة Abdulrahman El-Fouly</p>
</main>
</body>
</html>
""" % "\n".join(body)
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)


def main():
    lessons = load_lessons()
    for l in lessons:
        build_lesson(l)
    build_index(lessons)
    print("built %d lessons" % len(lessons))


if __name__ == "__main__":
    main()
