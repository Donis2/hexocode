# 本站相对原版的可维护改动清单

> 目的：下次升级 Hexo / Butterfly 时，按本清单逐项回填，避免自定义功能丢失。
> 当前基线：**Hexo 8.1.2** + **Butterfly 5.7.3**（2026-11-30 升级完成）

## 一、升级主题的标准流程

```bash
# 1. 备份当前主题（含所有自定义）
cp -r themes/butterfly .dsh-backup/theme-<旧版本号>

# 2. 拉取新版本到临时目录，不要直接覆盖
npm pack hexo-theme-butterfly@<新版本号>
tar -xzf hexo-theme-butterfly-<新版本号>.tgz -C .dsh-tmp/v<版本号>

# 3. 逐文件比对，只把「纯上游改动」的文件覆盖回来
#    ⚠ 不要用 diff -rq：npm 包是 LF，本地是 CRLF，会导致所有文件都显示不同
#    用换行归一化后的比对脚本，输出「已修改 / 新增 / 被删」三类
node tools/theme-diff.js .dsh-tmp/v<版本号>/package

# 4. 按下表处理
#    - 表中「已修改」的文件：手工合并上游改动，保留本地追加部分
#    - 表中「新增」的文件：直接复制过去，不会被上游覆盖
#    - 其余文件：从新版本整体覆盖

# 5. 重建验证
npx hexo clean && npx hexo generate
```

---

## 二、主题目录内改动（`themes/butterfly/`）

### A. 已修改的上游文件（升级时必须手工合并）

| 文件 | 改了什么 | 为什么 |
|---|---|---|
| `plugins.yml` | 新增 `aplayer_css`、`aplayer_js`（1.10.1）、`meting_js`（1.1.6）三个 CDN 条目 | 5.7.x 上游删除了 APlayer 支持，音乐页需要 |
| `layout/includes/additional-js.pug` | 在 pjax 分支前插入 `include ./third-party/aplayer.pug` | 同上，注入播放器脚本 |
| `layout/page.pug` | 增加 `when 'collect'`、`when 'bangumi'` 两个分派分支 | 书架页、追番页需要独立模板 |
| `layout/archive.pug` | 末尾追加 `<div id="posts-chart" data-start="2024-10" …>` | 归档页的文章统计图 |
| `layout/includes/page/tags.pug` | 追加 `<div id="tags-chart" data-length="10" …>`，并给 `cloudTags` 传 `custom_colors` | 标签页统计图 + 随机配色 |
| `layout/includes/page/categories.pug` | 追加 `<div id="categories-chart" data-parent="true" …>` | 分类页统计图 |
| `layout/includes/third-party/chat/tidio.pug` | `//code.tidio.co/…` → `https://code.tidio.co/…` | 协议相对 URL 会被 ORB 拦截 |
| `scripts/helpers/page.js` | 追加 `toStar` helper（半星/空星） | 书架页评分星级 |
| `source/css/_layout/third-party.styl` | 追加 `.aplayer` 与 `.container .aplayer` 样式 | 播放器外观 |
| `source/css/_mode/darkmode.styl` | 在 `[data-theme='dark']` 顶层追加 `.aplayer { filter: brightness(.8) }` | 暗色模式播放器压暗（注意缩进层级） |

### B. 新增文件（上游没有，直接保留即可）

| 文件 | 用途 |
|---|---|
| `layout/includes/third-party/aplayer.pug` | 播放器脚本注入 + pjax 生命周期钩子 |
| `layout/includes/page/collect.pug` | 书架页模板 |
| `layout/includes/page/bangumi.pug` | 追番页模板 |
| `scripts/helpers/charts.js` | echarts 统计图初始化 |
| `source/css/_page/collect.styl` | 书架/追番页样式 |
| `source/webfonts/fa-solid-900.subset.woff2` | 图标字体子集（见下） |
| `source/webfonts/fa-regular-400.subset.woff2` | 同上 |
| `source/webfonts/fa-brands-400.subset.woff2` | 同上 |

### C. 务必注意

- **不要覆盖** `source/css/fontawesome-subset.css`：这是按全站实际用到的 134 个图标裁剪过的 Font Awesome 7 样式（90 KB → 28 KB）。
- 裁剪流程：`tools/fontawesome/mkcss.py`（过滤样式）→ `tools/fontawesome/resubset.py`（fontTools 子集化 woff2）。
  关键坑：**图标码位必须从 CSS 的 `--fa:"\f005"` 里提取**，不能从 `icons.json` 的 `styles` 数组推（29 个 FA5 遗留别名 `styles: []`，会漏掉导致方框）。
  字体总重 254 KB → 21 KB。
- `source/css/` 与 `source/img/` 是站点级新增资源（自建图床、图标字体），不属于主题。

---

## 三、站点根部改动

