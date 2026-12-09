"""文章配图：封面（SVG 文件）和正文里的重绘示意图（HTML，由 assets/article.css 绘制）。

封面写成独立 SVG，首页和文章列表都能直接引用；
正文示意图用 HTML + 站点样式绘制，文字清晰、可被搜索、深色模式下也能看。
"""

SANS = "PingFang SC, Hiragino Sans GB, Microsoft YaHei, Noto Sans SC, sans-serif"
MONO = "Menlo, Consolas, PingFang SC, monospace"
SERIF = "Songti SC, STSong, Noto Serif SC, serif"


# 与首页「作品长廊」同一套配色：近黑底、象牙白字、暖金强调
BG = "#0B0A09"
INK = "#F1EBE4"
SUB = "rgba(241,235,228,.55)"
GOLD = "#D9B27C"
GOLD_SOFT = "rgba(217,178,124,.16)"
LINE = "rgba(241,235,228,.14)"
CARD = "rgba(241,235,228,.05)"
SAGE = "#8FC6A0"
SLATE = "#8FA4BC"
ROSE = "#C48C86"


def _svg(body, no, date, glow=(".22", ".18")):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 525" width="1200" height="525">
<defs><radialGradient id="glow" cx="{glow[0]}" cy="-.1" r="1.1"><stop offset="0" stop-color="{GOLD}" stop-opacity="{glow[1]}"/><stop offset=".7" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>
<rect width="1200" height="525" fill="{BG}"/>
<rect width="1200" height="525" fill="url(#glow)"/>
{body}
<text x="56" y="478" font-family="{MONO}" font-size="20" fill="{SUB}" letter-spacing="2">NO.{no} · {date}</text>
<rect x="1110" y="469" width="34" height="1.5" fill="{GOLD}"/>
<text x="1092" y="478" text-anchor="end" font-family="{SERIF}" font-size="20" fill="{INK}" opacity=".75">AI 产品笔记</text>
</svg>
"""


def _cover_01():
    rows = [
        ("把五条升级提示整理成正式通知", "能用", SAGE),
        ("常规疫苗接种前的常见禁忌症", "接近规范", SAGE),
        ("某类重点人群的序贯接种覆盖率", "编了个数，还编了出处", GOLD),
    ]
    body = f'<text x="56" y="92" font-family="{MONO}" font-size="22" fill="{SUB}">2022.12 · 第一次打开对话框，问了三件事</text>'
    for i, (q, a, c) in enumerate(rows):
        y = 140 + i * 96
        hot = i == 2
        body += f'''<rect x="56" y="{y}" width="1088" height="74" rx="18" fill="{GOLD_SOFT if hot else CARD}" stroke="{GOLD if hot else LINE}"/>
<text x="92" y="{y + 47}" font-family="{MONO}" font-size="22" fill="{SUB}">Q{i + 1}</text>
<text x="150" y="{y + 47}" font-family="{SANS}" font-size="30" fill="{INK}">{q}</text>
<rect x="{1120 - 26 - 20 * len(a)}" y="{y + 18}" width="{26 + 20 * len(a)}" height="38" rx="19" fill="{c if hot else 'rgba(143,198,160,.16)'}"/>
<text x="{1120 - 13 - 10 * len(a)}" y="{y + 44}" text-anchor="middle" font-family="{SANS}" font-size="20" fill="{'#1b1410' if hot else SAGE}">{a}</text>'''
    return _svg(body, "01", "2022.12")


def _cover_02():
    lines = ""
    for i in range(9):
        y = 128 + i * 34
        w = [420, 380, 440, 300, 410, 360, 430, 280, 390][i]
        col = GOLD if i in (4, 5) else "rgba(241,235,228,.16)"
        lines += f'<rect x="140" y="{y}" width="{w}" height="12" rx="6" fill="{col}" opacity="{.75 if i in (4, 5) else 1}"/>'
    body = f'''<rect x="100" y="70" width="520" height="380" rx="14" fill="{CARD}" stroke="{LINE}"/>
<text x="140" y="110" font-family="{SANS}" font-size="22" fill="{INK}">关于剂次间隔调整的操作说明</text>
{lines}
<path d="M590 262 h28 v58 h-28" fill="none" stroke="{GOLD}" stroke-width="2"/>
<text x="634" y="298" font-family="{SANS}" font-size="24" fill="{GOLD}">两轮条款被揉成一句「通则」</text>
<g transform="translate(870 190) rotate(-12)">
<rect x="-120" y="-56" width="240" height="112" rx="14" fill="none" stroke="{ROSE}" stroke-width="4"/>
<text x="0" y="22" text-anchor="middle" font-family="{SERIF}" font-size="64" fill="{ROSE}">退 回</text>
</g>
<text x="660" y="400" font-family="{MONO}" font-size="22" fill="{SUB}">省 30 分钟，赔进去一整晚</text>'''
    return _svg(body, "02", "2022.12", glow=(".8", ".16"))


def _cover_03():
    body = f'''<text x="56" y="92" font-family="{MONO}" font-size="22" fill="{SUB}">同一天的两件事</text>
<path d="M70 400 L170 392 L250 380 L330 352 L390 300 L440 210 L480 140" fill="none" stroke="{GOLD}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
<circle cx="480" cy="140" r="8" fill="{GOLD}"/>
<text x="500" y="150" font-family="{SERIF}" font-size="32" fill="{INK}">1 亿月活</text>
<text x="500" y="186" font-family="{MONO}" font-size="20" fill="{SUB}">2 个月</text>
<line x1="70" y1="410" x2="560" y2="410" stroke="{LINE}" stroke-width="2"/>
<line x1="640" y1="110" x2="640" y2="420" stroke="{LINE}" stroke-width="2" stroke-dasharray="6 8"/>
<rect x="700" y="150" width="200" height="64" rx="12" fill="{CARD}" stroke="{LINE}"/>
<text x="800" y="192" text-anchor="middle" font-family="{SANS}" font-size="26" fill="{INK}">实种剂次</text>
<text x="934" y="196" text-anchor="middle" font-family="{SERIF}" font-size="40" fill="{GOLD}">≠</text>
<rect x="966" y="150" width="190" height="64" rx="12" fill="{CARD}" stroke="{LINE}"/>
<text x="1061" y="192" text-anchor="middle" font-family="{SANS}" font-size="24" fill="{INK}">库存折算支数</text>
<text x="700" y="280" font-family="{SANS}" font-size="24" fill="{INK}" opacity=".85">县疾控二楼：把两个表头的口径统一成一句话</text>
<text x="700" y="346" font-family="{SERIF}" font-size="60" fill="{GOLD}">2.5<tspan font-family="{SANS}" font-size="26" dx="8" fill="{INK}">小时</tspan></text>
<text x="900" y="340" font-family="{MONO}" font-size="20" fill="{SUB}">核了 3 遍填报说明</text>'''
    return _svg(body, "03", "2023.01", glow=(".35", ".18"))


def _cover_04():
    body = f'''<rect x="120" y="96" width="960" height="76" rx="38" fill="{CARD}" stroke="{LINE}"/>
<circle cx="168" cy="134" r="14" fill="none" stroke="{INK}" stroke-width="2.5"/>
<line x1="178" y1="144" x2="190" y2="156" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>
<text x="214" y="144" font-family="{SANS}" font-size="28" fill="{INK}">连上搜索的对话助手，当众念财报</text>
<rect x="120" y="210" width="960" height="200" rx="20" fill="rgba(241,235,228,.03)" stroke="{LINE}"/>
<text x="160" y="262" font-family="{SANS}" font-size="24" fill="{SUB}">回答 · 每句都挂着来源角标</text>
<text x="160" y="318" font-family="{SANS}" font-size="28" fill="{INK}">今年季度毛利率<tspan font-family="{MONO}" font-size="18" fill="{SLATE}" dy="-12">[1]</tspan></text>
<rect x="420" y="290" width="200" height="40" rx="10" fill="{GOLD_SOFT}" stroke="{GOLD}"/>
<text x="520" y="318" text-anchor="middle" font-family="{SANS}" font-size="22" fill="{GOLD}">去年同期的数</text>
<text x="160" y="370" font-family="{SANS}" font-size="28" fill="{INK}">同比结论<tspan font-family="{MONO}" font-size="18" fill="{SLATE}" dy="-12">[2]</tspan></text>
<rect x="320" y="342" width="200" height="40" rx="10" fill="{GOLD_SOFT}" stroke="{GOLD}"/>
<text x="420" y="370" text-anchor="middle" font-family="{SANS}" font-size="22" fill="{GOLD}">原文没有</text>
<text x="1040" y="340" text-anchor="end" font-family="{SERIF}" font-size="42" fill="{GOLD}">有出处 ≠ 念对了</text>'''
    return _svg(body, "04", "2023.02", glow=(".5", ".14"))


def _cover_05():
    arcs = ""
    for i, r in enumerate([22, 40, 58, 76, 94]):
        op = .85 - i * .1
        arcs += f'<path d="M{880 - r} 250 a{r} {r} 0 0 1 {2 * r} 0" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" opacity="{op:.2f}" stroke-dasharray="{30 + i * 6} 10"/>'
        arcs += f'<path d="M{880 - r} 250 v{40 + i * 6}" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" opacity="{op:.2f}"/>'
    fails = "".join(
        f'<g transform="translate({800 + i * 54} 390)"><circle r="20" fill="none" stroke="{ROSE}" stroke-width="2"/><path d="M-7 -7 L7 7 M7 -7 L-7 7" stroke="{ROSE}" stroke-width="3" stroke-linecap="round"/></g>'
        for i in range(4))
    body = f'''<text x="56" y="92" font-family="{MONO}" font-size="22" fill="{SUB}">考场 vs 登记台</text>
<text x="56" y="170" font-family="{SANS}" font-size="26" fill="{INK}">模拟律师考试</text>
<rect x="56" y="196" width="480" height="24" rx="12" fill="rgba(241,235,228,.08)"/>
<rect x="56" y="196" width="432" height="24" rx="12" fill="{GOLD}"/>
<text x="56" y="296" font-family="{SERIF}" font-size="76" fill="{GOLD}">前 10%</text>
<text x="56" y="340" font-family="{MONO}" font-size="20" fill="{SUB}">上一版还在倒数 10%</text>
{arcs}
{fails}
<text x="1030" y="398" font-family="{SANS}" font-size="24" fill="{INK}">→ 拍照兜底</text>'''
    return _svg(body, "05", "2023.03", glow=(".15", ".24"))


def _cover_09():
    piles = [("源头台账脏了", 5, SLATE), ("业务规则没定死", 4, ROSE),
             ("检索丢了表头", 5, SAGE), ("模型顺嘴硬编", 4, GOLD)]
    body = f'<text x="56" y="92" font-family="{MONO}" font-size="22" fill="{SUB}">18 道错题 · 按死因拆成四堆</text>'
    for i, (name, n, c) in enumerate(piles):
        x = 56 + (i % 2) * 300
        y = 124 + (i // 2) * 150
        body += f'''<rect x="{x}" y="{y}" width="280" height="130" rx="16" fill="{CARD}" stroke="{c if i == 3 else LINE}" stroke-width="{1.5 if i == 3 else 1}"/>
<rect x="{x + 24}" y="{y}" width="40" height="2" fill="{c}"/>
<text x="{x + 24}" y="{y + 46}" font-family="{SANS}" font-size="24" fill="{INK}">{name}</text>'''
        for k in range(n):
            body += f'<rect x="{x + 24 + k * 34}" y="{y + 72}" width="24" height="32" rx="4" fill="{c}" opacity=".8"/>'
        body += f'<text x="{x + 256}" y="{y + 100}" text-anchor="end" font-family="{SERIF}" font-size="28" fill="{c}">{n}</text>'
    body += f'''<text x="720" y="200" font-family="{SANS}" font-size="26" fill="{INK}">一行提示词没改</text>
<text x="720" y="310" font-family="{SERIF}" font-size="100" fill="rgba(241,235,228,.35)">32</text>
<text x="856" y="298" font-family="{SANS}" font-size="52" fill="{SUB}">→</text>
<text x="930" y="310" font-family="{SERIF}" font-size="100" fill="{GOLD}">43</text>
<text x="720" y="356" font-family="{MONO}" font-size="20" fill="{SUB}">50 道一线真题 · 答对数</text>'''
    return _svg(body, "09", "2023.11")


COVERS = {
    "01": _cover_01, "02": _cover_02, "03": _cover_03,
    "04": _cover_04, "05": _cover_05, "09": _cover_09,
}


# ---------- 正文示意图（HTML） ----------

FIG_01 = """<figure class="fig">
  <div class="fig-qa">
    <div class="ok"><span>Q1</span><b>整理一份运维通知框架</b><em>能直接用</em></div>
    <div class="ok"><span>Q2</span><b>常规疫苗的常见禁忌症</b><em>接近公开规范</em></div>
    <div class="bad"><span>Q3</span><b>某类重点人群的序贯接种覆盖率</b><em>没问口径就报数，追问还编了出处</em></div>
  </div>
  <figcaption>示意图：三个问题，前两个能放心用，第三个碰到真数字就开始硬编。</figcaption>
