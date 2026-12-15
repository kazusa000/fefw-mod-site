# 万缕千丝 Mod 发布站

在 [发布站](https://kazusa000.github.io/fefw-mod-site/) 浏览职业扩展、风花雪月合集（含《异史织录 I · 风花雪月》四线主线）、Engage 篇、烈火之剑合集和角色测试场的版本记录与夸克下载链接，也可以找到独立存档编辑器的便携包、演示和源码。

## 发布更新

1. 在 `catalog.json` 找到对应 Mod，在 `releases` 添加一条记录，填写 `version`、`date`、`notes` 和 `download`。
2. 版本号采用 `v1.0.1` 格式，日期采用 `YYYY-MM-DD` 格式。下载链接填写完整的夸克分享地址，可以带提取码。保留之前的版本记录。
3. 提交 PR。GitHub Actions 会检查数据并构建网站。PR 合并到 `main` 后，GitHub Pages 自动上线。每个 Mod 的详情页按版本号从新到旧展示。

没有单独版本记录的工具可以填写独立的 `download` 链接，并用 `source` 指向公开的 GitHub 源码仓库。

风花雪月合集的全量包和差分补丁分别在 `three-houses` 下保留版本记录，用 `archive` 记录 ZIP 的 `filename`、`bytes` 和 `sha256`。差分补丁用 `patch_from` 指定直接前置版本。例如，v3.0.2 的前置版本为 v3.0.1，文件名以 `-v3.0.1-to-v3.0.2.zip` 结尾。各补丁与全量包共用夸克链接，下载区按安装顺序列出所需各包的校验信息。

## 本地预览

待发布版本的 `download` 可暂填 `null`。本地预览将显示「下载待开放」，保留历史版本的下载链接。正式构建 `python build.py` 会拒绝缺少链接的版本。上线前请补齐实际夸克链接，核对日期、文件名、字节数和 SHA-256。

在仓库目录运行以下命令，然后在浏览器打开 [本地预览](http://127.0.0.1:8000/)。

```sh
python build.py --preview
python -m http.server 8000 --bind 127.0.0.1 --directory dist
```

站点代码采用 [MIT 许可](LICENSE)。模组、游戏画面和宣传素材的权利归各自权利人。
