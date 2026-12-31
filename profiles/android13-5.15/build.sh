#!/usr/bin/env bash
# 使用 Kleaf (Bazel) 编译并校验 Android 13 5.15 GKI 内核
set -euo pipefail

KERNEL_ROOT="${KERNEL_ROOT:?必须指定 KERNEL_ROOT}"
ENABLE_KPM="${ENABLE_KPM:-true}"

cd "$KERNEL_ROOT"
tools/bazel build \
  --config=fast \
  --notrim \
  --nokmi_symbol_list_strict_mode \
  //common:kernel_aarch64

IMG="$KERNEL_ROOT/bazel-bin/common/kernel_aarch64/Image"
ls -lh "$IMG"

CFG=""
for candidate in \
  "$KERNEL_ROOT/bazel-bin/common/kernel_aarch64_config/out_dir/.config" \
  "$KERNEL_ROOT/bazel-bin/common/kernel_aarch64/.config" \
  "$KERNEL_ROOT/bazel-bin/common/kernel_aarch64/kernel_aarch64_dot_config"; do
  if [ -f "$candidate" ]; then CFG="$candidate"; break; fi
done
if [ -z "$CFG" ]; then
  CFG=$(find "$KERNEL_ROOT/bazel-bin/common" -maxdepth 4 \( -name '*dot_config' -o -name '.config' \) -type f | head -n 1 || true)
fi

if [ -n "$CFG" ]; then
  echo "[+] 校验 .config: $CFG"
  grep -q '^CONFIG_KSU=y$' "$CFG"
  grep -q '^CONFIG_KSU_SUSFS=y$' "$CFG"
  grep -q '^CONFIG_KSU_SUSFS_INLINE_HOOK=y$' "$CFG"
  grep -q '^CONFIG_ARM64_4K_PAGES=y$' "$CFG"
  if [ "$ENABLE_KPM" = "true" ]; then
    grep -q '^CONFIG_KPM=y$' "$CFG"
    grep -q '^CONFIG_KALLSYMS_ALL=y$' "$CFG"
  fi
else
  echo "[!] 未在 bazel-bin 中定位到 .config，转为直接校验 Image 符号"
fi

SUSFS_CNT=$(grep -ac susfs "$IMG" || true)
echo "[+] Image 中检测到 susfs 字符串数: $SUSFS_CNT"
[ "$SUSFS_CNT" -gt 0 ] || { echo "错误：Image 中未检测到 SUSFS！" >&2; exit 1; }
strings "$IMG" | grep -m1 "^Linux version 5\.15\." || true