</figure>"""

FIG_02 = """<figure class="fig">
  <div class="fig-cols">
    <div><h4>错了一分钟内能看出来 → 可以交给 AI</h4>
      <ul><li>外文说明书、技术指南的翻译初稿</li><li>现场口语笔记归类成待办清单</li><li>结论我已定死，只让它改语气、拟议程骨架</li></ul></div>
    <div class="hot"><h4>错了一时看不出来 → 自己逐行核</h4>
      <ul><li>跨版本文件合并执行口径</li><li>某地某年的具体统计数字</li><li>三级故障响应的触发阈值条款</li><li>报给主管部门的运行简报数字</li></ul></div>
  </div>
  <figcaption>示意图：「一分钟验错法」把日常文档活分成两栏。</figcaption>
</figure>"""

FIG_03 = """<figure class="fig">
  <div class="fig-headers">
    <div><b>实种剂次</b><span>按扫码核销时点切分</span></div>
    <i>≠</i>
    <div><b>库存折算支数</b><span>把在途未入库也算进去</span></div>
  </div>
  <p class="fig-foot">多人份包装开一瓶打几人、损耗怎么进分母，两张表的备注也不一样 · 核 3 遍填报说明，用了 2.5 小时</p>
  <figcaption>示意图：同样叫「接种数 / 库存」，背后是两套口径。</figcaption>
