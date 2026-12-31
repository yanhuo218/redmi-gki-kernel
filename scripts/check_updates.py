#!/usr/bin/env python3
"""多机型 SukiSU Nova / SUSFS 上游版本检测、基线回写与 README 导航表生成工具。"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional, Tuple


USER_AGENT = "redmi-gki-kernel-auto-updater/2.0"
ENV_LINE_RE = re.compile(r'^([A-Z0-9_]+)="(.*)"\s*$')
TABLE_START = "<!-- DEVICE_TABLE_START -->"
TABLE_END = "<!-- DEVICE_TABLE_END -->"


def http_request(
    url: str,
    retries: int = 3,
    timeout: int = 15,
    method: str = "GET",
) -> Tuple[bytes, Dict[str, str]]:
    last_err: Optional[Exception] = None
    for attempt in range(1, retries + 1):
        req = urllib.request.Request(
            url,
            method=method,
            headers={"User-Agent": USER_AGENT, "Accept": "application/json, */*"},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                headers = {k.lower(): v for k, v in resp.headers.items()}
                return resp.read(), headers
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as exc:
            last_err = exc
            if attempt < retries:
                time.sleep(2 * attempt)
    raise RuntimeError(f"请求失败 ({url}): {last_err}")


def fetch_json(url: str, retries: int = 3, timeout: int = 15) -> Tuple[object, Dict[str, str]]:
    body, headers = http_request(url, retries=retries, timeout=timeout)
    return json.loads(body.decode("utf-8")), headers


def parse_env_file(path: Path) -> Dict[str, str]:
    values: Dict[str, str] = {}
    if not path.exists():
        return values
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        m = ENV_LINE_RE.match(stripped)
        if m:
            values[m.group(1)] = m.group(2)
    return values


def update_env_file(path: Path, updates: Dict[str, str]) -> bool:
    original = path.read_text(encoding="utf-8")
    lines = original.splitlines()
    seen = set()
    new_lines = []

    for line in lines:
        m = ENV_LINE_RE.match(line.strip())
        if m and m.group(1) in updates and updates[m.group(1)] != "":
            key = m.group(1)
            val = updates[key].replace('"', '\\"')
            new_lines.append(f'{key}="{val}"')
            seen.add(key)
        else:
            new_lines.append(line)

    for key, val in updates.items():
        if key not in seen and val != "":
            escaped = val.replace('"', '\\"')
            new_lines.append(f'{key}="{escaped}"')

    updated = "\n".join(new_lines) + "\n"
    if updated == original:
        return False
    path.write_text(updated, encoding="utf-8")
    return True


def discover_devices(repo_root: Path, filter_spec: str = "all") -> List[str]:
    devices_dir = repo_root / "devices"
    available = sorted(
        p.name for p in devices_dir.iterdir()
        if p.is_dir() and (p / "device.env").is_file()
    )
    if not available:
        raise RuntimeError(f"未在 {devices_dir} 下找到任何有效的 device.env")

    spec = (filter_spec or "all").strip()
    if not spec or spec.lower() == "all":
        return available

    requested = [item.strip() for item in spec.split(",") if item.strip()]
    unknown = [d for d in requested if d not in available]
    if unknown:
        raise RuntimeError(f"未知机型代号: {', '.join(unknown)}（可用: {', '.join(available)}）")
    # 保持顺序去重
    return list(dict.fromkeys(requested))


def derive_gitea_api_base(repo_url: str) -> str:
    parsed = urllib.parse.urlparse(repo_url)
    repo_path = parsed.path.strip("/")
    if repo_path.endswith(".git"):
        repo_path = repo_path[:-4]
    return f"{parsed.scheme}://{parsed.netloc}/api/v1/repos/{repo_path}"


def fetch_sukisu_latest(repo_url: str, branch: str, fallback_version: str = "35207") -> Dict[str, str]:
    api_base = derive_gitea_api_base(repo_url)

    release_data, _ = fetch_json(f"{api_base}/releases/latest")
    if not isinstance(release_data, dict):
        raise RuntimeError("SukiSU releases/latest 返回格式异常")
    raw_tag = str(release_data.get("tag_name", "")).strip()
    version_tag = raw_tag.lstrip("v") if raw_tag else ""
    published_at = str(release_data.get("published_at", "")).strip()

    manager_apk = ""
    assets = release_data.get("assets") or []
    if isinstance(assets, list):
        for asset in assets:
            name = str(asset.get("name", ""))
            if name.endswith(".apk") and "SukiSU" in name:
                manager_apk = name
                break
        if not manager_apk:
            for asset in assets:
                name = str(asset.get("name", ""))
                if name.endswith(".apk"):
                    manager_apk = name
                    break

    branch_quoted = urllib.parse.quote(branch, safe="")
    branch_data, _ = fetch_json(f"{api_base}/branches/{branch_quoted}")
    if not isinstance(branch_data, dict) or not isinstance(branch_data.get("commit"), dict):
        raise RuntimeError(f"SukiSU branches/{branch} 返回格式异常")
    commit_info = branch_data["commit"]
    commit_sha = str(commit_info.get("id", "")).strip()
    commit_date = str(commit_info.get("timestamp", "")).strip()
    commit_msg = str(commit_info.get("message", "")).splitlines()[0].strip() if commit_info.get("message") else ""

    if not re.fullmatch(r"[0-9a-f]{40}", commit_sha):
        raise RuntimeError(f"无法解析有效的 SukiSU commit SHA: {commit_sha!r}")

    ksu_version = fallback_version
    try:
        _, headers = http_request(f"{api_base}/commits?sha=main&limit=1", retries=2, timeout=10)
        total_count = headers.get("x-total-count", "").strip()
        if total_count.isdigit():
            ksu_version = str(30000 + int(total_count) + 996)
    except Exception as exc:
        print(f"[!] 获取 main 提交总数失败，回退使用 {fallback_version}: {exc}", file=sys.stderr)

    return {
        "sukisu_version_tag": version_tag,
        "sukisu_release_tag": raw_tag,
        "sukisu_published_at": published_at,
        "sukisu_manager_apk": manager_apk,
        "sukisu_commit": commit_sha,
        "sukisu_commit_short": commit_sha[:8],
        "sukisu_commit_date": commit_date,
        "sukisu_commit_msg": commit_msg,
        "sukisu_version": ksu_version,
    }


def fetch_susfs_latest(branch: str, fallback_version: str = "v2.4.0") -> Dict[str, str]:
    branch_quoted = urllib.parse.quote(branch, safe="")
    api_url = f"https://gitlab.com/api/v4/projects/simonpunk%2Fsusfs4ksu/repository/branches/{branch_quoted}"
    branch_data, _ = fetch_json(api_url)
    if not isinstance(branch_data, dict) or not isinstance(branch_data.get("commit"), dict):
        raise RuntimeError(f"susfs4ksu 分支 {branch} 返回格式异常")
    commit_info = branch_data["commit"]
    commit_sha = str(commit_info.get("id", "")).strip()
    commit_date = str(commit_info.get("committed_date", "")).strip()
    commit_title = str(commit_info.get("title", "")).strip()

    if not re.fullmatch(r"[0-9a-f]{40}", commit_sha):
        raise RuntimeError(f"无法解析有效的 SUSFS commit SHA: {commit_sha!r}")

    susfs_version = fallback_version
    raw_h_url = f"https://gitlab.com/simonpunk/susfs4ksu/-/raw/{commit_sha}/kernel_patches/include/linux/susfs.h"
    try:
        body, _ = http_request(raw_h_url, retries=2, timeout=10)
        text = body.decode("utf-8", errors="replace")
        m = re.search(r'#define\s+SUSFS_VERSION\s+"([^"]+)"', text)
        if m:
            susfs_version = m.group(1).strip()
    except Exception as exc:
        print(f"[!] 读取 susfs.h 版本失败，沿用 {fallback_version}: {exc}", file=sys.stderr)

    return {
        "susfs_commit": commit_sha,
        "susfs_commit_short": commit_sha[:8],
        "susfs_commit_date": commit_date,
        "susfs_commit_title": commit_title,
        "susfs_version": susfs_version,
    }


def write_github_output(path: Path, data: Dict[str, str]) -> None:
    with path.open("a", encoding="utf-8") as fh:
        for key, value in data.items():
            text = str(value)
            if "\n" in text:
                delim = "EOF_CHECK_UPDATES_MULTILINE"
                fh.write(f"{key}<<{delim}\n{text}\n{delim}\n")
            else:
                fh.write(f"{key}={text.replace(chr(13), ' ')}\n")


def evaluate_device(
    codename: str,
    dev: Dict[str, str],
    sukisu: Dict[str, str],
    susfs: Dict[str, str],
    include_susfs: bool,
    trigger_mode: str,
) -> Dict[str, object]:
    cur_sukisu_commit = dev.get("SUKISU_COMMIT", "")
    cur_sukisu_tag = dev.get("SUKISU_VERSION_TAG", "")
    cur_sukisu_apk = dev.get("SUKISU_MANAGER_APK", "")
    cur_susfs_commit = dev.get("SUSFS_COMMIT", "")
    cur_susfs_ver = dev.get("SUSFS_VERSION", "v2.4.0")

    target_sukisu_tag = sukisu["sukisu_version_tag"] or cur_sukisu_tag
    target_sukisu_apk = sukisu["sukisu_manager_apk"] or cur_sukisu_apk

    sukisu_tag_changed = bool(target_sukisu_tag and target_sukisu_tag != cur_sukisu_tag)
    sukisu_commit_changed = bool(sukisu["sukisu_commit"] and sukisu["sukisu_commit"] != cur_sukisu_commit)
    susfs_changed = bool(
        include_susfs
        and (
            (susfs["susfs_commit"] and susfs["susfs_commit"] != cur_susfs_commit)
            or (susfs["susfs_version"] and susfs["susfs_version"] != cur_susfs_ver)
        )
    )

    sukisu_changed = sukisu_tag_changed if trigger_mode == "release-only" else (sukisu_tag_changed or sukisu_commit_changed)
    has_update = sukisu_changed or susfs_changed

    reasons: List[str] = []
    if sukisu_tag_changed:
        reasons.append(f"SukiSU v{cur_sukisu_tag} -> v{target_sukisu_tag}")
    if sukisu_commit_changed and (trigger_mode != "release-only" or sukisu_tag_changed):
        reasons.append(f"SukiSU {cur_sukisu_commit[:8]} -> {sukisu['sukisu_commit_short']}")
    if susfs_changed:
        if susfs["susfs_version"] != cur_susfs_ver:
            reasons.append(f"SUSFS {cur_susfs_ver} -> {susfs['susfs_version']} ({susfs['susfs_commit_short']})")
        else:
            reasons.append(f"SUSFS {cur_susfs_commit[:8]} -> {susfs['susfs_commit_short']}")

    return {
        "device": codename,
        "device_name": dev.get("DEVICE_NAME", codename),
        "kernel_profile": dev.get("KERNEL_PROFILE", ""),
        "has_update": has_update,
        "sukisu_changed": sukisu_changed,
        "susfs_changed": susfs_changed,
        "update_summary": "; ".join(reasons) if reasons else "已是最新",
        "current_sukisu_version_tag": cur_sukisu_tag,
        "current_sukisu_commit": cur_sukisu_commit,
        "current_susfs_version": cur_susfs_ver,
        "current_susfs_commit": cur_susfs_commit,
        "sukisu_version_tag": target_sukisu_tag,
        "sukisu_commit": sukisu["sukisu_commit"],
        "sukisu_version": sukisu["sukisu_version"],
        "sukisu_manager_apk": target_sukisu_apk,
        "susfs_version": susfs["susfs_version"],
        "susfs_commit": susfs["susfs_commit"],
    }


def render_device_table_markdown(repo_root: Path) -> str:
    devices = discover_devices(repo_root, "all")
    rows = [
        "| 机型 | 代号 | GKI 内核基线 | ROM 基线 | SukiSU Nova | SUSFS | 最新下载 |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for code in devices:
        dev = parse_env_file(repo_root / "devices" / code / "device.env")
        name = dev.get("DEVICE_NAME", code)
        mm = dev.get("KERNEL_MAJOR_MINOR", "")
        sub = dev.get("KERNEL_SUBLEVEL_HINT", "")
        atag = dev.get("KERNEL_ANDROID_TAG", "")
        kernel_disp = f"`{mm}.{sub}-{atag}`" if sub else f"`{mm}-{atag}`"
        rom = f"`{dev.get('ROM_TAG', '-')}`"
        sukisu_tag = dev.get("SUKISU_VERSION_TAG", "-")
        sukisu_sha = dev.get("SUKISU_COMMIT", "")[:8]
        sukisu_disp = f"`v{sukisu_tag}` (`{sukisu_sha}`)" if sukisu_sha else f"`v{sukisu_tag}`"
        susfs_ver = dev.get("SUSFS_VERSION", "-")
        susfs_sha = dev.get("SUSFS_COMMIT", "")[:8]
        susfs_disp = f"`{susfs_ver}` (`{susfs_sha}`)" if susfs_sha else f"`{susfs_ver}`"
        rel_tag = dev.get("LATEST_RELEASE_TAG", "")
        rel_url = dev.get("LATEST_RELEASE_URL", "")
        if rel_tag and rel_url:
            dl_disp = f"[`{rel_tag}`]({rel_url})"
        else:
            dl_disp = "[Releases](https://github.com/yanhuo218/redmi-gki-kernel/releases)"
        rows.append(f"| **{name}** | `{code}` | {kernel_disp} | {rom} | {sukisu_disp} | {susfs_disp} | {dl_disp} |")
    return "\n".join(rows)


def update_readme_table(repo_root: Path) -> bool:
    readme_path = repo_root / "README.md"
    if not readme_path.exists():
        return False
    content = readme_path.read_text(encoding="utf-8")
    if TABLE_START not in content or TABLE_END not in content:
        return False
    table = render_device_table_markdown(repo_root)
    pattern = re.compile(
        rf"{re.escape(TABLE_START)}.*?{re.escape(TABLE_END)}",
        flags=re.DOTALL,
    )
    replacement = f"{TABLE_START}\n{table}\n{TABLE_END}"
    new_content = pattern.sub(replacement, content, count=1)
    if new_content == content:
        return False
    readme_path.write_text(new_content, encoding="utf-8")
    return True


def cmd_resolve_devices(args: argparse.Namespace) -> int:
    repo_root = Path(args.repo_root)
    devices = discover_devices(repo_root, args.devices)
    matrix_json = json.dumps(devices, ensure_ascii=False)
    if args.github_output:
        write_github_output(Path(args.github_output), {
            "matrix_json": matrix_json,
            "device_count": str(len(devices)),
        })
    print(matrix_json)
    return 0


def cmd_check_one(args: argparse.Namespace) -> int:
    repo_root = Path(args.repo_root)
    common = parse_env_file(repo_root / "config" / "common.env")
    dev_path = repo_root / "devices" / args.device / "device.env"
    dev = parse_env_file(dev_path)

    sukisu = fetch_sukisu_latest(
        common.get("SUKISU_REPO", "https://git.nya.shirkneko.top:20003/shirkneko/SukiSU.git"),
        common.get("SUKISU_BRANCH", "builtin"),
        dev.get("SUKISU_FALLBACK_VERSION", "35207"),
    )
    if args.include_susfs and dev.get("SUSFS_BRANCH"):
        susfs = fetch_susfs_latest(dev["SUSFS_BRANCH"], dev.get("SUSFS_VERSION", "v2.4.0"))
    else:
        susfs = {
            "susfs_commit": dev.get("SUSFS_COMMIT", ""),
            "susfs_commit_short": dev.get("SUSFS_COMMIT", "")[:8],
            "susfs_version": dev.get("SUSFS_VERSION", "v2.4.0"),
        }
    res = evaluate_device(args.device, dev, sukisu, susfs, args.include_susfs, args.trigger_mode)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def cmd_check_all(args: argparse.Namespace) -> int:
    repo_root = Path(args.repo_root)
    common = parse_env_file(repo_root / "config" / "common.env")
    devices = discover_devices(repo_root, args.devices)

    sukisu = fetch_sukisu_latest(
        common.get("SUKISU_REPO", "https://git.nya.shirkneko.top:20003/shirkneko/SukiSU.git"),
        common.get("SUKISU_BRANCH", "builtin"),
    )

    susfs_cache: Dict[str, Dict[str, str]] = {}
    results: List[Dict[str, object]] = []
    for code in devices:
        dev = parse_env_file(repo_root / "devices" / code / "device.env")
        branch = dev.get("SUSFS_BRANCH", "")
        if args.include_susfs and branch:
            if branch not in susfs_cache:
                susfs_cache[branch] = fetch_susfs_latest(branch, dev.get("SUSFS_VERSION", "v2.4.0"))
            susfs = susfs_cache[branch]
        else:
            susfs = {
                "susfs_commit": dev.get("SUSFS_COMMIT", ""),
                "susfs_commit_short": dev.get("SUSFS_COMMIT", "")[:8],
                "susfs_version": dev.get("SUSFS_VERSION", "v2.4.0"),
            }
        results.append(evaluate_device(code, dev, sukisu, susfs, args.include_susfs, args.trigger_mode))

    updated_items = [r for r in results if r["has_update"]]
    has_update = len(updated_items) > 0
    selected_items = results if args.force_build else updated_items
    should_build = len(selected_items) > 0

    matrix_entries = [
        {
            "device": str(r["device"]),
            "device_name": str(r["device_name"]),
            "sukisu_commit": str(r["sukisu_commit"]),
            "sukisu_version_tag": str(r["sukisu_version_tag"]),
            "sukisu_version": str(r["sukisu_version"]),
            "sukisu_manager_apk": str(r["sukisu_manager_apk"]),
            "susfs_commit": str(r["susfs_commit"]),
            "susfs_version": str(r["susfs_version"]),
            "update_summary": str(r["update_summary"]),
        }
        for r in selected_items
    ]
    # 避免 GitHub Actions 在跳过 job 时解析空矩阵报错
    matrix_json = json.dumps(matrix_entries if matrix_entries else [{"device": "none"}], ensure_ascii=False)

    summary_parts = [f"{r['device']}: {r['update_summary']}" for r in updated_items]
    update_summary = " | ".join(summary_parts) if summary_parts else "所有机型均已是最新版本，无需更新"

    md_lines = [
        "### 多机型上游版本检测报告",
        "",
        f"- **上游 SukiSU Nova**：`v{sukisu['sukisu_version_tag']}` (`{sukisu['sukisu_commit_short']}`, `KSU_VERSION={sukisu['sukisu_version']}`)",
        f"- **是否检测到更新**：`{'true' if has_update else 'false'}` | **本次计划编译机型**：`{', '.join(str(r['device']) for r in selected_items) if selected_items else '无'}`",
        "",
        "| 机型 | 代号 | 基线 SukiSU | 基线 SUSFS | 上游 SUSFS | 判定 |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for r in results:
        status_txt = f"需更新 ({r['update_summary']})" if r["has_update"] else ("强制重编" if args.force_build else "已是最新")
        md_lines.append(
            f"| {r['device_name']} | `{r['device']}` | `v{r['current_sukisu_version_tag']}` (`{str(r['current_sukisu_commit'])[:8]}`) | "
            f"`{r['current_susfs_version']}` (`{str(r['current_susfs_commit'])[:8]}`) | "
            f"`{r['susfs_version']}` (`{str(r['susfs_commit'])[:8]}`) | {status_txt} |"
        )
    report_markdown = "\n".join(md_lines)

    out_payload = {
        "has_update": "true" if has_update else "false",
        "should_build": "true" if should_build else "false",
        "update_summary": update_summary,
        "target_devices": ",".join(str(r["device"]) for r in selected_items),
        "matrix_json": matrix_json,
        "report_markdown": report_markdown,
    }
    if args.github_output:
        write_github_output(Path(args.github_output), out_payload)

    if args.format == "json":
        print(json.dumps({"summary": out_payload, "devices": results}, ensure_ascii=False, indent=2))
    else:
        print(report_markdown)
    print(f"[check_updates] has_update={out_payload['has_update']} should_build={out_payload['should_build']} | {update_summary}", file=sys.stderr)
    return 0


def cmd_apply_results(args: argparse.Namespace) -> int:
    repo_root = Path(args.repo_root)
    results_dir = Path(args.results_dir)
    result_files = sorted(results_dir.rglob("result-*.json")) if results_dir.exists() else []

    updated_devices: List[str] = []
    release_links: List[str] = []
    summary_parts: List[str] = []

    for rf in result_files:
        data = json.loads(rf.read_text(encoding="utf-8"))
        code = str(data.get("device", "")).strip()
        if not code:
            continue
        dev_env = repo_root / "devices" / code / "device.env"
        if not dev_env.exists():
            continue
        updates = {
            "SUKISU_COMMIT": str(data.get("sukisu_commit", "")),
            "SUKISU_VERSION_TAG": str(data.get("sukisu_version_tag", "")),
            "SUKISU_FALLBACK_VERSION": str(data.get("sukisu_version", "")),
            "SUKISU_MANAGER_APK": str(data.get("sukisu_manager_apk", "")),
            "SUSFS_COMMIT": str(data.get("susfs_commit", "")),
            "SUSFS_VERSION": str(data.get("susfs_version", "")),
            "KERNEL_SUBLEVEL_HINT": str(data.get("kernel_sublevel", "")),
            "LATEST_RELEASE_TAG": str(data.get("release_tag", "")),
            "LATEST_RELEASE_URL": str(data.get("release_url", "")),
        }
        changed = update_env_file(dev_env, updates)
        updated_devices.append(code)
        rel_tag = updates["LATEST_RELEASE_TAG"]
        rel_url = updates["LATEST_RELEASE_URL"]
        if rel_tag and rel_url:
            release_links.append(f"- **{code}**：[{rel_tag}]({rel_url})")
        summary_parts.append(
            f"{code} (SukiSU v{updates['SUKISU_VERSION_TAG']}/{updates['SUKISU_COMMIT'][:8]}, SUSFS {updates['SUSFS_VERSION']}/{updates['SUSFS_COMMIT'][:8]})"
        )
        print(f"[apply_results] {code}: {'已更新' if changed else '无字段变化'} -> {dev_env}")

    readme_changed = update_readme_table(repo_root)
    print(f"[apply_results] README.md 导航表: {'已刷新' if readme_changed else '无变化'}")

    out = {
        "succeeded_devices": ",".join(updated_devices),
        "succeeded_count": str(len(updated_devices)),
        "commit_summary": "; ".join(summary_parts) if summary_parts else "无更新",
        "release_links_md": "\n".join(release_links),
    }
    if args.github_output:
        write_github_output(Path(args.github_output), out)
    return 0


def cmd_render_readme(args: argparse.Namespace) -> int:
    repo_root = Path(args.repo_root)
    changed = update_readme_table(repo_root)
    print(f"[render_readme] {'已更新 README.md' if changed else 'README.md 无需变更'}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="多机型 SukiSU Nova / SUSFS 自动更新管理工具")
    parser.add_argument("--repo-root", default=".", help="仓库根目录")
    sub = parser.add_subparsers(dest="command", required=True)

    p_res = sub.add_parser("resolve-devices", help="解析机型列表为 JSON 数组")
    p_res.add_argument("--devices", default="all", help="all 或逗号分隔的机型代号")
    p_res.add_argument("--github-output", default="")
    p_res.set_defaults(func=cmd_resolve_devices)

    p_one = sub.add_parser("check-one", help="检索单个机型对应的最新上游版本")
    p_one.add_argument("--device", required=True)
    p_one.add_argument("--include-susfs", type=lambda s: s.lower() not in ("false", "0", "no"), default=True)
    p_one.add_argument("--trigger-mode", choices=["all", "release-only"], default="all")
    p_one.set_defaults(func=cmd_check_one)

    p_all = sub.add_parser("check-all", help="扫描所有机型并生成更新矩阵")
    p_all.add_argument("--devices", default="all")
    p_all.add_argument("--include-susfs", type=lambda s: s.lower() not in ("false", "0", "no"), default=True)
    p_all.add_argument("--trigger-mode", choices=["all", "release-only"], default="all")
    p_all.add_argument("--force-build", type=lambda s: s.lower() in ("true", "1", "yes"), default=False)
    p_all.add_argument("--github-output", default="")
    p_all.add_argument("--format", choices=["markdown", "json"], default="markdown")
    p_all.set_defaults(func=cmd_check_all)

    p_app = sub.add_parser("apply-results", help="汇总矩阵编译成功结果，回写 device.env 与 README 表格")
    p_app.add_argument("--results-dir", required=True)
    p_app.add_argument("--github-output", default="")
    p_app.set_defaults(func=cmd_apply_results)

    p_rdm = sub.add_parser("render-readme", help="根据 devices/*/device.env 重新渲染 README 导航表")
    p_rdm.set_defaults(func=cmd_render_readme)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
