#!/usr/bin/env bash
# 集成 SukiSU Nova (shirkneko/SukiSU builtin) + SUSFS + KPM 到 Android 15 6.6 GKI 内核源码树
set -euo pipefail

REPO_ROOT="${REPO_ROOT:?必须指定 REPO_ROOT}"
KERNEL_ROOT="${KERNEL_ROOT:?必须指定 KERNEL_ROOT}"
DEPS_DIR="${DEPS_DIR:?必须指定 DEPS_DIR}"

_ENV_ENABLE_KPM="${ENABLE_KPM:-}"
_ENV_SUKISU_COMMIT="${SUKISU_COMMIT:-}"
_ENV_SUKISU_VERSION_TAG="${SUKISU_VERSION_TAG:-}"
_ENV_SUKISU_FALLBACK_VERSION="${SUKISU_FALLBACK_VERSION:-}"
_ENV_KSU_VERSION_OVERRIDE="${KSU_VERSION_OVERRIDE:-}"
_ENV_SUSFS_VERSION="${SUSFS_VERSION:-}"

if [ -f "$REPO_ROOT/config/common.env" ]; then
  # shellcheck disable=SC1091
  source "$REPO_ROOT/config/common.env"
fi
if [ -n "${PROFILE_ENV:-}" ] && [ -f "$PROFILE_ENV" ]; then
  # shellcheck disable=SC1090
  source "$PROFILE_ENV"
fi

ENABLE_KPM="${_ENV_ENABLE_KPM:-true}"
SUKISU_COMMIT="${_ENV_SUKISU_COMMIT:-${SUKISU_COMMIT:?必须指定 SUKISU_COMMIT}}"
SUKISU_VERSION_TAG="${_ENV_SUKISU_VERSION_TAG:-${SUKISU_VERSION_TAG:-3.0.1}}"
SUKISU_FALLBACK_VERSION="${_ENV_SUKISU_FALLBACK_VERSION:-${SUKISU_FALLBACK_VERSION:-35207}}"
SUSFS_VERSION="${_ENV_SUSFS_VERSION:-${SUSFS_VERSION:-v2.4.0}}"
SUKISU_BRANCH="${SUKISU_BRANCH:-builtin}"

cd "$KERNEL_ROOT"

echo "[1/7] 集成 SukiSU Nova (${SUKISU_BRANCH}，适配 v${SUKISU_VERSION_TAG} 管理器)..."
rm -rf "$KERNEL_ROOT/SukiSU-Nova" "$KERNEL_ROOT/common/drivers/kernelsu"
cp -rL "$DEPS_DIR/SukiSU-Nova/kernel" "$KERNEL_ROOT/common/drivers/kernelsu"
rm -rf "$KERNEL_ROOT/common/drivers/kernelsu/.git"

grep -q 'obj-$(CONFIG_KSU) += kernelsu/' "$KERNEL_ROOT/common/drivers/Makefile" || \
  printf '\nobj-$(CONFIG_KSU) += kernelsu/\n' >> "$KERNEL_ROOT/common/drivers/Makefile"
grep -q 'source "drivers/kernelsu/Kconfig"' "$KERNEL_ROOT/common/drivers/Kconfig" || \
  sed -i '/endmenu/i source "drivers/kernelsu/Kconfig"' "$KERNEL_ROOT/common/drivers/Kconfig"

SHORT_SHA="$(echo "$SUKISU_COMMIT" | cut -c1-8)"
if [ -n "$_ENV_KSU_VERSION_OVERRIDE" ]; then
  KSU_VER="$_ENV_KSU_VERSION_OVERRIDE"