</figure>"""

FIG_05 = """<figure class="fig">
  <div class="fig-vs">
    <div><span class="k">考场</span><b>前 10%</b><p>模拟律师考试，题目干净、时间充足、永不断网</p></div>
    <div class="hot"><span class="k">登记台</span><b>4 次失败</b><p>手指蜕皮按不准采集仪 → 切拍照确认，二十多秒放行</p></div>
  </div>
  <figcaption>示意图：考场分数解决的是动脑子那部分，现场卡住的往往是手和网线。</figcaption>
</figure>"""

FIG_09 = """<figure class="fig">
  <div class="fig-piles">
    <div class="p1"><h4>源头台账脏了 <em>5 道</em></h4><p>新旧两版运维记录同时在库，处置顺序打架；底表漏了一位小数</p><span>归谁改：产品重洗底稿</span></div>
    <div class="p2"><h4>业务规则没定死 <em>4 道</em></h4><p>拆零包装撞上近效期先出，谁先发只在老护士脑子里</p><span>归谁改：业务补成明文条款</span></div>
    <div class="p3"><h4>检索丢了表头 <em>5 道</em></h4><p>跨页免疫程序表被按字数硬切，只召回下半截数字</p><span>归谁改：研发按章节和整表切分</span></div>
    <div class="p4"><h4>模型顺嘴硬编 <em>4 道</em></h4><p>原文没提的替代方案自己补上，多嘴给出未授权的间隔</p><span>归谁改：拒答约束 + 降发散</span></div>
  </div>
  <div class="fig-bar"><span>答对数</span><div><i style="width:64%">32</i></div><div class="hot"><i style="width:86%">43</i></div><em>一行提示词没改，只修了前三堆</em></div>
  <figcaption>示意图：按 2023 年 11 月白板上的四类错题归因重绘。前两堆占一半，真正属于模型的不到四分之一。</figcaption>
</figure>"""

# 图片替换：原稿里的截图 → 重绘的 HTML 图
REDRAWN = {"09-four-errors-sketch.png": FIG_09}

# 在以这些文字开头的段落之后插入示意图
INSERT_AFTER = {
    "01": [("第三个问题我顺手问了", FIG_01)],
    "02": [("按这把尺子一划", FIG_02)],
    "03": [("光是为了把这两个表头", FIG_03)],
    "05": [("采集仪每响一声", FIG_05)],
}
