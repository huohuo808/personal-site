#!/usr/bin/env python3
"""把专栏 Markdown 生成为静态文章页。

用法：python3 _build/build_articles.py <文章源目录>
  源目录需包含 index.md、NN-*.md 和 images/。
输出：个人主页/articles/index.html、articles/NN-*.html、articles/images/。
重新运行即可覆盖更新；_build 目录本身不需要上传到服务器。
"""
import html
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from visuals import COVERS, INSERT_AFTER, REDRAWN  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "articles"

# 发布到网站的文章编号。改好一篇后把编号加进来，重新运行脚本即可。
# 只发布与简历（2026.12 版 PDF）不冲突的篇目：
#   2023.12 起已在瑞幸，2024 年仍写驻场门诊的 10–15 篇暂不发布；
#   06、07、08 的 CRV 数据（节省约 60%、盘点 30→5 分钟）与简历口径不一致，暂不发布。
PUBLISH = {"01", "02", "03", "04", "05", "09"}

# 发布时对原稿做的最小修订（只改与简历冲突的事实），原稿文件不动
FIXES = {
    "05": [("2018 年 9 月刚入职公司时", "2017 年底刚入职公司时")],
}

# 是否保留自绘示意图（目前 15 张图右侧被截断，先不放；新闻配图保留）
KEEP_DIAGRAMS = False

STAGE_INTRO = {
    "看见": "ChatGPT 刚出来时，我在疾控机房和接种门诊里怎么看它、怎么误判它。",
    "上手": "开始亲手试：拆错题、测长窗口、搭原型，也看清了演示和现场的差距。",
    "动手": "免疫规划智能体立项：调研、砍需求、建评测集、定口径。",
    "落地": "从测试库到正式发布：权限、校验、交付，以及四年后回看。",
}


def parse_index(text):
    """解析 index.md：返回 (专栏标题, [阶段...])，阶段含文章列表。"""
    title = re.search(r"^# (.+)$", text, re.M).group(1).strip()
    stages = []
    for line in text.splitlines():
        m = re.match(r"^## 第.阶段 · (\S+)（(.+?)，共 (\d+) 篇）", line)
        if m:
            stages.append({"name": m.group(1), "range": m.group(2), "posts": []})
            continue
        m = re.match(r"^\| (\d{2}) \| ([\d.]+) \| \[(.+?)\]\((.+?\.md)\) \| (.+?) \| (\d+) \|", line)
        if m and stages:
            stages[-1]["posts"].append({
                "no": m.group(1), "date": m.group(2), "title": m.group(3),
                "src": m.group(4), "slug": m.group(4)[:-3],
                "genre": m.group(5), "words": int(m.group(6)),
            })
    return title, stages


def md_to_html(text, no=""):
    """只覆盖专栏用到的语法：# 标题、## 小标题、图片、斜体图注、段落。"""
    for a, b in FIXES.get(no, []):
        assert a in text, f"No.{no} 找不到要修订的原文：{a}"
        text = text.replace(a, b)
    inserts = list(INSERT_AFTER.get(no, []))
    lines = text.splitlines()
    body, h2s, lead = [], [], None
    i = 0
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("# "):
            continue
        m = re.match(r"^!\[(.*?)\]\((.+?)\)$", line)
        if m and Path(m.group(2)).name in REDRAWN:
            body.append(("raw", REDRAWN[Path(m.group(2)).name]))
            body.append(("skip",))
            continue
        if m:
            if not KEEP_DIAGRAMS and not Path(m.group(2)).name.startswith("news-"):
                body.append(("skip",))
            else:
                body.append(("img", m.group(2), m.group(1)))
            continue
        if line.startswith("## "):
            i += 1
            h2s.append((f"s{i}", line[3:].strip()))
            body.append(("h2", f"s{i}", line[3:].strip()))
            continue
        m = re.match(r"^\*([^*].*)\*$", line)
        if m and body and body[-1][0] == "skip":
            body.pop()
            continue
        if m and body and body[-1][0] == "img":
            body[-1] = ("img", body[-1][1], body[-1][2], m.group(1))
            continue
        if lead is None:
            lead = line
        body.append(("p", line))
        for k, (start, fig) in enumerate(inserts):
            if line.startswith(start):
                body.append(("raw", fig))
                inserts.pop(k)
                break
    assert not inserts, f"No.{no} 有示意图没找到插入位置：{[a for a, _ in inserts]}"

    out = []
    for item in body:
        if item[0] == "p":
            out.append(f"<p>{html.escape(item[1])}</p>")
        elif item[0] == "raw":
            out.append(item[1])
        elif item[0] == "skip":
            continue
        elif item[0] == "h2":
            out.append(f'<h2 id="{item[1]}">{html.escape(item[2])}</h2>')
        else:
            cap = item[3] if len(item) > 3 else ""
            alt = item[2] or cap.split("：", 1)[-1]
            fig = f'<figure><img src="{html.escape(item[1])}" alt="{html.escape(alt)}" loading="lazy" decoding="async">'
            if cap:
                fig += f"<figcaption>{html.escape(cap)}</figcaption>"
            out.append(fig + "</figure>")
    return "\n".join(out), h2s, lead or ""


