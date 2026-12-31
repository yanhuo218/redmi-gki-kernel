#!/usr/bin/env bash
# 使用 kptools-linux + 独立 kpimg 修补内核镜像（规避 patch_linux 内置空 kpimg 导致开机黑屏的已知 bug）
set -euo pipefail

INPUT_IMAGE="${1:?用法: patch_kpm.sh <输入Image> <输出Image> [工具目录]}"
OUTPUT_IMAGE="${2:?用法: patch_kpm.sh <输入Image> <输出Image> [工具目录]}"
TOOLS_DIR="${3:-/tmp/kpm-tools}"
KPM_BASE_URL="${KPM_BASE_URL:-https://git.nya.shirkneko.top:20003/shirkneko/SukiSU_KernelPatch_patch/releases/download/kpm-ci}"
KPM_FALLBACK_URL="https://github.com/SukiSU-Nova/SukiSU_KernelPatch_patch/releases/download/0.14.0"

mkdir -p "$TOOLS_DIR"

download_kpm_asset() {
  local name="$1"
  local dest="$2"
  echo "[*] 下载 ${name} (${KPM_BASE_URL})..."
  if ! curl -fsSL --retry 3 --retry-delay 3 "${KPM_BASE_URL}/${name}" -o "$dest"; then
    echo "[!] 主源下载失败，回退至 GitHub 0.14.0..."
    curl -fsSL --retry 3 --retry-delay 3 "${KPM_FALLBACK_URL}/${name}" -o "$dest"
  fi
}

if [ ! -x "$TOOLS_DIR/kptools-linux" ]; then
  download_kpm_asset "kptools-linux" "$TOOLS_DIR/kptools-linux"
  chmod +x "$TOOLS_DIR/kptools-linux"
fi

if [ ! -s "$TOOLS_DIR/kpimg" ]; then
  download_kpm_asset "kpimg" "$TOOLS_DIR/kpimg"
fi

echo "[*] 检查 kpimg 元信息..."
"$TOOLS_DIR/kptools-linux" -l -k "$TOOLS_DIR/kpimg"

echo "[*] 执行 KPM 修补: kptools-linux -p -i $INPUT_IMAGE -k $TOOLS_DIR/kpimg -o $OUTPUT_IMAGE"
"$TOOLS_DIR/kptools-linux" -p -i "$INPUT_IMAGE" -k "$TOOLS_DIR/kpimg" -o "$OUTPUT_IMAGE"

echo "[*] 校验修补后的内核镜像..."
INFO="$("$TOOLS_DIR/kptools-linux" -l -i "$OUTPUT_IMAGE")"
echo "$INFO"

if ! echo "$INFO" | grep -q '^patched=true$'; then
  echo "错误：KPM 修补校验失败（patched!=true）！" >&2
  exit 1
fi
if echo "$INFO" | grep -q '^version=0x0$'; then
  echo "错误：检测到空 kpimg（version=0x0），中止打包以防开机黑屏！" >&2
  exit 1
fi

echo "[+] KPM 修补及校验通过！"
