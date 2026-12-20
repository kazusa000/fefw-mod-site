# 万缕千丝 Mod 发布站

在 [发布站](https://kazusa000.github.io/fefw-mod-site/) 下载《万缕千丝》PC 纯净本体、职业扩展、风花雪月合集、Engage 篇、烈火之剑合集、角色测试场、TK-viewer 和存档编辑器。

## 发布更新

1. 在 `catalog.json` 找到对应 Mod，在 `releases` 添加一条记录，填写 `version`、`date`、`notes` 和 `download`。
2. 版本号采用 `v1.0.1` 格式，日期采用 `YYYY-MM-DD` 格式。下载链接填写完整的夸克分享地址，可以带提取码。保留之前的版本记录。
3. 提交 PR。GitHub Actions 会检查数据并构建网站。PR 合并到 `main` 后，GitHub Pages 自动上线。每个 Mod 的详情页按版本号从新到旧展示。

没有单独版本记录的工具可以填写独立的 `download` 链接，并用 `source` 指向公开的 GitHub 源码仓库。

游戏本体在 `base_game` 中维护。填写本体版本 `version`、转译器版本 `translator_version`、分享链接 `download` 和校验信息 `archive`。首页横幅与详情页的本体入口共用这份信息。

新版全量包和差分补丁用 `archive` 记录 ZIP 的 `filename`、`bytes` 和 `sha256`。职业包 v1.1.2 沿用时间戳文件名，只有文件名可核实时用 `legacy_filename`。差分补丁用 `patch_from` 指定直接前置版本，同一安装链共用夸克链接。下载区按安装顺序列出所需文件。

新全量包独立发布时省略 `patch_from`，可用 `install_hint` 突出升级注意事项。风花雪月 v3.1.0 单独提供全量包，v3.0.0 至 v3.0.4 保留原分享。版本记录只为与当前下载地址不同的历史分享显示下载按钮。

## 本地预览

待发布版本的 `download` 可暂填 `null`。本地预览将显示「下载待开放」，保留历史版本的下载链接。正式构建 `python build.py` 会拒绝缺少链接的版本。上线前请补齐实际夸克链接，核对日期、文件名、字节数和 SHA-256。

在仓库目录运行以下命令，然后在浏览器打开 [本地预览](http://127.0.0.1:8000/)。

```sh
python build.py --preview
python -m http.server 8000 --bind 127.0.0.1 --directory dist
```

站点代码采用 [MIT 许可](LICENSE)。模组、游戏画面和宣传素材的权利归各自权利人。
