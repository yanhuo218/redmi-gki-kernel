#!/usr/bin/env python3
"""Adapt the two show_smaps_rollup() hunks in 50_add_susfs_in_gki-android16-6.12.patch
for Android 16 6.12.69 (common-android16-6.12-2026-03).

Upstream susfs4ksu's gki-android16-6.12 patch targets newer 6.12 sublevels where
show_smaps_rollup() was refactored to `smap_gather_stats(priv, vma, &mss)`.
On 6.12.69, show_smaps_rollup() still uses the `do { smap_gather_stats(vma, &mss, 0); ... }
for_each_vma(vmi, vma);` loop, causing hunks #5 and #6 of fs/proc/task_mmu.c to fail.

Mode 1 (`strip-patch <patch_file>`):
  If `<kernel_tree>/fs/proc/task_mmu.c` uses the 6.12.69 `smap_gather_stats(vma, &mss, 0)`
  shape, remove only the two incompatible show_smaps_rollup() hunks from the patch copy so
  `patch -p1` succeeds with zero rejects.

Mode 2 (`apply-rollup <kernel_tree>`):
  Idempotently inject the CONFIG_KSU_SUSFS_SUS_MAP bypass checks into 6.12.69's
  show_smaps_rollup() (covering both the main loop and the contended-lock resume paths).
"""
import pathlib
import re
import sys


def is_legacy_6_12_69_rollup(task_mmu_text: str) -> bool:
    return "smap_gather_stats(vma, &mss, 0);" in task_mmu_text


def strip_incompatible_hunks(patch_path: pathlib.Path, tree: pathlib.Path) -> None:
    task_mmu = tree / "fs/proc/task_mmu.c"
    if not task_mmu.exists():
        print("  task_mmu.c: not found, skipping strip")
        return
    if not is_legacy_6_12_69_rollup(task_mmu.read_text(errors="replace")):
        print("  task_mmu.c: newer show_smaps_rollup() detected, keeping upstream patch intact")
        return

    lines = patch_path.read_text(errors="replace").splitlines(keepends=True)
    out = []
    in_task_mmu = False
    skip_hunk = False
    stripped = 0

    for line in lines:
        if line.startswith("diff --git "):
            in_task_mmu = "a/fs/proc/task_mmu.c" in line
            skip_hunk = False
            out.append(line)
            continue
        if in_task_mmu and line.startswith("@@ "):
            if "show_smaps_rollup(" in line:
                skip_hunk = True
                stripped += 1
                continue
            skip_hunk = False
        if not skip_hunk:
            out.append(line)

    patch_path.write_text("".join(out))
    print(f"  task_mmu.c: stripped {stripped} incompatible show_smaps_rollup() hunk(s) for 6.12.69")