else
  RELEASE_API_BASE="${SUKISU_REPO%.git}"
  RELEASE_API_BASE="${RELEASE_API_BASE/\/shirkneko\///api/v1/repos/shirkneko/}"
  COMMITS=$(curl -s --retry 2 --retry-delay 2 --max-time 10 -D - -o /dev/null "${RELEASE_API_BASE}/commits?sha=main&limit=1" 2>/dev/null \
    | tr -d '\r' | sed -n 's/^[Xx]-[Tt]otal-[Cc]ount:[[:space:]]*\([0-9]*\).*/\1/p' || true)
  if [ -n "$COMMITS" ]; then
    KSU_VER=$((30000 + COMMITS + 996))
  else
    KSU_VER="$SUKISU_FALLBACK_VERSION"
  fi
fi
if [ -n "${GITHUB_ENV:-}" ]; then
  echo "RESOLVED_KSU_VERSION=${KSU_VER}" >> "$GITHUB_ENV"
fi
echo "    固定 KSU_VERSION=${KSU_VER}, KSU_VERSION_FULL=v${SUKISU_VERSION_TAG}-${SHORT_SHA}@${SUKISU_BRANCH}"

VERSION_MK="$KERNEL_ROOT/common/drivers/kernelsu/kbuild-config/version.mk"
if [ -f "$VERSION_MK" ]; then
  sed -i \
    -e "s|^KSU_VERSION[[:space:]]*:=.*|KSU_VERSION     := ${KSU_VER}|" \
    -e "s|^VERSION_TAG[[:space:]]*:=.*|VERSION_TAG     := ${SUKISU_VERSION_TAG}|" \
    -e "s|^KSU_VERSION_FULL[[:space:]]*:=.*|KSU_VERSION_FULL := v${SUKISU_VERSION_TAG}-${SHORT_SHA}@${SUKISU_BRANCH}|" \
    "$VERSION_MK"
else
  echo "错误：未找到 $VERSION_MK" >&2
  exit 1
fi

# 避免 KSU/KPM 默认开启导致 select KALLSYMS_ALL 触发 Kleaf savedefconfig 差异校验失败
KSU_KCONFIG="$KERNEL_ROOT/common/drivers/kernelsu/Kconfig"
if [ -f "$KSU_KCONFIG" ]; then
  perl -0777 -i -pe 's/(^config KSU\b.*?^\t)default y/$1default n/ms; s/(^config KPM\b.*?^\s+)default y/$1default n/ms' "$KSU_KCONFIG"
fi

echo "[2/7] 复制并应用 SUSFS ${SUSFS_VERSION} 补丁 (gki-android15-6.6)..."
cp -r "$DEPS_DIR/susfs4ksu/kernel_patches/fs/"* "$KERNEL_ROOT/common/fs/"
cp -r "$DEPS_DIR/susfs4ksu/kernel_patches/include/linux/"* "$KERNEL_ROOT/common/include/linux/"
cp "$DEPS_DIR/susfs4ksu/kernel_patches/50_add_susfs_in_gki-android15-6.6.patch" "$KERNEL_ROOT/common/"

cd "$KERNEL_ROOT/common"
python3 "$REPO_ROOT/scripts/susfs_restore_context.py" "50_add_susfs_in_gki-android15-6.6.patch" "$PWD"
patch -p1 < "50_add_susfs_in_gki-android15-6.6.patch"
rm -f "50_add_susfs_in_gki-android15-6.6.patch"

REJ=$(find . -name '*.rej')
if [ -n "$REJ" ]; then
  echo "错误：SUSFS 补丁存在冲突文件：$REJ" >&2
  exit 1
fi
python3 "$REPO_ROOT/scripts/susfs_fdinfo_fanotify_arity.py" "$PWD"

echo "[3/7] 应用 HyperOS 4 (OGKI) 厂商模块版本校验兼容与 GLIBC 修复..."
# Xiaomi 15 系列 / K80 Pro / K80 Ultra 使用 OGKI 6.6 内核，放宽单个符号 CRC 差异校验以确保厂商模块正常加载
MOD_VER_FILE="$KERNEL_ROOT/common/kernel/module/version.c"
if [ -f "$MOD_VER_FILE" ]; then
  sed -i '/bad_version:/{:a;n;/return 0;/{s/return 0;/return 1;/;b};ba}' "$MOD_VER_FILE"
  if ! grep -A 5 'bad_version:' "$MOD_VER_FILE" | grep -q 'return 1;'; then
    echo "错误：未能在 $MOD_VER_FILE 的 bad_version 分支应用兼容修复！" >&2
    exit 1
  fi
