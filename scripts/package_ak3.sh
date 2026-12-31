#!/usr/bin/env bash
# 将内核 Image 打包为 AnyKernel3 刷机包（支持按机型自动渲染 anykernel.sh.tpl，或使用 devices/<codename>/anykernel.sh 覆盖）
set -euo pipefail

REPO_ROOT="${REPO_ROOT:?必须指定 REPO_ROOT}"
AK3_SRC="${AK3_SRC:?必须指定 AK3_SRC}"
KERNEL_IMAGE="${1:?用法: package_ak3.sh <Image路径> <输出zip路径>}"
OUT_ZIP="${2:?用法: package_ak3.sh <Image路径> <输出zip路径>}"

DEVICE_NAME="${DEVICE_NAME:-Redmi GKI}"
DEVICE_CODENAME="${DEVICE_CODENAME:-generic}"
KERNEL_MAJOR_MINOR="${KERNEL_MAJOR_MINOR:-6.1}"
KERNEL_RELEASE_STR="${KERNEL_RELEASE_STR:-${KERNEL_MAJOR_MINOR}}"

WORK_DIR="$(mktemp -d)"
trap 'rm -rf "$WORK_DIR"' EXIT

cp -a "$AK3_SRC"/. "$WORK_DIR/"
rm -rf "$WORK_DIR/.git"

DEVICE_AK3="$REPO_ROOT/devices/${DEVICE_CODENAME}/anykernel.sh"
if [ -f "$DEVICE_AK3" ]; then
  cp "$DEVICE_AK3" "$WORK_DIR/anykernel.sh"
else
  sed \
    -e "s|__DEVICE_NAME__|${DEVICE_NAME}|g" \
    -e "s|__DEVICE_CODENAME__|${DEVICE_CODENAME}|g" \
    -e "s|__KERNEL_MAJOR_MINOR__|${KERNEL_MAJOR_MINOR}|g" \
    -e "s|__KERNEL_RELEASE_STR__|${KERNEL_RELEASE_STR}|g" \
    "$REPO_ROOT/anykernel/anykernel.sh.tpl" > "$WORK_DIR/anykernel.sh"
fi
chmod +x "$WORK_DIR/anykernel.sh"
cp "$KERNEL_IMAGE" "$WORK_DIR/Image"

mkdir -p "$(dirname "$OUT_ZIP")"
(cd "$WORK_DIR" && zip -r9 "$OUT_ZIP" . -x '*.git*' 'README.md' '*placeholder') >/dev/null
echo "[+] 已打包 AnyKernel3: $OUT_ZIP ($(du -h "$OUT_ZIP" | awk '{print $1}'))"