THEME_SCRIPT = """<script>
  (function () {
    var d = document.documentElement; d.classList.add("js");
    try { if (localStorage.getItem("gy-theme") === "dark") d.setAttribute("data-theme", "dark"); } catch (e) {}
  })();
</script>"""

FAVICON = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' "
    "height='64' rx='18' fill='%230F1115'/%3E%3Crect x='30' y='12' width='4' height='40' rx='2' fill='%23FF5A1F'/%3E%3C/svg%3E"
)


def page(title, desc, body, active):
    act = ' class="active"'
    nav = "".join(
        f'<a href="{href}"{act if key == active else ""}>{label}</a>'
        for key, href, label in [
            ("home", "../index.html#about", "关于"),
            ("projects", "../index.html#projects", "项目"),
            ("articles", "index.html", "文章"),
            ("contact", "../index.html#contact", "联系"),
        ]
    )
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:type" content="article">
<meta name="theme-color" content="#EEF0F2">
<link rel="icon" href="{FAVICON}">
<link rel="stylesheet" href="../assets/style.css">
{THEME_SCRIPT}
</head>
<body class="sub-page">

<header class="nav" id="nav">
  <a class="brand" href="../index.html" aria-label="返回首页">
    <span class="brand-mark">GY</span>
    <span class="brand-text">高焱</span>
  </a>
  <nav class="nav-links nav-static" aria-label="页面导航">{nav}</nav>
  <button class="theme-toggle" id="themeToggle" aria-label="切换明暗主题" title="切换明暗主题">◐</button>
</header>

{body}

<footer class="footer">
  <span>© <span id="year">2026</span> 高焱</span>
  <a class="muted" href="../index.html">返回首页 →</a>
</footer>
<button class="to-top" id="toTop" aria-label="回到顶部">↑</button>
<script src="../assets/main.js"></script>
</body>
</html>
"""


def read_min(words):
    return max(1, round(words / 400))


def build(src):
    src = Path(src)
    col_title, stages = parse_index((src / "index.md").read_text("utf-8"))
    for s in stages:
        s["posts"] = [p for p in s["posts"] if p["no"] in PUBLISH]
        if s["posts"]:
            a, b = s["posts"][0]["date"], s["posts"][-1]["date"]
            s["range"] = a if a == b else f"{a} – {b}"
    stages = [s for s in stages if s["posts"]]
    posts = [p for s in stages for p in s["posts"]]
    for s in stages:
        for p in s["posts"]:
            p["stage"] = s["name"]

    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "images").mkdir(parents=True)
    for no in PUBLISH:
        (OUT / "images" / f"cover-{no}.svg").write_text(COVERS[no](), "utf-8")

    # ---------- 单篇文章 ----------
    for idx, p in enumerate(posts):
        body_html, h2s, lead = md_to_html((src / p["src"]).read_text("utf-8"), p["no"])
        for m in re.finditer(r'src="images/([^"]+)"', body_html):
            shutil.copy2(src / "images" / m.group(1), OUT / "images" / m.group(1))
        prev_p = posts[idx - 1] if idx > 0 else None
        next_p = posts[idx + 1] if idx + 1 < len(posts) else None
        pager = '<nav class="post-pager" aria-label="上一篇 / 下一篇">'
        pager += (f'<a class="prev" href="{prev_p["slug"]}.html"><span>← 上一篇</span><b>{html.escape(prev_p["title"])}</b></a>'
                  if prev_p else "<span></span>")
        pager += (f'<a class="next" href="{next_p["slug"]}.html"><span>下一篇 →</span><b>{html.escape(next_p["title"])}</b></a>'
                  if next_p else "<span></span>")
        pager += "</nav>"
        toc = ""
        if len(h2s) >= 2:
            toc = '<nav class="post-toc" aria-label="本文目录"><b>本文目录</b>' + "".join(
                f'<a href="#{i}">{html.escape(t)}</a>' for i, t in h2s) + "</nav>"
        body = f"""<main class="post-wrap">
  <article class="post">
    <a class="post-back" href="index.html">← {html.escape(col_title)}</a>
    <header class="post-header">
      <p class="post-kicker">No.{p["no"]} · 第{"一二三四"[[s["name"] for s in stages].index(p["stage"])]}阶段 · {html.escape(p["stage"])}</p>
      <h1>{html.escape(p["title"])}</h1>
      <p class="post-info">
        <span>{p["date"].replace(".", " 年 ")} 月</span>
        <span>{html.escape(p["genre"])}</span>
        <span>{p["words"]} 字 · 约 {read_min(p["words"])} 分钟</span>
      </p>
    </header>
    <img class="post-cover" src="images/cover-{p["no"]}.svg" alt="" width="1200" height="525" decoding="async">
    {toc}
    <div class="post-content">
{body_html}
    </div>
    {pager}
  </article>
