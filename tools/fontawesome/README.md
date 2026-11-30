# FontAwesome 图标字体裁剪

全站只用到 134 个图标，而 Font Awesome 7 全量约 90 KB CSS + 254 KB 字体。
裁剪后：CSS 28 KB + 字体 21 KB。

## 用法

```bash
# 1. 拿到 FA 7 的 npm 包
npm pack @fortawesome/fontawesome-free@7
tar -xzf fortawesome-fontawesome-free-7*.tgz

# 2. 按全站实际使用的图标生成精简 CSS
#    输入：package/css/all.min.css
#    输出：source/css/fontawesome-subset.css
python tools/fontawesome/mkcss.py

# 3. 从精简后的 CSS 反推码位，子集化字体
#    输出：source/webfonts/fa-{solid-900,regular-400,brands-400}.subset.woff2
python tools/fontawesome/resubset.py
```

## 两个关键坑

1. **码位必须从 CSS 提取**（正则 `--fa:"\\([0-9a-f]{4,6})"`），
   不能从 `package/metadata/icons.json` 的 `styles` 数组推：
   有 29 个 FA5 遗留别名（`fa-adjust`、`fa-home`、`fa-search` …）的 `styles` 是空数组，
   按 styles 过滤会漏掉它们，页面上显示成方框。

2. **不要重复套用 woff2 替换**：`resubset.py` 已经把 `url()` 换成 `.subset.woff2` 并补了
   `format("woff2")`，再跑一次会得到 `format("woff2") format("woff2")`。

## 新增图标时

在 `source/css/fontawesome-subset.css` 里加上该图标对应的 `--fa:"\fXXX"` 定义块，
然后重跑第 3 步即可。
