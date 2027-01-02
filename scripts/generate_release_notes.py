#!/usr/bin/env python3
"""自动生成按 GKI 基线分组的 GitHub Release 发布说明（含上游更新明细、适用机型与线刷包速查表、工具版本与原项目链接，不含冗长 SHA256 段）。"""

from __future__ import annotations

import argparse
import json
import subprocess
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional, Tuple


USER_AGENT = "redmi-gki-kernel-release-notes/2.0"
MAX_COMMITS_SHOWN = 12


def http_get_json(url: str, timeout: int = 12, retries: int = 3) -> Optional[object]:
    for attempt in range(1, retries + 1):
        req = urllib.request.Request(
            url,
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception:
            if attempt < retries:
                time.sleep(2 * attempt)
    return None


def derive_gitea_web_and_api(repo_url: str) -> Tuple[str, str]:
    parsed = urllib.parse.urlparse(repo_url)
    repo_path = parsed.path.strip("/")
    if repo_path.endswith(".git"):
        repo_path = repo_path[:-4]
    web_base = f"{parsed.scheme}://{parsed.netloc}/{repo_path}"
    api_base = f"{parsed.scheme}://{parsed.netloc}/api/v1/repos/{repo_path}"
    return web_base, api_base


def git_log_range(repo_dir: Optional[Path], prev_sha: str, cur_sha: str) -> List[Tuple[str, str]]:
    if not repo_dir or not (repo_dir / ".git").exists():
        return []
    if not prev_sha or not cur_sha or prev_sha == cur_sha:
        return []
    try:
        chk = subprocess.run(
            ["git", "-C", str(repo_dir), "cat-file", "-e", f"{prev_sha}^{{commit}}"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        if chk.returncode != 0:
            return []
        out = subprocess.check_output(
            [
                "git",
                "-C",
                str(repo_dir),
                "log",
                "--no-merges",
                f"--max-count={MAX_COMMITS_SHOWN + 1}",
                "--format=%H%x1f%s",
                f"{prev_sha}..{cur_sha}",
            ],
            text=True,
            stderr=subprocess.DEVNULL,
        )
        commits: List[Tuple[str, str]] = []
        for line in out.splitlines():
            if "\x1f" in line:
                sha, subj = line.split("\x1f", 1)
                commits.append((sha.strip(), subj.strip()))
        return commits
    except Exception:
        return []


def gitlab_compare_commits(prev_sha: str, cur_sha: str) -> List[Tuple[str, str]]:
    if not prev_sha or not cur_sha or prev_sha == cur_sha:
        return []
    url = (
        "https://gitlab.com/api/v4/projects/simonpunk%2Fsusfs4ksu/repository/compare"
        f"?from={urllib.parse.quote(prev_sha)}&to={urllib.parse.quote(cur_sha)}"
    )
    data = http_get_json(url)
    if not isinstance(data, dict):
        return []
    raw_commits = data.get("commits")
    if not isinstance(raw_commits, list):
        return []
    result: List[Tuple[str, str]] = []
    for item in reversed(raw_commits):
        if isinstance(item, dict) and item.get("id") and item.get("title"):
            result.append((str(item["id"]).strip(), str(item["title"]).strip()))
    return result


def gitlab_single_commit(sha: str) -> Optional[Tuple[str, str]]:
    if not sha:
        return None
    url = f"https://gitlab.com/api/v4/projects/simonpunk%2Fsusfs4ksu/repository/commits/{urllib.parse.quote(sha)}"
    data = http_get_json(url)
    if isinstance(data, dict) and data.get("id") and data.get("title"):
        return (str(data["id"]).strip(), str(data["title"]).strip())
    return None


def gitea_compare_or_recent_commits(api_base: str, prev_sha: str, cur_sha: str) -> List[Tuple[str, str]]:
    if not cur_sha or not prev_sha or prev_sha == cur_sha:
        return []
    data = http_get_json(f"{api_base}/commits?sha={urllib.parse.quote(cur_sha)}&limit={MAX_COMMITS_SHOWN + 5}")
    if not isinstance(data, list):
        return []
    commits: List[Tuple[str, str]] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        sha = str(item.get("sha", "")).strip()
        if sha == prev_sha:
            break
        msg = str((item.get("commit") or {}).get("message", "")).splitlines()[0].strip()
        if sha and msg:
            commits.append((sha, msg))
    return commits


def gitea_release_highlights(api_base: str, version_tag: str, max_bullets: int = 4) -> List[str]:
    tag = version_tag if version_tag.startswith("v") else f"v{version_tag}"
    data = http_get_json(f"{api_base}/releases/tags/{urllib.parse.quote(tag)}")
    if not isinstance(data, dict):
        return []
    body = str(data.get("body") or "")
    bullets: List[str] = []
    for line in body.splitlines():
        s = line.strip()
        if s.startswith("- ") or s.startswith("* "):
            item = s[2:].strip()
            if item:
                if len(item) > 180:
                    item = item[:177].rstrip() + "..."
                bullets.append(item)
                if len(bullets) >= max_bullets:
                    break
    return bullets


def format_commit_list(commits: List[Tuple[str, str]], commit_url_prefix: str) -> List[str]:
    lines: List[str] = []
    for sha, title in commits[:MAX_COMMITS_SHOWN]:
        safe_title = title.replace("\r", " ").replace("\n", " ").strip()
        lines.append(f"  - [`{sha[:8]}`]({commit_url_prefix}/{sha}) {safe_title}")
    if len(commits) > MAX_COMMITS_SHOWN:
        lines.append(f"  - … 其余 {len(commits) - MAX_COMMITS_SHOWN} 条提交请点击上方完整对比链接查看")
    return lines


def generate_notes(args: argparse.Namespace) -> str:
    sukisu_web, sukisu_api = derive_gitea_web_and_api(args.sukisu_repo)
    sukisu_ver_clean = args.sukisu_version_tag.lstrip("v")
    sukisu_release_tag = f"v{sukisu_ver_clean}"
    sukisu_release_url = f"{sukisu_web}/releases/tag/{sukisu_release_tag}"
    sukisu_commit_url = f"{sukisu_web}/commit/{args.sukisu_commit}"

    susfs_repo_web = "https://gitlab.com/simonpunk/susfs4ksu"
    susfs_branch_url = f"{susfs_repo_web}/-/tree/{args.susfs_branch}"
    susfs_commit_url = f"{susfs_repo_web}/-/commit/{args.susfs_commit}"

    kpm_web = "https://git.nya.shirkneko.top:20003/shirkneko/SukiSU_KernelPatch_patch"
    kpm_release_url = f"{kpm_web}/releases/tag/kpm-ci"

    aosp_url = (
        f"https://android.googlesource.com/kernel/common/+/{args.kernel_commit}"
        if args.kernel_commit
        else f"https://android.googlesource.com/kernel/manifest/+/refs/heads/{args.manifest_branch}"
    )

    ak3_web = "https://github.com/WildKernels/AnyKernel3"
    ak3_link = f"{ak3_web}/commit/{args.ak3_commit}" if args.ak3_commit else ak3_web
    pdr_releases_url = "https://github.com/rhythmcache/payload-dumper-rust/releases"

    enable_kpm = str(args.enable_kpm).lower() == "true"

    repacked_devices: List[Dict[str, str]] = []
    if args.repacked_devices_json and Path(args.repacked_devices_json).is_file():
        repacked_devices = json.loads(Path(args.repacked_devices_json).read_text(encoding="utf-8"))

    prev_sukisu_tag = (args.prev_sukisu_version_tag or "").lstrip("v")
    prev_sukisu_commit = (args.prev_sukisu_commit or "").strip()
    prev_susfs_ver = (args.prev_susfs_version or "").strip()
    prev_susfs_commit = (args.prev_susfs_commit or "").strip()
    prev_kernel_commit = (args.prev_kernel_commit or "").strip()

    sukisu_tag_changed = bool(prev_sukisu_tag and prev_sukisu_tag != sukisu_ver_clean)
    sukisu_commit_changed = bool(prev_sukisu_commit and prev_sukisu_commit != args.sukisu_commit)
    susfs_ver_changed = bool(prev_susfs_ver and prev_susfs_ver != args.susfs_version)
    susfs_commit_changed = bool(prev_susfs_commit and prev_susfs_commit != args.susfs_commit)
    kernel_changed = bool(prev_kernel_commit and args.kernel_commit and prev_kernel_commit != args.kernel_commit)

    sukisu_dir = Path(args.sukisu_dir) if args.sukisu_dir else None
    susfs_dir = Path(args.susfs_dir) if args.susfs_dir else None

    changelog_lines: List[str] = []

    if sukisu_tag_changed or sukisu_commit_changed:
        parts = []
        if sukisu_tag_changed:
            parts.append(f"版本 `v{prev_sukisu_tag}` → [`{sukisu_release_tag}`]({sukisu_release_url})")
        if sukisu_commit_changed:
            compare_url = f"{sukisu_web}/compare/{prev_sukisu_commit}...{args.sukisu_commit}"
            parts.append(f"`{args.sukisu_branch}` 提交 `{prev_sukisu_commit[:8]}` → [`{args.sukisu_commit[:8]}`]({sukisu_commit_url})（[查看对比]({compare_url})）")
        changelog_lines.append(f"- **SukiSU Nova** 更新：{'，'.join(parts)}")
        if sukisu_commit_changed:
            commits = git_log_range(sukisu_dir, prev_sukisu_commit, args.sukisu_commit)
            if not commits:
                commits = gitea_compare_or_recent_commits(sukisu_api, prev_sukisu_commit, args.sukisu_commit)
            changelog_lines.extend(format_commit_list(commits, f"{sukisu_web}/commit"))
        if sukisu_tag_changed:
            for h in gitea_release_highlights(sukisu_api, sukisu_release_tag, max_bullets=4):
                changelog_lines.append(f"  - 上游 `{sukisu_release_tag}` 亮点：{h}")
    else:
        changelog_lines.append(
            f"- **SukiSU Nova**：沿用基线 [`{sukisu_release_tag}`]({sukisu_release_url})（`{args.sukisu_branch}` @ [`{args.sukisu_commit[:8]}`]({sukisu_commit_url})）"
        )

    if susfs_ver_changed or susfs_commit_changed:
        ver_part = f"`{prev_susfs_ver}` → `{args.susfs_version}`" if susfs_ver_changed else f"`{args.susfs_version}`"
        if susfs_commit_changed:
            compare_url = f"{susfs_repo_web}/-/compare/{prev_susfs_commit}...{args.susfs_commit}"
            changelog_lines.append(
                f"- **SUSFS (`susfs4ksu`)** 更新：{ver_part}（`{prev_susfs_commit[:8]}` → [`{args.susfs_commit[:8]}`]({susfs_commit_url})，[查看完整对比]({compare_url})）"
            )
            commits = git_log_range(susfs_dir, prev_susfs_commit, args.susfs_commit)
            if not commits:
                commits = gitlab_compare_commits(prev_susfs_commit, args.susfs_commit)
            if commits:
                changelog_lines.extend(format_commit_list(commits, f"{susfs_repo_web}/-/commit"))
        else:
            changelog_lines.append(f"- **SUSFS (`susfs4ksu`)** 更新：{ver_part}（[`{args.susfs_commit[:8]}`]({susfs_commit_url})）")
    else:
        single = gitlab_single_commit(args.susfs_commit)
        suffix = f" — {single[1]}" if single else ""
        changelog_lines.append(
            f"- **SUSFS (`susfs4ksu`)**：沿用 `{args.susfs_version}`（[`{args.susfs_commit[:8]}`]({susfs_commit_url}){suffix}）"
        )

    if kernel_changed:
        changelog_lines.append(
            f"- **AOSP GKI 内核基线** 更新：`{prev_kernel_commit[:8]}` → [`{args.kernel_commit[:8]}`]({aosp_url})（`{args.manifest_branch}`）"
        )

    if not (sukisu_tag_changed or sukisu_commit_changed or susfs_ver_changed or susfs_commit_changed or kernel_changed):
        changelog_lines.append("- **构建说明**：基于当前稳定基线编译发布，同步拉取最新 `kpm-ci` 修补工具、`AnyKernel3` 模板与各机型最新官方国行 ROM `boot.img`。")

    # 适用机型与刷机包对应表
    device_section_lines: List[str] = []
    if repacked_devices:
        ak3_suffix = "KPM" if enable_kpm else "noKPM"
        ak3_primary_name = f"AnyKernel3-{args.kernel_profile}-{args.kernel_release_str}-SukiSU-Nova-SUSFS-{ak3_suffix}.zip"
        ak3_extra_note = "（另附 `-noKPM.zip` 备用包）" if enable_kpm else ""
        fb_prefix = "boot-KPM-fixed" if enable_kpm else "boot-noKPM"
        device_section_lines.extend([
            "### 适用机型与刷机包对应表",
            "",
            f"- **通用 AnyKernel3 卡刷包（以下全部机型通用）**：`{ak3_primary_name}`{ak3_extra_note}",
            f"- **Fastboot 线刷包**：请按下方机型代号选择对应 `{fb_prefix}-<代号>.zip`（同时附带官方原版 `boot-<代号>.zip` 救砖备份）：",
            "",
            "| 机型 | 代号 | 国行 ROM 基线 | Fastboot 线刷包 / 官方原版备份 | 打包状态 |",
            "| :--- | :--- | :--- | :--- | :---: |",
        ])
        for dev in repacked_devices:
            code = dev.get("codename", "")
            name = dev.get("name", code)
            rom = dev.get("rom_tag", "")
            status = dev.get("status", "ok")
            if status == "ok":
                fb_file = f"`{fb_prefix}-{code}.zip` / `boot-{code}.zip`"
                st_txt = "✅ 已打包"
            else:
                fb_file = "—（可使用上方通用 AnyKernel3 卡刷包）"
                st_txt = "⚠️ OTA 提取跳过"
            device_section_lines.append(f"| **{name}** | `{code}` | `{rom}` | {fb_file} | {st_txt} |")
        device_section_lines.append("")

    # 本次编译集成特性
    feature_lines: List[str] = [
        f"- **SukiSU Nova Built-in**：内置内核级 Root（`CONFIG_KSU=y`、`KSU_VERSION={args.ksu_version}`）"
        + (f"，推荐配套管理器 [`{args.sukisu_manager_apk}`]({sukisu_release_url})。" if args.sukisu_manager_apk else "。"),
        "- **兼容 Root 管理器**：除 SukiSU Nova `v3.0.x` / `manager-ci`（最完整支持内置 SUSFS 与 KPM 面板）外，内核签名白名单亦原生兼容 **SukiSU Ultra (3.x)**、**KOWX712/KernelSU (RKSU)** 与 **midori01/KernelSU**。",
        f"- **SUSFS Inline Hook**：内置 `{args.susfs_version}` 内核级隐藏补丁（`CONFIG_KSU_SUSFS=y`、`CONFIG_KSU_SUSFS_INLINE_HOOK=y`）。",
    ]
    if enable_kpm:
        kpimg_note = f"（`kpimg {args.kpimg_version}`）" if args.kpimg_version else ""
        feature_lines.append(
            f"- **KPM 内核模块支持**：已开启 `CONFIG_KPM=y`、`CONFIG_KALLSYMS_ALL=y`，使用 `kptools-linux + kpimg`{kpimg_note} 修补并通过 `patched=true` 校验（同时提供无 KPM 备用卡刷包）。"
        )
    else:
        feature_lines.append("- **KPM 状态**：本次构建未开启 KPM（纯 SukiSU Nova + SUSFS）。")

    if args.kernel_profile in ("android15-6.6", "android16-6.12"):
        extra = "与 `CONFIG_GENDWARFKSYMS` 构建适配" if args.kernel_profile == "android16-6.12" else ""
        feature_lines.append(f"- **HyperOS 4 (OGKI) 兼容修复**：已应用 `kernel/module/version.c` 厂商模块校验兼容{extra}。")

    # 工具与组件版本表
    kpm_ver_cell = (
        f"`{args.kpm_release}` (`kptools-linux` + `kpimg {args.kpimg_version}`)"
        if args.kpimg_version
        else f"`{args.kpm_release}` (`kptools-linux` + `kpimg`)"
    )
    ak3_ver_cell = f"`{args.ak3_commit[:8]}`" if args.ak3_commit else "`master` (latest)"
    pdr_ver_cell = f"`v{args.pdr_version.lstrip('v')}`" if args.pdr_version else "`latest`"
    kernel_sha_cell = f"`{args.kernel_commit[:8]}`" if args.kernel_commit else "`latest`"

    table_lines = [
        "| 组件 / 工具 | 版本与提交 | 原仓库与更新链接 |",
        "| :--- | :--- | :--- |",
        f"| **AOSP GKI 内核** | `{args.kernel_release_str}` (`{args.manifest_branch}` @ {kernel_sha_cell}) | [AOSP kernel/common]({aosp_url}) |",
        f"| **SukiSU Nova** | `{sukisu_release_tag}` (`KSU_VERSION={args.ksu_version}`, `{args.sukisu_branch}` @ `{args.sukisu_commit[:8]}`) | [shirkneko/SukiSU]({sukisu_web}) · [发布说明 {sukisu_release_tag}]({sukisu_release_url}) · [提交 `{args.sukisu_commit[:8]}`]({sukisu_commit_url}) |",
        f"| **SUSFS** | `{args.susfs_version}` (`{args.susfs_branch}` @ `{args.susfs_commit[:8]}`) | [simonpunk/susfs4ksu]({susfs_branch_url}) · [提交 `{args.susfs_commit[:8]}`]({susfs_commit_url}) |",
        f"| **KPM 修补工具** | {kpm_ver_cell} | [shirkneko/SukiSU_KernelPatch_patch]({kpm_release_url}) |",
        f"| **AnyKernel3** | {ak3_ver_cell}（通用卡刷打包模板） | [WildKernels/AnyKernel3]({ak3_link}) |",
    ]
    if any(d.get("status") == "ok" for d in repacked_devices):
        table_lines.append(
            f"| **payload-dumper-rust** | {pdr_ver_cell}（远程提取官方原版 `boot.img`） | [rhythmcache/payload-dumper-rust]({pdr_releases_url}) |"
        )

    header = f"## {args.profile_title or args.kernel_profile} — `{args.kernel_release_str}`"
    if args.profile_summary:
        header += f"\n\n> 适用范围：{args.profile_summary}"

    sections = [
        header,
        "",
        "### 本次更新内容",
        "",
        *changelog_lines,
        "",
        *device_section_lines,
        "### 本次编译集成特性",
        "",
        *feature_lines,
        "",
        "### 核心组件与工具版本",
        "",
        *table_lines,
        "",
        "> 请直接在下方 **Assets** 中下载对应刷机包；如需核对文件完整性，请下载附件中的 `SHA256SUMS.txt`。",
        "",
    ]
    return "\n".join(sections)


def main() -> int:
    parser = argparse.ArgumentParser(description="生成 GKI Profile GitHub Release 发布说明")
    parser.add_argument("--kernel-profile", required=True)
    parser.add_argument("--profile-title", default="")
    parser.add_argument("--profile-summary", default="")
    parser.add_argument("--kernel-release-str", required=True)
    parser.add_argument("--manifest-branch", required=True)
    parser.add_argument("--kernel-commit", default="")
    parser.add_argument("--prev-kernel-commit", default="")
    parser.add_argument("--sukisu-repo", default="https://git.nya.shirkneko.top:20003/shirkneko/SukiSU.git")
    parser.add_argument("--sukisu-branch", default="builtin")
    parser.add_argument("--sukisu-version-tag", required=True)
    parser.add_argument("--prev-sukisu-version-tag", default="")
    parser.add_argument("--sukisu-commit", required=True)
    parser.add_argument("--prev-sukisu-commit", default="")
    parser.add_argument("--ksu-version", required=True)
    parser.add_argument("--sukisu-manager-apk", default="")
    parser.add_argument("--sukisu-dir", default="")
    parser.add_argument("--susfs-branch", required=True)
    parser.add_argument("--susfs-version", required=True)
    parser.add_argument("--prev-susfs-version", default="")
    parser.add_argument("--susfs-commit", required=True)
    parser.add_argument("--prev-susfs-commit", default="")
    parser.add_argument("--susfs-dir", default="")
    parser.add_argument("--enable-kpm", default="true")
    parser.add_argument("--kpm-release", default="kpm-ci")
    parser.add_argument("--kpimg-version", default="")
    parser.add_argument("--ak3-commit", default="")
    parser.add_argument("--pdr-version", default="")
    parser.add_argument("--repacked-devices-json", default="")
    parser.add_argument("--output", default="", help="输出 Markdown 文件路径（留空打印到标准输出）")
    args = parser.parse_args()

    notes = generate_notes(args)
    if args.output:
        Path(args.output).write_text(notes, encoding="utf-8")
        print(f"[+] 已生成发布说明: {args.output}")
    else:
        print(notes)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