| 文件 | 改了什么 |
|---|---|
| `package.json` | hexo ^8.1.2；移除 `pjax`/`install`/`hexo-theme-landscape`/`hexo-theme-solitude`/`hexo-wordcount`；新增 `hexo-generator-searchdb` |
| `_config.yml` | `url` 为 `https://donis2.github.io/`；新增 `search:` 段（`path: search.json` 等）；`deploy.repo` 改走 SSH |
| `_config.butterfly.yml` | 见下节 |
| `.github/workflows/main.yml` | Node 18 → 22，actions v3 → v4，`npm ci`，清理 `.deploy_git`；部署步骤用 `url.insteadOf` 注入 `x-access-token:${GH_TOKEN}`，并在 `hexo deploy` 前用 `sed` 把 `deploy.repo` 由 SSH 临时改成 HTTPS（CI 无 SSH 私钥） |
| `hexo-offline.config.cjs` | 移除废弃的 `globDirectory` / `swDest`（v5 已固定输出 service-worker.js） |
| `source/CNAME` | **已删除**（不再使用自定义域名，回归 `donis2.github.io`） |
| `CNAME`（仓库根目录） | **已删除**：内容是 `liuxizhai.meq.cc` / `liuxizhai.voin.ink` 两行的废弃残留，Hexo 不读取根目录 CNAME |
| `pnpm-lock.yaml` | **已删除**：陈旧未用（CI 用 `npm ci` + `package-lock.json`），双 lockfile 易混淆 |
| `.gitmodules` | 删掉 `.deploy_git`、`themes/solitude` 两个失效声明，只保留 `themes/butterfly` |
| `source/list/bilibili/index.md` | `type:` 设为 `bangumi`（原来为空，页面是空白的） |
| `source/_data/link.yml` / `source/about/index.md` | 站点链接统一为 `https://donis2.github.io/` |
| `source/_posts/windows for docker安装halo.md` | 换掉已无法解析的 `picst.sunbangyan.cn` 图床；修正版权链接 |

### `_config.butterfly.yml` 关键项

| 配置 | 值 | 说明 |
|---|---|---|
| `CDN.option.fontawesome` | `/css/fontawesome-subset.css` | 用本地图标字体替代 jsDelivr 的 7.3.1 全量版 |
| `lazyload.enable` / `native` | `true` / `true` | 浏览器原生 `loading="lazy"`，不加载 lazyLoad 库 |
| `search.use` | `local_search` | 配合 hexo-generator-searchdb |
| `instantpage` | `true` | 预取 |
| `aplayerInject` | 保留（非上游配置项） | 播放器注入开关 |
| `theme_color` | 保留（非上游配置项） | 5.7.x 的 `var.styl` 仍读取 |
| `syntax_highlighter` | 保留（非上游配置项） | 5.7.x 的 `head/config.pug` 仍读取 |

---

## 四、每次升级后的回归检查

1. `npx hexo clean && npx hexo generate` — 应无警告（除 Browserslist 数据陈旧提示）
2. 访问这 7 个页面，确认无 JS 报错、图片无 404：
   `/`、`/posts/3`、`/list/music/`、`/articles/tags/`、`/articles/archives/`、`/liuxishuyuan/collect/`、`/list/bilibili/`
3. 音乐页的播放器必须渲染出子元素（`#aplayer-xxx` 下有 `aplayer-body`），否则是 APlayer/Meting 脚本没加载
4. 图标：搜索框、侧栏、社交图标不能出现方框（方框 = 字体子集缺码位）
5. 暗色模式下播放器应偏暗

---

## 五、⚠ 部署必读：主题是 git submodule

`themes/butterfly` 不是普通目录，而是指向你自己 fork 的 submodule：

```
.gitmodules:  path = themes/butterfly
              url  = https://github.com/Donis2/hexo-theme-butterfly.git
              branch = dev
```

CI 用 `actions/checkout@v4` + `submodules: recursive`，**检出的是主仓库里记录的 gitlink 提交，而不是你本地的工作区**。

当前状态（2026-11-30 升级后）：

| | 值 |
|---|---|
| 主仓库记录的 gitlink | `d9d1883` |
| 该提交的主题版本 | **5.5.0** |
| 本地工作区实际版本 | **5.7.3** |
| 本地未提交的主题改动 | **100 个文件**（含 5.7.3 升级、bangumi.pug、aplayer.pug、图标子集等） |

**后果**：如果现在直接 `git push` 触发 CI，线上会构建出 **5.5.0 + 没有追番页 + 没有播放器** 的旧站，
本地验证的一切都不会生效。

**正确发布顺序**：

```bash
# 1. 先提交主题子模块（需要能访问 GitHub）
cd themes/butterfly
git add -A
git commit -m "update to 5.7.3 + custom pages"
git push origin dev

# 2. 回到主仓库，把 gitlink 指向新提交
cd ../..
git add themes/butterfly
git commit -m "bump theme submodule"

# 3. 再推主仓库，触发 CI
git push
```

若暂时无法访问 GitHub，可临时把 CI 改成不使用 submodule（把主题内容直接纳入主仓库），
但那样会失去子模块的版本管理，不推荐长期使用。