def apply_rollup_guard(tree: pathlib.Path) -> None:
    task_mmu = tree / "fs/proc/task_mmu.c"
    src = task_mmu.read_text(encoding="utf-8")

    if not is_legacy_6_12_69_rollup(src):
        print("  task_mmu.c: newer show_smaps_rollup() already patched upstream")
        return

    if "/* SUSFS_6_12_69_ROLLUP_GUARD */" in src:
        print("  task_mmu.c: 6.12.69 show_smaps_rollup() SUS_MAP guard already applied")
        return

    # 1. Guard main loop entry in show_smaps_rollup()
    target_main = (
        "\tvma_start = vma->vm_start;\n"
        "\tdo {\n"
        "\t\tsmap_gather_stats(vma, &mss, 0);\n"
        "\t\tlast_vma_end = vma->vm_end;\n"
    )
    replacement_main = (
        "\tvma_start = vma->vm_start;\n"
        "\tdo {\n"
        "#ifdef CONFIG_KSU_SUSFS_SUS_MAP /* SUSFS_6_12_69_ROLLUP_GUARD */\n"
        "\t\tif (vma->vm_file && SUSFS_IS_INODE_SUS_MAP(file_inode(vma->vm_file)))\n"
        "\t\t\tgoto bypass_orig_flow;\n"
        "#endif // #ifdef CONFIG_KSU_SUSFS_SUS_MAP\n"
        "\t\tsmap_gather_stats(vma, &mss, 0);\n"
        "#ifdef CONFIG_KSU_SUSFS_SUS_MAP\n"
        "bypass_orig_flow:\n"
        "#endif // #ifdef CONFIG_KSU_SUSFS_SUS_MAP\n"
        "\t\tlast_vma_end = vma->vm_end;\n"
    )
    if target_main not in src:
        sys.exit("ERROR: task_mmu.c: expected show_smaps_rollup() main loop block not found")
    src = src.replace(target_main, replacement_main, 1)

    # 2. Guard contended-lock resume paths (Case 1/2 and Case 4)
    target_contended = (
        "\t\t\t/* Case 1 and 2 above */\n"
        "\t\t\tif (vma->vm_start >= last_vma_end) {\n"
        "\t\t\t\tsmap_gather_stats(vma, &mss, 0);\n"
        "\t\t\t\tlast_vma_end = vma->vm_end;\n"
        "\t\t\t\tcontinue;\n"
        "\t\t\t}\n"
        "\n"
        "\t\t\t/* Case 4 above */\n"
        "\t\t\tif (vma->vm_end > last_vma_end) {\n"
        "\t\t\t\tsmap_gather_stats(vma, &mss, last_vma_end);\n"
        "\t\t\t\tlast_vma_end = vma->vm_end;\n"
        "\t\t\t}\n"
    )
    replacement_contended = (
        "\t\t\t/* Case 1 and 2 above */\n"
        "\t\t\tif (vma->vm_start >= last_vma_end) {\n"
        "#ifdef CONFIG_KSU_SUSFS_SUS_MAP\n"
        "\t\t\t\tif (vma->vm_file && SUSFS_IS_INODE_SUS_MAP(file_inode(vma->vm_file))) {\n"
        "\t\t\t\t\tlast_vma_end = vma->vm_end;\n"
        "\t\t\t\t\tcontinue;\n"
        "\t\t\t\t}\n"
        "#endif // #ifdef CONFIG_KSU_SUSFS_SUS_MAP\n"
        "\t\t\t\tsmap_gather_stats(vma, &mss, 0);\n"
        "\t\t\t\tlast_vma_end = vma->vm_end;\n"
        "\t\t\t\tcontinue;\n"
        "\t\t\t}\n"
        "\n"
        "\t\t\t/* Case 4 above */\n"
        "\t\t\tif (vma->vm_end > last_vma_end) {\n"
        "#ifdef CONFIG_KSU_SUSFS_SUS_MAP\n"
        "\t\t\t\tif (vma->vm_file && SUSFS_IS_INODE_SUS_MAP(file_inode(vma->vm_file))) {\n"
        "\t\t\t\t\tlast_vma_end = vma->vm_end;\n"
        "\t\t\t\t\tcontinue;\n"
        "\t\t\t\t}\n"
        "#endif // #ifdef CONFIG_KSU_SUSFS_SUS_MAP\n"
        "\t\t\t\tsmap_gather_stats(vma, &mss, last_vma_end);\n"
        "\t\t\t\tlast_vma_end = vma->vm_end;\n"
        "\t\t\t}\n"
    )
    if target_contended not in src:
        sys.exit("ERROR: task_mmu.c: expected show_smaps_rollup() contended block not found")
    src = src.replace(target_contended, replacement_contended, 1)

    task_mmu.write_text(src, encoding="utf-8")
    print("  task_mmu.c: applied 6.12.69 show_smaps_rollup() SUS_MAP guard")


def main() -> None:
    if len(sys.argv) < 3:
        sys.exit("usage: susfs_fix_task_mmu_6_12.py <strip-patch|apply-rollup> <path> [tree]")
    mode = sys.argv[1]
    if mode == "strip-patch":
        if len(sys.argv) != 4:
            sys.exit("usage: susfs_fix_task_mmu_6_12.py strip-patch <patch> <kernel_common>")
        strip_incompatible_hunks(pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]))
    elif mode == "apply-rollup":
        apply_rollup_guard(pathlib.Path(sys.argv[2]))
    else:
        sys.exit(f"unknown mode: {mode}")


if __name__ == "__main__":
    main()
