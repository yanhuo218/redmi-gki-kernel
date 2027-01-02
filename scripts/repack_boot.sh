#!/usr/bin/env bash
# 通过 HTTP Range 从小米官方全量 OTA 包远程仅提取 boot.img，并自动重打包为可直接 fastboot 线刷的修复版 boot.img
set -euo pipefail

OTA_URL="${1:?用法: repack_boot.sh <官方OTA_URL> <内核Image> <输出目录> [工具目录]}"
KERNEL_IMAGE="${2:?必须指定替换用的内核 Image}"
OUT_DIR="${3:?必须指定输出目录}"
TOOLS_DIR="${4:-/tmp/kpm-tools}"
ROM_TAG="${ROM_TAG:-OS4.0.8.0.XPMCNXM}"
KPM_BASE_URL="${KPM_BASE_URL:-https://git.nya.shirkneko.top:20003/shirkneko/SukiSU_KernelPatch_patch/releases/download/kpm-ci}"
KPM_FALLBACK_URL="https://github.com/SukiSU-Nova/SukiSU_KernelPatch_patch/releases/download/0.14.0"

WORK_DIR="$(mktemp -d)"
trap 'rm -rf "$WORK_DIR"' EXIT
mkdir -p "$OUT_DIR" "$TOOLS_DIR"

# 1. 下载 payload-dumper-rust（优先走免限流直链，失败再回退鉴权 API 与固定版本）
if [ ! -x "$TOOLS_DIR/payload_dumper" ]; then
  echo "[*] 下载 payload-dumper-rust..."
  PDR_DIRECT_URL="https://github.com/rhythmcache/payload-dumper-rust/releases/latest/download/payload_dumper-linux-x86_64.zip"
  PDR_PINNED_URL="https://github.com/rhythmcache/payload-dumper-rust/releases/download/payload-dumper-rust-v0.8.4/payload_dumper-linux-x86_64.zip"
  PDR_URL=""

  if curl -fsSL --retry 3 --retry-delay 3 "$PDR_DIRECT_URL" -o "$WORK_DIR/pdr.archive"; then
    PDR_URL="$PDR_DIRECT_URL"
  else
    echo "[!] 直链下载失败，尝试通过 GitHub API 解析最新包..."
    API_AUTH_ARGS=()
    TOKEN="${GH_TOKEN:-${GITHUB_TOKEN:-}}"
    if [ -n "$TOKEN" ]; then
      API_AUTH_ARGS=(-H "Authorization: Bearer ${TOKEN}")
    fi
    PDR_URL=$(curl -fsSL --retry 3 --retry-delay 3 "${API_AUTH_ARGS[@]}" \
      "https://api.github.com/repos/rhythmcache/payload-dumper-rust/releases/latest" 2>/dev/null \
      | jq -r '.assets[]? | select(.name | test("linux.*x86_64.*\\.zip$|linux.*x86_64.*\\.tar\\.gz$")) | .browser_download_url' \
      | head -n 1 || true)
    if [ -n "$PDR_URL" ] && curl -fsSL --retry 3 --retry-delay 3 "$PDR_URL" -o "$WORK_DIR/pdr.archive"; then
      :
    else
      echo "[!] API 解析或下载失败，回退至固定版本 payload-dumper-rust-v0.8.4..."
      PDR_URL="$PDR_PINNED_URL"
      curl -fsSL --retry 3 --retry-delay 3 "$PDR_URL" -o "$WORK_DIR/pdr.archive"
    fi
  fi

  mkdir -p "$WORK_DIR/pdr"
  if [[ "$PDR_URL" == *.zip ]]; then
    unzip -qo "$WORK_DIR/pdr.archive" -d "$WORK_DIR/pdr"
  else
    tar -xf "$WORK_DIR/pdr.archive" -C "$WORK_DIR/pdr"
  fi
  PDR_BIN=$(find "$WORK_DIR/pdr" -type f -executable -name "payload_dumper*" | head -n 1)
  if [ -z "$PDR_BIN" ]; then
    echo "错误：未在归档中找到可执行的 payload_dumper 二进制文件！" >&2
    exit 1
  fi
  cp "$PDR_BIN" "$TOOLS_DIR/payload_dumper"
  chmod +x "$TOOLS_DIR/payload_dumper"
