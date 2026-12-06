# 高焱 · 个人主页

纯静态网站（HTML / CSS / 原生 JS），无构建依赖。

- `index.html`：首页
- `assets/`：样式、脚本、本地字体
- `articles/`：文章页，由 `_build/build_articles.py` 从 Markdown 生成

## 更新文章

```bash
python3 _build/build_articles.py <文章源目录>
```

脚本顶部的 `PUBLISH` 控制发布哪些篇目，`KEEP_DIAGRAMS` 控制是否放示意图。