</main>"""
        desc = lead[:90] + ("…" if len(lead) > 90 else "")
        (OUT / f'{p["slug"]}.html').write_text(
            page(f'{p["title"]} · 高焱', desc, body, "articles"), "utf-8")

    # ---------- 文章列表 ----------
    genres = []
    for p in posts:
        if p["genre"] not in genres:
            genres.append(p["genre"])
    total_words = sum(p["words"] for p in posts)
    chips = '<button type="button" class="chip active" data-genre="">全部 <i>' + str(len(posts)) + "</i></button>" + "".join(
        f'<button type="button" class="chip" data-genre="{html.escape(g)}">{html.escape(g)} <i>{sum(1 for p in posts if p["genre"] == g)}</i></button>'
        for g in genres)
    groups = []
    for n, s in enumerate(stages):
        items = "".join(
            f'''<a class="post-item" href="{p["slug"]}.html" data-genre="{html.escape(p["genre"])}">
          <img class="post-thumb" src="images/cover-{p["no"]}.svg" alt="" loading="lazy" decoding="async">
          <span class="post-date">{p["date"]}</span>
          <span class="post-body"><h3><em>{p["no"]}</em>{html.escape(p["title"])}</h3>
          <p>{html.escape(p["genre"])} · {p["words"]} 字</p></span>
          <span class="post-arrow" aria-hidden="true">→</span>
        </a>''' for p in s["posts"])
        groups.append(f'''<section class="stage reveal">
      <header class="stage-head">
        <span class="section-no">0{n + 1}</span>
        <h2>{html.escape(s["name"])}</h2>
        <span class="stage-range">{html.escape(s["range"])} · {len(s["posts"])} 篇</span>
        <p>{html.escape(STAGE_INTRO.get(s["name"], ""))}</p>
      </header>
      <div class="post-list">{items}</div>
    </section>''')
    body = f"""<main class="list-wrap">
  <header class="list-hero reveal">
    <p class="eyebrow"><span class="status-dot"></span>专栏</p>
    <h1>{html.escape(col_title)}</h1>
    <p class="hero-sub">从 2022 年 12 月 ChatGPT 发布那晚开始写，目前收录 {len(posts)} 篇。
      都是在疾控机房、接种门诊和高铁上记下的实在账。</p>
  </header>
  <div class="chip-row" role="group" aria-label="按体裁筛选">{chips}</div>
  {"".join(groups)}
</main>"""
    (OUT / "index.html").write_text(
        page(f"{col_title} · 高焱",
             f"高焱的 AI 产品专栏，共 {len(posts)} 篇：从 ChatGPT 发布开始，记录大模型在医疗政务现场的试用与判断。",
             body, "articles"), "utf-8")
    print(f"生成 {len(posts)} 篇文章 + 列表页 → {OUT}")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else Path.home() / "Downloads/ai-notes-gemini")