fi

# 确保 kptools-linux 存在（无 KPM 构建时也能重打包 boot.img）
if [ ! -x "$TOOLS_DIR/kptools-linux" ]; then
  echo "[*] 下载 kptools-linux..."
  curl -fsSL --retry 3 --retry-delay 3 "${KPM_BASE_URL}/kptools-linux" -o "$TOOLS_DIR/kptools-linux" || \
    curl -fsSL --retry 3 --retry-delay 3 "${KPM_FALLBACK_URL}/kptools-linux" -o "$TOOLS_DIR/kptools-linux"
  chmod +x "$TOOLS_DIR/kptools-linux"
fi

# 2. 远程提取原版 boot.img（带 3 次重试，应对瞬时网络抖动）
echo "[*] 远程提取官方原版 boot.img (${DEVICE_CODENAME:-device} / ${ROM_TAG})..."
EXTRACT_OK="false"
for attempt in 1 2 3; do
  rm -f "$WORK_DIR/boot.img"
  if "$TOOLS_DIR/payload_dumper" --partitions boot --out "$WORK_DIR" "$OTA_URL" && [ -s "$WORK_DIR/boot.img" ]; then
    EXTRACT_OK="true"
    break
  fi
  if [ "$attempt" -lt 3 ]; then
    echo "[!] payload_dumper 提取失败（第 ${attempt}/3 次），$((attempt * 3))s 后重试..." >&2
    sleep $((attempt * 3))
  fi
done
if [ "$EXTRACT_OK" != "true" ]; then
  echo "错误：多次重试后仍无法远程提取 ${DEVICE_CODENAME:-device} 官方 boot.img！" >&2
  exit 1
fi

CODE_SUFFIX="${DEVICE_CODENAME:-${ROM_TAG}}"
ENABLE_KPM="${ENABLE_KPM:-true}"
STOCK_IMG_NAME="boot-${CODE_SUFFIX}.img"
STOCK_ZIP_NAME="boot-${CODE_SUFFIX}.zip"
if [ "$ENABLE_KPM" = "true" ]; then
  FIXED_IMG_NAME="boot-KPM-fixed-${CODE_SUFFIX}.img"
  FIXED_ZIP_NAME="boot-KPM-fixed-${CODE_SUFFIX}.zip"
else
  FIXED_IMG_NAME="boot-noKPM-${CODE_SUFFIX}.img"
  FIXED_ZIP_NAME="boot-noKPM-${CODE_SUFFIX}.zip"
fi

cp "$WORK_DIR/boot.img" "$OUT_DIR/${STOCK_IMG_NAME}"

# 3. 使用 kptools-linux 解包并替换内核、重打包（保留原 Header v4 与 AVB 元数据）
echo "[*] 重打包 fastboot 线刷版 boot.img..."
cd "$WORK_DIR"
"$TOOLS_DIR/kptools-linux" unpack boot.img
cp "$KERNEL_IMAGE" ./kernel
"$TOOLS_DIR/kptools-linux" repack boot.img
mv new-boot.img "$OUT_DIR/${FIXED_IMG_NAME}"

# 4. 压缩为 .zip 便于下载
cd "$OUT_DIR"
zip -9 -q "${STOCK_ZIP_NAME}" "${STOCK_IMG_NAME}"
zip -9 -q "${FIXED_ZIP_NAME}" "${FIXED_IMG_NAME}"
rm -f "${STOCK_IMG_NAME}" "${FIXED_IMG_NAME}"

echo "[+] 已生成 ${CODE_SUFFIX} (${ROM_TAG}) 官方原版与修复版 Fastboot 刷机包！"
ls -lh "$OUT_DIR/${STOCK_ZIP_NAME}" "$OUT_DIR/${FIXED_ZIP_NAME}"
