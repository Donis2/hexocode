# 柳溪斋 · Hexo 博客源码

<https://donis2.github.io/>

Hexo + Butterfly 主题的博客源码仓库。本仓库只保存**源码**，`public/` 与 `.deploy_git/` 都是构建产物，已被 git 忽略。

## 环境

| 组件 | 版本 |
| --- | --- |
| Hexo | 8.1.2 |
| hexo-cli | 4.3.2 |
| Butterfly | 5.7.3（子模块 `themes/butterfly`） |
| Node.js | ≥ 20.19.0（CI 用 22） |

## 常用命令

```bash
npm ci             # 安装依赖
npx hexo server    # 本地预览 http://localhost:4000
npx hexo clean     # 清理缓存与 public/
npx hexo generate  # 生成静态站点
npx hexo deploy    # 部署到 Donis2/donis2.github.io
```

## 目录说明

```
_config.yml            # Hexo 主配置（站点、永久链接、deploy）
_config.butterfly.yml  # 主题配置
source/                # 文章、页面、数据文件
  _posts/              # 文章
  _data/               # link.yml、shuoshuo.yml、collect.yml、bangumis.json 等
  css/fontawesome-subset.css   # 裁剪后的 Font Awesome
  webfonts/            # 裁剪后的字体子集
  img/                 # 站点图片
themes/butterfly/      # 主题子模块（Donis2/hexo-theme-butterfly）
tools/                 # 升级辅助脚本：theme-diff.js、fontawesome/
.github/workflows/     # GitHub Actions 自动构建部署
```

## 部署

推送 `main` 分支后，GitHub Actions（`.github/workflows/main.yml`）会自动 `npm ci` → `hexo generate` → 推送到 `Donis2/donis2.github.io`，由 GitHub Pages 发布。

CI 依赖仓库 Secret `GH_TOKEN`（classic PAT，`repo` 权限），用于向 Pages 仓库推送。token 过期会导致 Deploy 步骤报 `Invalid username or token`。

本地手动部署走 SSH：

```bash
npx hexo deploy
```

## 多账号 Git 配置

本机有两个 GitHub 账号，按仓库分开配置：

```bash
# Donis2（2561055937@qq.com）—— 本仓库 butterfly
git config --global user.name donis2
git config --global user.email 2561055937@qq.com

# liuxizhaizhu（3277006245@qq.com）—— anzhiyu 主题仓库
git config --global user.name liuxizhaizhu
git config --global user.email 3277006245@qq.com
```

Donis2 的写权限只能通过 SSH key，HTTPS 上 `origin` 会 403：

```bash
git push git@github.com:Donis2/hexocode.git main
```

## 维护文档

主题升级步骤、被修改过的主题文件清单、回归检查项，全部记在 [CUSTOM-CHANGES.md](CUSTOM-CHANGES.md)。**升级主题前先读它**，否则自定义会被上游覆盖。