fi

# GLIBC >= 2.38 兼容（resolve_btfids）
if [ -f "$KERNEL_ROOT/common/tools/bpf/resolve_btfids/Makefile" ]; then
  if grep -q '\$(Q)\$(MAKE) -C \$(SUBCMD_SRC) OUTPUT=\$(abspath \$(dir \$@))\/ \$(abspath \$@)' "$KERNEL_ROOT/common/tools/bpf/resolve_btfids/Makefile"; then
    sed -i '/\$(Q)\$(MAKE) -C \$(SUBCMD_SRC) OUTPUT=\$(abspath \$(dir \$@))\/ \$(abspath \$@)/s//$(Q)$(MAKE) -C $(SUBCMD_SRC) EXTRA_CFLAGS="$(CFLAGS)" OUTPUT=$(abspath $(dir $@))\/ $(abspath $@)/' \
      "$KERNEL_ROOT/common/tools/bpf/resolve_btfids/Makefile"
  fi
fi

echo "[4/7] 生成 Kconfig 片段 (ENABLE_KPM=${ENABLE_KPM})..."
cp "$REPO_ROOT/config/susfs_kpm.fragment" "$KERNEL_ROOT/common/wild_defconfig.fragment"
if [ "$ENABLE_KPM" != "true" ]; then
  sed -i '/^CONFIG_KPM=/d; /^CONFIG_KALLSYMS_ALL=/d' "$KERNEL_ROOT/common/wild_defconfig.fragment"
  printf 'CONFIG_KPM=n\n' >> "$KERNEL_ROOT/common/wild_defconfig.fragment"
fi

echo "[5/7] 移除 ABI protected exports 与 protected modules 限制..."
cd "$KERNEL_ROOT"
rm -rf common/android/abi_gki_protected_exports_*
if grep -q 'protected_exports_list' common/BUILD.bazel; then
  perl -pi -e 's/^\s*"protected_exports_list"\s*:.*,\s*$//;' common/BUILD.bazel
fi
if grep -q 'protected_modules_list' common/BUILD.bazel; then
  perl -pi -e 's/^\s*"protected_modules_list"\s*:.*,\s*$//;' common/BUILD.bazel
fi
if grep -q '^protected_modules = ' common/modules.bzl 2>/dev/null; then
  sed -i 's/protected_modules = \[.*\]/protected_modules = []/' common/modules.bzl
fi
if grep -q 'protected_module_names_list' common/BUILD.bazel; then
  perl -pi -e 's/^\s*protected_module_names_list\s*=.*,\s*$//;' common/BUILD.bazel
fi

echo "[6/7] 清理 -dirty / -maybe-dirty 后缀并写入构建时间戳..."
if [ -f "build/kernel/kleaf/impl/stamp.bzl" ]; then
  sed -i "/stable_scmversion_cmd/s/-maybe-dirty//g" build/kernel/kleaf/impl/stamp.bzl
fi
sed -i 's/-dirty//' common/scripts/setlocalversion

if [ -f "common/build.config.gki.aarch64" ] && ! grep -q 'SOURCE_DATE_EPOCH' "common/build.config.gki.aarch64"; then
  printf '\nexport SOURCE_DATE_EPOCH=%q\nexport KBUILD_BUILD_TIMESTAMP=%q\n' \
    "$(date +%s)" "$(date -u)" >> "common/build.config.gki.aarch64"
fi

echo "[7/7] 提交本地变更以保持 KMI 版本号干净..."
cd "$KERNEL_ROOT/common"
git add -A
git commit -q -m "Integrate SukiSU-Nova v${SUKISU_VERSION_TAG} + SUSFS ${SUSFS_VERSION} + KPM"
echo "[+] Android 15 6.6 内核源码集成完成！"
