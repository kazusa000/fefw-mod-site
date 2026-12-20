import argparse
from datetime import date
from html import escape
import json
from pathlib import Path
import re
import shutil
from urllib.parse import parse_qs, urlsplit


ROOT = Path(__file__).resolve().parent
SITE_NAME = "万缕千丝 · 模组发布站"
VERSION = re.compile(r"v(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def version_parts(version):
    match = VERSION.fullmatch(version)
    if not match:
        raise ValueError("请输入 v1.0.1 格式的版本号。")
    return tuple(map(int, match.groups()))


def validate_download(link):
    parts = urlsplit(link)
    if (parts.scheme != "https" or parts.netloc != "pan.quark.cn"
            or not re.fullmatch(r"/s/[A-Za-z0-9]+/?", parts.path)
            or any(ord(char) < 33 for char in link)):
        raise ValueError("请输入完整的夸克分享链接，例如 https://pan.quark.cn/s/… 。")
    return link


def mod_title(mod):
    return f'{mod["title"]} · {mod["subtitle"]}' if mod.get("subtitle") else mod["title"]


def document(title, main, description="", root="./"):
    full_title = SITE_NAME if not title else f"{title} | {SITE_NAME}"
    header = f"""
<a class="skip" href="#content">跳到正文</a>
<header class="site-header"><div class="wrap nav-bar">
  <a class="brand" href="{root}"><span aria-hidden="true" class="brand-icon">万</span><span>万缕千丝</span><span class="brand-caption">模组发布站</span></a>
  <nav aria-label="主要导航"><a class="game-nav" href="{root}#base-game">游戏本体</a><a href="{root}#mods">全部 Mod</a><a href="{root}#authors">作者</a></nav>
</div></header>
"""
    footer = '<footer class="site-footer"><div class="wrap">万缕千丝 PC 转译版 · 同人 Mod</div></footer>'
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{escape(description or '浏览万缕千丝 PC 转译版的 Mod、更新记录与下载链接。')}">
  <meta name="theme-color" content="#132227">
  <title>{escape(full_title)}</title>
  <link rel="stylesheet" href="{root}assets/site.css?v=6">
</head>
<body>{header}{main}{footer}</body>
</html>"""


def card(mod):
    releases = mod.get("releases", [])
    badge = releases[0]["version"] if releases else "独立工具"
    action = "查看详情" if releases and releases[0]["download"] is None else "查看与下载"
    return f"""
<a class="card card--{escape(mod['slug'])}" href="./mods/{escape(mod['slug'])}/">
  <img src="./assets/{escape(mod['cover'])}" alt="" loading="lazy">
  <div class="card-info">
    <div class="card-meta"><span>{escape(mod["category"])}</span><span class="version-tag">{escape(badge)}</span></div>
    <h4>{escape(mod_title(mod))}</h4>
    <p>{escape(" · ".join(mod["highlights"]))}</p>
    <span class="card-action">{action}</span>
  </div>
</a>"""


def base_game_card(game):
    archive = game["archive"]
    link = game["download"]
    action = '<span class="game-pending">夸克链接待填</span>'
    if link:
        action = f'<a class="button primary" href="{escape(link)}" rel="noopener noreferrer">夸克网盘下载本体</a>'
        password = parse_qs(urlsplit(link).query).get("pwd", [""])[0]
        if password:
            action += f'<span>提取码 <strong>{escape(password)}</strong></span>'
    return f"""
  <section id="base-game" class="wrap game-panel" aria-labelledby="game-title">
    <div class="game-heading">
      <h2 id="game-title"><span>《火焰纹章：万缕千丝》</span>游戏本体下载</h2>
      <strong>首次游玩必下</strong>
    </div>
    <div class="game-spec">
      <strong>Windows x64 · 纯净本体 {escape(game["version"])} · 转译器 {escape(game["translator_version"])}</strong>
      <span>{archive["bytes"] / 2**30:.2f} GiB（{archive["bytes"]:,} 字节）</span>
    </div>
    <div class="game-action">{action}</div>
    <ol class="game-steps">
      <li>解压游戏本体</li>
      <li>将扩展包解压到 <code>mods</code></li>
      <li>在 <code>fefw-launcher.exe</code> 运行 <strong>Set up</strong></li>
    </ol>
    <p class="game-tip">只玩本体可直接运行 <code>fefw.exe</code>。启动器若提示选择游戏文件夹，请选择解压目录中的 <code>game</code>。</p>
    <p class="game-checksum">{escape(archive["filename"])}<span>SHA-256</span><code>{escape(archive["sha256"])}</code></p>
  </section>"""


def homepage(catalog):
    authors = []
    for author in catalog["authors"]:
        name = escape(author["name"])
        url = escape(author["bilibili"])
        cards = "".join(card(mod) for mod in catalog["mods"] if mod["author"] == author["name"])
        authors.append(f"""
<section>
  <div class="author-row"><h3>{name}</h3><a href="{url}" rel="noopener noreferrer">B 站主页</a></div>
  <div class="cards">{cards}</div>
</section>""")
    return document("", f"""
<main id="content">
  <section class="masthead">
    <div class="wrap">
      <div class="masthead-copy">
        <p class="eyebrow">PC 转译版</p>
        <h1>万缕千丝<span>模组发布站</span></h1>
        <p>下载游戏本体、风花雪月合集、Engage 角色、烈火之剑合集、职业扩展与实用工具。</p>
        <a class="button light" href="#mods">浏览 Mod</a>
      </div>
      <figure class="masthead-art"><img src="./assets/hero.webp" alt="风花雪月篇的艾黛尔贾特实机造型" width="590" height="477" fetchpriority="high"></figure>
    </div>
  </section>
  {base_game_card(catalog["base_game"])}
  <section id="mods" class="wrap mod-index">
    <h2>全部 Mod</h2>
    <div id="authors">{"".join(authors)}</div>
  </section>
</main>""")


def archive_info(release, label=""):
    heading = f'\n        <p><strong>{escape(label)}</strong></p>' if label else ""
    if "legacy_filename" in release:
        return f'<div class="archive">{heading}<p>{escape(release["legacy_filename"])}</p></div>'
    archive = release["archive"]
    size = archive["bytes"]
    unit = f"{size / 2**30:.2f} GiB" if size >= 2**30 else f"{size / 2**20:.2f} MiB"
    return f"""
      <div class="archive">{heading}
        <p>{escape(archive["filename"])}</p>
        <p>{size:,} 字节（约 {unit}）</p>
        <p>SHA-256</p>
        <code>{escape(archive["sha256"])}</code>
      </div>"""


def detail_page(mod, author):
    root = "../../"
    history = mod.get("releases", [])
    latest = history[0] if history else None
    download = latest["download"] if latest else mod["download"]
    label = mod_title(mod)
    version = f'<p>当前版本 <strong class="version-tag">{escape(latest["version"])}</strong></p>' if latest else ""
    extract_code = parse_qs(urlsplit(download or "").query).get("pwd", [""])[0]
    video = ""
    if mod.get("video"):
        video_label = mod.get("video_label") or "B 站演示"
        video = f'<a class="button outline" href="{escape(mod["video"])}" rel="noopener noreferrer">{escape(video_label)}</a>'
    source = f'<a class="button outline" href="{escape(mod["source"])}" rel="noopener noreferrer">GitHub 源码与说明</a>' if mod.get("source") else ""
    if download:
        primary = f'<a class="button primary" href="{escape(download)}" rel="noopener noreferrer">夸克网盘下载</a>'
    else:
        primary = '<p class="code">下载待开放</p>'
    archive = latest.get("archive") if latest else None
    verification = ""
    download_title = "下载 Mod" if latest else "下载工具"
    if latest and "patch_from" in latest:
        by_version = {r["version"]: r for r in history}
        chain = [latest]
        while "patch_from" in chain[-1]:
            chain.append(by_version[chain[-1]["patch_from"]])
        chain.reverse()
        download_title = "下载差分补丁与全量包"
        hint = latest.get("install_hint") or (
            f'已装 {latest["patch_from"]} 只需下载最后一个补丁。'
            '新玩家请从全量包开始，按下列顺序安装，已有版本可跳过。安装后重跑 Set up。')
        version += f'<p>{escape(hint)}</p>'
        verification = archive_info(chain[0], f'{chain[0]["version"]} 全量包')
        for patch in chain[1:]:
            verification += archive_info(patch, f'{patch["patch_from"]} → {patch["version"]} 差分补丁')
    elif archive:
        download_title = "下载单份完整版"
        if latest.get("install_hint"):
            version += f'<div class="upgrade-notice"><strong>旧版升级必读</strong><p>{escape(latest["install_hint"])}</p></div>'
        verification = archive_info(latest)
    if mod.get("download_title"):
        download_title = escape(mod["download_title"])
    code = f'<p class="code">提取码 <strong>{escape(extract_code)}</strong></p>' if extract_code else ""
    subtitle = f'<span class="subtitle">{escape(mod["subtitle"])}</span>' if mod.get("subtitle") else ""
    guide = ""
    if mod.get("guide"):
        paragraphs = "".join(f"<p>{escape(line)}</p>" for line in mod["guide"].splitlines() if line.strip())
        if mod.get("commands"):
            commands = escape("\n".join(mod["commands"]))
            paragraphs += f"<pre><code>{commands}</code></pre>"
        guide = f'<section class="prose"><h2>安装与使用</h2>{paragraphs}</section>'
    facts = "".join(f"<li>{escape(fact)}</li>" for fact in mod["highlights"])
    releases = []
    for release in history:
        published = escape(release["date"])
        link = release["download"]
        action = (f'<a class="text-link" href="{escape(link)}" rel="noopener noreferrer">下载此版本</a>'
                  if link else '<span>下载待开放</span>')
        # A shared folder may only contain the current release and its prerequisites.
        if link and link == download:
            action = ""
        releases.append(f"""
<article class="release">
  <h3>{escape(release["version"])} <time datetime="{published}">{published}</time></h3>
  <p>{escape(release["notes"])}</p>
  {action}
</article>""")
    release_section = '<section class="prose"><h2>版本记录</h2>' + "".join(releases) + "</section>" if releases else ""
    return document(label, f"""
<main id="content" class="wrap detail detail--{escape(mod['slug'])}">
  <nav class="breadcrumbs" aria-label="当前位置"><a href="{root}#mods">全部 Mod</a><span aria-hidden="true">/</span>{escape(label)}</nav>
  <div class="detail-grid">
    <header class="detail-copy">
      <p class="eyebrow">{escape(mod["category"])}</p>
      <h1>{escape(mod["title"])}{subtitle}</h1>
      <p class="summary">{escape(mod["description"])}</p>
      <figure><img src="{root}assets/{escape(mod["cover"])}" alt="{escape(label)}展示图"></figure>
    </header>
    <aside class="download-box" aria-labelledby="download-title">
      <a class="game-prerequisite" href="{root}#base-game">还没安装游戏？<strong>下载游戏本体 <span aria-hidden="true">→</span></strong></a>
      <h2 id="download-title">{download_title}</h2>
      {version}
      {primary}
      {code}
      {verification}
      {video}
      {source}
      <p class="author-name">作者 <a class="text-link" href="{escape(author["bilibili"])}">{escape(author["name"])}</a></p>
    </aside>
    <div class="detail-body">
      <ul class="facts">{facts}</ul>
      {guide}
      {release_section}
    </div>
  </div>
</main>""", mod["description"], root=root)


def load_catalog(path, *, preview=False):
    catalog = json.loads(path.read_text(encoding="utf-8"))
    game = catalog["base_game"]
    version_parts(game["version"])
    version_parts("v" + game["translator_version"])
    archive = game["archive"]
    if (not re.fullmatch(r"[^/\\]+\.zip", archive["filename"])
            or game["version"] not in archive["filename"]
            or not archive["filename"].endswith(f'-recomp-{game["translator_version"]}.zip')
            or type(archive["bytes"]) is not int or archive["bytes"] <= 0
            or not re.fullmatch(r"[a-fA-F0-9]{64}", archive["sha256"])):
        raise ValueError("游戏本体的文件名、版本、字节数或 SHA-256 有误。")
    if game["download"] is not None:
        validate_download(game["download"])
    elif not preview:
        raise ValueError("请补齐游戏本体的夸克链接，或用 --preview 本地预览。")
    authors = {author["name"]: author for author in catalog["authors"]}
    if len(authors) != len(catalog["authors"]):
        raise ValueError("作者名称必须唯一。")
    seen_slugs = set()
    for mod in catalog["mods"]:
        slug = mod["slug"]
        if not SLUG.fullmatch(slug) or slug in seen_slugs:
            raise ValueError(f"Mod 路径重复或无效：{slug}")
        seen_slugs.add(slug)
        if mod["author"] not in authors:
            raise ValueError(f"{slug}：作者必须先加入作者列表。")
        if not re.fullmatch(r"[a-z0-9-]+\.(?:webp|svg)", mod["cover"]) or not (ROOT / "assets" / mod["cover"]).is_file():
            raise ValueError(f"{slug}：封面文件缺失或不在 assets 中。")
        seen_versions = set()
        releases = mod.get("releases", [])
        if mod.get("source") and not re.fullmatch(r"https://github\.com/[A-Za-z0-9-]+/[A-Za-z0-9_.-]+/?", mod["source"]):
            raise ValueError(f"{slug}：源码链接必须指向公开 GitHub 仓库。")
        if not releases:
            if not mod.get("download"):
                raise ValueError(f"{slug}：至少需要一条版本记录或一个独立工具下载链接。")
            validate_download(mod["download"])
        elif mod.get("download"):
            raise ValueError(f"{slug}：独立下载链接不能和版本记录并用。")
        for release in releases:
            version = release["version"]
            version_parts(version)
            if version in seen_versions:
                raise ValueError(f"{slug}：版本 {version} 重复。")
            seen_versions.add(version)
            if date.fromisoformat(release["date"]).isoformat() != release["date"]:
                raise ValueError(f"{slug} {version}：请使用 YYYY-MM-DD 日期格式。")
            if not release["notes"].strip():
                raise ValueError(f"{slug} {version}：请填写更新内容。")
            if "legacy_filename" in release:
                if ("archive" in release or "patch_from" in release
                        or not re.fullmatch(r"[^/\\]+-[0-9]{8}-[0-9]{4}\.zip", release["legacy_filename"])):
                    raise ValueError(f"{slug} {version}：请核对旧版全量包的时间戳文件名。")
            if "archive" in release:
                archive = release["archive"]
                if (not re.fullmatch(r"[^/\\]+-" + re.escape(version) + r"\.zip", archive["filename"])
                        or type(archive["bytes"]) is not int or archive["bytes"] <= 0
                        or not re.fullmatch(r"[a-fA-F0-9]{64}", archive["sha256"])):
                    raise ValueError(f"{slug} {version}：请核对文件名、字节数和 SHA-256。")
            if release["download"] is None:
                if not preview:
                    raise ValueError(f"{slug} {version}：请补齐夸克链接，或用 --preview 本地预览。")
            else:
                validate_download(release["download"])
        by_version = {r["version"]: r for r in releases}
        for release in releases:
            if "patch_from" not in release:
                continue
            base = by_version.get(release["patch_from"])
            if (not base or not (base.get("archive") or base.get("legacy_filename")) or not release.get("archive")
                    or version_parts(base["version"]) >= version_parts(release["version"])
                    or not release["archive"]["filename"].endswith(f'-{base["version"]}-to-{release["version"]}.zip')
                    or (release["download"] and release["download"] != base["download"])):
                raise ValueError(f'{slug} {release["version"]}：请核对差分补丁的前置版本、文件名、校验信息和共用链接。')
        releases.sort(key=lambda release: version_parts(release["version"]), reverse=True)
    return catalog, authors


def build(output, catalog_path, *, preview=False):
    catalog, authors = load_catalog(catalog_path, preview=preview)
    output.mkdir(parents=True, exist_ok=True)
    (output / "index.html").write_text(homepage(catalog), encoding="utf-8")
    (output / ".nojekyll").touch()
    shutil.copytree(ROOT / "assets", output / "assets", dirs_exist_ok=True)
    for mod in catalog["mods"]:
        folder = output / "mods" / mod["slug"]
        folder.mkdir(parents=True, exist_ok=True)
        page = detail_page(mod, authors[mod["author"]])
        (folder / "index.html").write_text(page, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Generate static FEFW Mod pages.")
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    parser.add_argument("--catalog", type=Path, default=ROOT / "catalog.json")
    parser.add_argument("--preview", action="store_true", help="本地预览尚未填写下载链接的版本")
    args = parser.parse_args()
    build(args.output, args.catalog, preview=args.preview)


if __name__ == "__main__":
    main()
