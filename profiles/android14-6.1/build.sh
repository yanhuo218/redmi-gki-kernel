#!/usr/bin/env bash
# 使用 Kleaf (Bazel) 编译并校验 Android 14 6.1 GKI 内核
set -euo pipefail

KERNEL_ROOT="${KERNEL_ROOT:?必须指定 KERNEL_ROOT}"
ENABLE_KPM="${ENABLE_KPM:-true}"

cd "$KERNEL_ROOT"
tools/bazel build \
  --config=fast \
  --defconfig_fragment=//common:wild_defconfig.fragment \
  //common:kernel_aarch64

IMG="$KERNEL_ROOT/bazel-bin/common/kernel_aarch64/Image"
CFG="$KERNEL_ROOT/bazel-bin/common/kernel_aarch64_config/out_dir/.config"
ls -lh "$IMG"

echo "[+] 校验 .config: $CFG"
grep -q '^CONFIG_KSU=y$' "$CFG"
grep -q '^CONFIG_KSU_SUSFS=y$' "$CFG"
grep -q '^CONFIG_KSU_SUSFS_INLINE_HOOK=y$' "$CFG"
grep -q '^CONFIG_ARM64_4K_PAGES=y$' "$CFG"
if [ "$ENABLE_KPM" = "true" ]; then
  grep -q '^CONFIG_KPM=y$' "$CFG"
  grep -q '^CONFIG_KALLSYMS_ALL=y$' "$CFG"
fi

SUSFS_CNT=$(grep -ac susfs "$IMG" || true)
echo "[+] Image 中检测到 susfs 字符串数: $SUSFS_CNT"
[ "$SUSFS_CNT" -gt 0 ] || { echo "错误：Image 中未检测到 SUSFS！" >&2; exit 1; }
strings "$IMG" | grep -m1 "^Linux version 6\.1\." || true
