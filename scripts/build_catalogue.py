#!/usr/bin/env python3
"""Build the bilingual, data-driven landing page for the mathematics archive."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
PDF_DIR = ROOT / "PDFs"
OUT = ROOT / "index.html"

MISSING_LEGACY = [
    "数学分析B部分答案_compressed.pdf",
    "汪更生常微分方程作业.pdf",
    "实变函数周民强所有答案.pdf",
    "求是班复变函数十二次作业.pdf",
    "拓扑学作业及答案.jpg",
    "数据结构题.zip",
]

CATEGORIES = [
    ("analysis", "数学分析", "Mathematical Analysis"),
    ("algebra", "高等代数与线性代数", "Algebra"),
    ("diffeq", "常微分与偏微分方程", "Differential Equations"),
    ("probability", "概率论与数理统计", "Probability & Statistics"),
    ("complex-real", "复变与实变函数", "Complex & Real Analysis"),
    ("abstract", "抽象代数与数论", "Abstract Algebra & Number Theory"),
    ("topology-geometry", "拓扑与几何", "Topology & Geometry"),
    ("functional-numerical", "泛函分析与计算方法", "Functional & Numerical Analysis"),
    ("computing", "C++ 与计算机", "C++ & Computing"),
    ("misc", "LaTeX 模板与综合资料", "Templates & Misc"),
]


def category_for(name: str) -> tuple[str, str, str]:
    n = name.lower()
    if any(x in name for x in ("数学分析", "伍胜健", "周泽华")):
        return CATEGORIES[0]
    if any(x in name for x in ("高等代数", "高代", "线性代数", "基础代数", "ladr")):
        return CATEGORIES[1]
    if any(x in name for x in ("常微分", "偏微分", "时间最优控制")):
        return CATEGORIES[2]
    if any(x in name for x in ("概率", "数理统计", "多元统计", "精算")):
        return CATEGORIES[3]
    if any(x in name for x in ("复变", "复分析", "实变")):
        return CATEGORIES[4]
    if any(x in name for x in ("抽象代数", "数论")):
        return CATEGORIES[5]
    if any(x in name for x in ("拓扑", "几何")):
        return CATEGORIES[6]
    if any(x in name for x in ("泛函", "数值")):
        return CATEGORIES[7]
    if any(x in n for x in ("c++", "cpp", "数据结构", "上机")):
        return CATEGORIES[8]
    return CATEGORIES[9]


def file_kind(path: Path) -> tuple[str, str]:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return "pdf", "PDF"
    if suffix == ".zip":
        return "archive", "ZIP"
    if suffix in {".jpg", ".jpeg", ".png", ".webp", ".gif"}:
        return "image", "IMG"
    return "document", suffix[1:].upper() if suffix else "FILE"


def human_size(size: int) -> str:
    if size >= 1024 * 1024:
        return f"{size / (1024 * 1024):.2f} MB"
    return f"{max(size / 1024, 0.01):.2f} KB"


def pdf_pages(path: Path) -> int | None:
    """Count page objects without making claims when the PDF is malformed."""
    if path.suffix.lower() != ".pdf":
        return None
    try:
        data = path.read_bytes()
        # A page dictionary has /Type /Page. Exclude the plural /Pages tree.
        count = len(re.findall(rb"/Type\s*/Page(?:\s|/|>)", data))
        return count or None
    except OSError:
        return None


def catalogue() -> list[dict]:
    rows = []
    for path in sorted(PDF_DIR.iterdir(), key=lambda p: p.name.casefold()):
        if not path.is_file() or path.name == ".DS_Store":
            continue
        kind, label = file_kind(path)
        slug, zh, en = category_for(path.name)
        encoded = quote(path.name, safe="")
        row = {
            "name": path.name,
            "url": f"PDFs/{encoded}",
            "viewer": f"web/viewer.html?file=../PDFs/{encoded}" if kind == "pdf" else None,
            "size": human_size(path.stat().st_size),
            "bytes": path.stat().st_size,
            "extension": label,
            "kind": kind,
            "category": slug,
            "categoryZh": zh,
            "categoryEn": en,
            "pages": pdf_pages(path),
        }
        rows.append(row)
    return rows


CSS = r"""
:root {
  --paper: #F5F4F0;
  --plate: #FBFAF7;
  --ink: #15130F;
  --muted: #57534C;
  --rule: #D9D5CC;
  --accent: #B8321B;
  --max: 1180px;
}
* { box-sizing: border-box; }
html { background: var(--paper); color: var(--ink); scroll-behavior: smooth; }
body { margin: 0; background: var(--paper); font-family: "Noto Serif SC", "Songti SC", Georgia, serif; line-height: 1.65; }
a { color: var(--ink); text-decoration-thickness: 1px; text-underline-offset: 3px; }
a:hover, a:focus-visible { color: var(--accent); }
:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
.wrap { width: min(calc(100% - 48px), var(--max)); margin: 0 auto; }
.mono, .eyebrow, .chip, .meta, .filter-label, .count, .file-type, .page-count { font-family: "IBM Plex Mono", ui-monospace, SFMono-Regular, monospace; font-variant-numeric: tabular-nums; }
.eyebrow { color: var(--accent); letter-spacing: .11em; text-transform: uppercase; font-size: .74rem; }
.site-header { border-bottom: 1px solid var(--rule); padding: 28px 0 22px; }
.header-grid { display: grid; grid-template-columns: 1fr auto; align-items: end; gap: 28px; }
h1, h2, h3 { margin: 0; font-weight: 500; line-height: 1.18; }
h1 { max-width: 760px; font-size: clamp(2.05rem, 4.8vw, 4.25rem); letter-spacing: -.045em; }
.subtitle { color: var(--muted); margin: 12px 0 0; font-size: clamp(.95rem, 1.8vw, 1.15rem); }
.status { border: 1px solid var(--ink); padding: 10px 13px; max-width: 300px; font-size: .69rem; line-height: 1.5; letter-spacing: .08em; }
.hero { padding: 46px 0 38px; }
.hero-grid { display: grid; grid-template-columns: minmax(0, 1.6fr) minmax(250px, .8fr); gap: 56px; align-items: start; }
.hero h2 { font-size: clamp(1.35rem, 2vw, 1.8rem); margin-bottom: 15px; }
.hero p { color: var(--muted); max-width: 70ch; margin: 0 0 14px; }
.note { border-top: 2px solid var(--ink); padding-top: 12px; color: var(--muted); font-size: .91rem; }
.note strong { color: var(--ink); font-weight: 500; }
.stats { display: grid; grid-template-columns: repeat(3, 1fr); border-top: 1px solid var(--rule); border-bottom: 1px solid var(--rule); }
.stat { padding: 16px 12px 15px 0; border-right: 1px solid var(--rule); }
.stat + .stat { padding-left: 15px; }
.stat:last-child { border-right: 0; }
.stat-value { display: block; font-size: 1.45rem; }
.stat-label { display: block; color: var(--muted); font-size: .75rem; margin-top: 3px; }
.archive { padding: 12px 0 80px; }
.section-head { display: flex; align-items: baseline; justify-content: space-between; gap: 20px; border-top: 2px solid var(--ink); padding-top: 14px; margin-bottom: 22px; }
.section-head h2 { font-size: 1.75rem; }
.count { color: var(--muted); font-size: .78rem; }
.controls { background: var(--plate); border: 1px solid var(--rule); padding: 18px; margin-bottom: 20px; }
.search-label { display: block; color: var(--muted); font-size: .82rem; margin-bottom: 7px; }
#search { width: 100%; min-height: 46px; border: 1px solid var(--ink); background: var(--paper); color: var(--ink); padding: 9px 12px; font: inherit; font-size: 1rem; }
#search::placeholder { color: #6e6961; }
.control-row { display: flex; gap: 18px; align-items: flex-end; flex-wrap: wrap; margin-top: 16px; }
.filter-block { min-width: 0; flex: 1 1 270px; }
.filter-label { display: block; color: var(--muted); font-size: .7rem; letter-spacing: .09em; margin-bottom: 8px; }
.tabs { display: flex; gap: 7px; overflow-x: auto; padding-bottom: 3px; scrollbar-width: thin; }
.tab { flex: 0 0 auto; border: 1px solid var(--rule); background: transparent; color: var(--ink); padding: 7px 10px; cursor: pointer; font: inherit; font-size: .82rem; white-space: nowrap; }
.tab[aria-selected="true"] { background: var(--ink); color: var(--plate); border-color: var(--ink); }
.type-tabs .tab { padding-inline: 13px; }
.catalogue-shell { background: var(--plate); border-top: 2px solid var(--ink); }
.catalogue { width: 100%; border-collapse: collapse; table-layout: fixed; }
.catalogue th { text-align: left; color: var(--muted); font: 500 .69rem "IBM Plex Mono", ui-monospace, monospace; letter-spacing: .08em; text-transform: uppercase; padding: 12px 13px; border-bottom: 1px solid var(--rule); }
.catalogue td { padding: 15px 13px; border-bottom: 1px solid var(--rule); vertical-align: top; }
.catalogue tbody tr:last-child td { border-bottom: 0; }
.catalogue th:nth-child(1) { width: 43%; } .catalogue th:nth-child(2) { width: 22%; } .catalogue th:nth-child(3) { width: 11%; } .catalogue th:nth-child(4) { width: 24%; }
.file-name { overflow-wrap: anywhere; font-size: .98rem; line-height: 1.45; }
.file-sub { color: var(--muted); font-size: .76rem; margin-top: 3px; }
.category-zh { font-size: .9rem; } .category-en { color: var(--muted); font-size: .75rem; }
.meta { color: var(--muted); font-size: .75rem; white-space: nowrap; }
.file-type { display: inline-block; color: var(--accent); font-size: .7rem; letter-spacing: .08em; }
.links { display: flex; flex-wrap: wrap; gap: 8px 14px; }
.links a { font-size: .82rem; font-weight: 500; white-space: nowrap; }
.links a[download]::after { content: " ↓"; text-decoration: none; }
.empty { padding: 30px 13px; color: var(--muted); text-align: center; }
.history { margin-top: 26px; border-top: 1px solid var(--rule); padding-top: 16px; }
.history summary { cursor: pointer; font-size: .92rem; text-decoration: underline; text-underline-offset: 3px; }
.history p, .history li { color: var(--muted); font-size: .86rem; }
.history ul { margin-bottom: 0; }
.colophon { border-top: 1px solid var(--rule); padding: 23px 0 36px; color: var(--muted); font-size: .82rem; }
.colophon-grid { display: flex; justify-content: space-between; gap: 22px; flex-wrap: wrap; }
.colophon p { margin: 0; max-width: 75ch; }
.colophon nav { display: flex; gap: 16px; flex-wrap: wrap; }
@media (max-width: 760px) {
  .wrap { width: min(calc(100% - 30px), var(--max)); }
  .header-grid, .hero-grid { grid-template-columns: 1fr; gap: 22px; }
  .status { max-width: none; width: fit-content; }
  .hero { padding-top: 30px; }
  .catalogue, .catalogue thead, .catalogue tbody, .catalogue tr, .catalogue td { display: block; }
  .catalogue thead { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); }
  .catalogue tr { padding: 16px 13px 17px; border-bottom: 1px solid var(--rule); }
  .catalogue tbody tr:last-child { border-bottom: 0; }
  .catalogue td { padding: 0; border: 0; }
  .catalogue td + td { margin-top: 8px; }
  .catalogue td[data-label]::before { content: attr(data-label); display: block; color: var(--muted); font: .65rem "IBM Plex Mono", ui-monospace, monospace; letter-spacing: .08em; text-transform: uppercase; margin-bottom: 2px; }
  .links { gap: 6px 13px; }
}
@media (max-width: 420px) {
  .wrap { width: min(calc(100% - 24px), var(--max)); }
  h1 { font-size: 2.05rem; }
  .stats { grid-template-columns: 1fr 1fr 1fr; }
  .stat-value { font-size: 1.15rem; }
  .stat-label { font-size: .66rem; }
  .controls { padding: 13px; }
}
"""

JS = r"""
const catalogue = __CATALOGUE__;
const search = document.querySelector('#search');
const rows = document.querySelector('#catalogue-body');
const count = document.querySelector('#result-count');
const empty = document.querySelector('#empty-state');
let subject = 'all';
let kind = 'all';
function render() {
  const query = search.value.trim().toLocaleLowerCase();
  const matches = catalogue.filter(item => {
    const text = `${item.name} ${item.categoryZh} ${item.categoryEn} ${item.extension}`.toLocaleLowerCase();
    return (subject === 'all' || item.category === subject)
      && (kind === 'all' || (kind === 'pdf' ? item.kind === 'pdf' : item.kind !== 'pdf'))
      && (!query || text.includes(query));
  });
  rows.innerHTML = matches.map(item => {
    const reading = item.viewer ? `<a href="${item.viewer}">在线阅读 (PDF.js)</a>` : '';
    const download = `<a href="${item.url}" download>${item.kind === 'pdf' ? '下载 PDF' : '下载文件'}</a>`;
    const pages = item.pages ? `${item.pages} 页` : '页数未读取';
    return `<tr>
      <td data-label="文件"><div class="file-name">${escapeHtml(item.name)}</div><div class="file-sub">${item.extension} · ${item.size}</div></td>
      <td data-label="主题"><div class="category-zh">${escapeHtml(item.categoryZh)}</div><div class="category-en">${escapeHtml(item.categoryEn)}</div></td>
      <td data-label="页数 / 大小"><span class="meta page-count">${pages}</span><br><span class="meta">${item.size}</span></td>
      <td data-label="操作"><div class="links">${reading}${download}</div></td>
    </tr>`;
  }).join('');
  empty.hidden = matches.length !== 0;
  count.textContent = `${matches.length} / ${catalogue.length} 项`;
}
function escapeHtml(value) { return value.replace(/[&<>"]/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[char])); }
search.addEventListener('input', render);
document.querySelectorAll('[data-subject]').forEach(button => button.addEventListener('click', () => {
  subject = button.dataset.subject;
  document.querySelectorAll('[data-subject]').forEach(item => item.setAttribute('aria-selected', String(item === button)));
  render();
}));
document.querySelectorAll('[data-kind]').forEach(button => button.addEventListener('click', () => {
  kind = button.dataset.kind;
  document.querySelectorAll('[data-kind]').forEach(item => item.setAttribute('aria-selected', String(item === button)));
  render();
}));
render();
"""


def build() -> None:
    items = catalogue()
    counts = {"pdf": 0, "archive": 0, "image": 0, "document": 0}
    for item in items:
        counts[item["kind"]] = counts.get(item["kind"], 0) + 1
    category_tabs = ['<button class="tab" role="tab" type="button" data-subject="all" aria-selected="true">全部主题</button>']
    for slug, zh, en in CATEGORIES:
        category_tabs.append(f'<button class="tab" role="tab" type="button" data-subject="{slug}" aria-selected="false">{html.escape(zh)} <span class="category-en">· {html.escape(en)}</span></button>')
    kind_tabs = ''.join([
        '<button class="tab" role="tab" type="button" data-kind="all" aria-selected="true">全部</button>',
        '<button class="tab" role="tab" type="button" data-kind="pdf" aria-selected="false">PDF</button>',
        '<button class="tab" role="tab" type="button" data-kind="other" aria-selected="false">压缩包与图片</button>',
    ])
    missing = ''.join(f'<li><code>{html.escape(name)}</code></li>' for name in MISSING_LEGACY)
    data_json = json.dumps(items, ensure_ascii=False, separators=(",", ":"))
    page = f'''<!doctype html>
<html lang="zh-Hans">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>天津大学数学系本科学习资料与笔记归档 · Undergraduate Mathematics Archive</title>
  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <meta name="description" content="天津大学数学系本科阶段学习资料、课程笔记、教材与试卷的双语归档，提供本地 PDF.js 阅读入口。">
  <link rel="canonical" href="https://zhouyi-xiaoxiao.github.io/my-math-notes/">
  <meta property="og:type" content="website">
  <meta property="og:title" content="天津大学数学系本科学习资料与笔记归档">
  <meta property="og:description" content="Undergraduate Mathematics Archive · Tianjin University (2021–2025)">
  <meta property="og:url" content="https://zhouyi-xiaoxiao.github.io/my-math-notes/">
  <meta property="og:site_name" content="Zhouyi Xiaoxiao · Mathematics Archive">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="天津大学数学系本科学习资料与笔记归档">
  <meta name="twitter:description" content="A bilingual scholarly archive of undergraduate mathematics study materials.">
  <script type="application/ld+json">{{"@context":"https://schema.org","@type":"LearningResource","name":"天津大学数学系本科学习资料与笔记归档","description":"A bilingual archive of Tianjin University undergraduate mathematics study materials.","url":"https://zhouyi-xiaoxiao.github.io/my-math-notes/","author":{{"@type":"Person","@id":"https://zhouyixiaoxiao.com/#person","name":"Zhouyi Xiaoxiao","alternateName":"周易潇潇","url":"https://zhouyixiaoxiao.com/","sameAs":["https://github.com/zhouyi-xiaoxiao","https://www.linkedin.com/in/zhouyixiaoxiao/"]}}}}</script>
  <style>{CSS}</style>
</head>
<body>
<header class="site-header">
  <div class="wrap header-grid">
    <div><div class="eyebrow">Zhouyi Xiaoxiao · Personal Archive</div><h1>天津大学数学系<br>本科学习资料与笔记归档</h1><p class="subtitle">Undergraduate Mathematics Archive · Tianjin University (2021–2025)</p></div>
    <div class="status chip">ARCHIVED · 2021–2025<br>UNDERGRADUATE ARCHIVE<br>KEPT AS REFERENCE</div>
  </div>
</header>
<main>
  <section class="hero wrap" aria-labelledby="about-heading">
    <div class="hero-grid">
      <div><h2 id="about-heading">一份可以检索的学习底稿</h2><p>这里收录天津大学数学系本科阶段的教材、课程笔记、习题答案、试卷与相关计算机资料。它延续了旧版“专业课程指导”的脉络，按数学分析、高等代数、方程、概率统计、分析学、代数数论与计算等主题重新编目。</p><p>资料来自个人笔记、课程学习材料与历年考试及习题集，供非商业学习参考。文件权利仍归原作者或其他权利人所有。若你是权利人并希望移除内容，请通过仓库 issue 联系，我会及时处理。</p><p class="note"><strong>阅读提示</strong>　PDF 可直接在本地 PDF.js 阅读器中打开，也可下载原始文件。部分文件来自课程流传版本，页数读取失败时会明确标注，不会猜测。</p></div>
      <div class="stats" aria-label="档案统计"><div class="stat"><span class="stat-value mono">{len(items)}</span><span class="stat-label">件已归档文件</span></div><div class="stat"><span class="stat-value mono">{counts['pdf']}</span><span class="stat-label">PDF 资料</span></div><div class="stat"><span class="stat-value mono">{len(CATEGORIES)}</span><span class="stat-label">双语主题</span></div></div>
    </div>
  </section>
  <section class="archive wrap" aria-labelledby="catalogue-heading">
    <div class="section-head"><h2 id="catalogue-heading">文件目录</h2><span id="result-count" class="count" aria-live="polite">{len(items)} / {len(items)} 项</span></div>
    <div class="controls">
      <label class="search-label" for="search">检索文件名、课程或教材</label>
      <input id="search" type="search" placeholder="搜索课程、教材、试卷或文件名…" autocomplete="off">
      <div class="control-row">
        <div class="filter-block"><span class="filter-label">SUBJECT / 主题</span><div class="tabs" role="tablist" aria-label="按主题筛选">{''.join(category_tabs)}</div></div>
        <div class="filter-block type-tabs"><span class="filter-label">FILE TYPE / 文件类型</span><div class="tabs" role="tablist" aria-label="按文件类型筛选">{kind_tabs}</div></div>
      </div>
    </div>
    <div class="catalogue-shell">
      <table class="catalogue"><thead><tr><th scope="col">文件</th><th scope="col">主题</th><th scope="col">页数 / 大小</th><th scope="col">操作</th></tr></thead><tbody id="catalogue-body"></tbody></table>
      <div id="empty-state" class="empty" hidden>没有符合当前检索条件的文件。请尝试清空搜索或切换主题。</div>
    </div>
    <details class="history"><summary>历史上索引过但未随仓库归档的 6 份文件</summary><p>这些名称曾出现在旧版课程指导中，当前仓库没有对应实体文件，因此页面不提供虚假链接。</p><ul>{missing}</ul></details>
  </section>
</main>
<footer class="colophon"><div class="wrap colophon-grid"><p>档案由 Zhouyi Xiaoxiao 整理。内容依据 CC BY 4.0 发布，混合个人笔记、课程学习材料与历史考试 / 习题资料，仅供非商业学习参考。权利人可通过仓库 issue 提出移除请求。</p><nav aria-label="外部链接"><a href="https://zhouyixiaoxiao.com/">作者主页</a><a href="https://tutorials.zhouyixiaoxiao.com/">双语数学教程</a><a href="https://github.com/zhouyi-xiaoxiao/my-math-notes">GitHub 仓库</a></nav></div></footer>
<script>{JS.replace('__CATALOGUE__', data_json)}</script>
</body>
</html>
'''
    OUT.write_text(page, encoding="utf-8")
    print(f"wrote {OUT} with {len(items)} files")


if __name__ == "__main__":
    build()
