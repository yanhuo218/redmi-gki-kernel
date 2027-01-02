#!/usr/bin/env bash
# 集成 SukiSU Nova (shirkneko/SukiSU builtin) + SUSFS + KPM 到 Android 16 6.12 GKI 内核源码树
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
rm -rf "$KERNEL_ROOT/common/drivers/kernelsu"
cp -rL "$DEPS_DIR/SukiSU-Nova/kernel" "$KERNEL_ROOT/common/drivers/kernelsu"
rm -rf "$KERNEL_ROOT/common/drivers/kernelsu/.git"

grep -q 'obj-$(CONFIG_KSU) += kernelsu/' "$KERNEL_ROOT/common/drivers/Makefile" || \
  printf '\nobj-$(CONFIG_KSU) += kernelsu/\n' >> "$KERNEL_ROOT/common/drivers/Makefile"
grep -q 'source "drivers/kernelsu/Kconfig"' "$KERNEL_ROOT/common/drivers/Kconfig" || \
  sed -i '/endmenu/i source "drivers/kernelsu/Kconfig"' "$KERNEL_ROOT/common/drivers/Kconfig"

# Kleaf 沙箱内无网络且不复制 .git，提前计算并固定 KSU_VERSION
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

# Android 16 6.12 启用了 CONFIG_GENDWARFKSYMS，-g0 会清除 DWARF 信息导致 gendwarfksyms 报错
CFLAGS_MK="$KERNEL_ROOT/common/drivers/kernelsu/kbuild-config/cflags.mk"
if [ -f "$CFLAGS_MK" ]; then
  sed -i 's/-g0 //g' "$CFLAGS_MK"
fi

echo "[2/7] 复制并应用 SUSFS ${SUSFS_VERSION} 补丁 (gki-android16-6.12)..."
cp -r "$DEPS_DIR/susfs4ksu/kernel_patches/fs/"* "$KERNEL_ROOT/common/fs/"
cp -r "$DEPS_DIR/susfs4ksu/kernel_patches/include/linux/"* "$KERNEL_ROOT/common/include/linux/"
cp "$DEPS_DIR/susfs4ksu/kernel_patches/50_add_susfs_in_gki-android16-6.12.patch" "$KERNEL_ROOT/common/"

cd "$KERNEL_ROOT/common"
python3 "$REPO_ROOT/scripts/susfs_restore_context.py" "50_add_susfs_in_gki-android16-6.12.patch" "$PWD"
python3 "$REPO_ROOT/scripts/susfs_fix_task_mmu_6_12.py" strip-patch "50_add_susfs_in_gki-android16-6.12.patch" "$PWD"
patch -p1 < "50_add_susfs_in_gki-android16-6.12.patch"
rm -f "50_add_susfs_in_gki-android16-6.12.patch"

REJ=$(find . -name '*.rej')
if [ -n "$REJ" ]; then
  echo "错误：SUSFS 补丁存在冲突文件：$REJ" >&2
  exit 1
fi

python3 "$REPO_ROOT/scripts/susfs_fix_task_mmu_6_12.py" apply-rollup "$PWD"
python3 "$REPO_ROOT/scripts/susfs_fdinfo_fanotify_arity.py" "$PWD"

echo "[3/7] 应用 HyperOS 4 (OGKI) 厂商模块版本校验兼容修复..."
# 小米 OGKI 内核在开启 KALLSYMS_ALL / --notrim 时避免厂商模块因单个符号 CRC 差异拒绝加载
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

echo "[4/7] 写入 Kconfig 配置到 gki_defconfig (ENABLE_KPM=${ENABLE_KPM})..."
DEFCONFIG="$KERNEL_ROOT/common/arch/arm64/configs/gki_defconfig"
TMP_FRAG="$(mktemp)"
cp "$REPO_ROOT/config/susfs_kpm.fragment" "$TMP_FRAG"
if [ "$ENABLE_KPM" != "true" ]; then
  sed -i '/^CONFIG_KPM=/d; /^CONFIG_KALLSYMS_ALL=/d' "$TMP_FRAG"
  printf 'CONFIG_KPM=n\n' >> "$TMP_FRAG"
fi

while IFS= read -r line; do
  [[ -z "$line" || "$line" == \#* ]] && continue
  KEY="${line%%=*}"
  sed -i -E "/^${KEY}=/d; /^# ${KEY} is not set$/d" "$DEFCONFIG"
  printf '%s\n' "$line" >> "$DEFCONFIG"
done < "$TMP_FRAG"
rm -f "$TMP_FRAG"

echo "[5/7] 调整 Kleaf BUILD.bazel (关闭严格 defconfig 校验与 protected exports 限制)..."
cd "$KERNEL_ROOT"
if ! grep -A 5 'name = "kernel_aarch64",' common/BUILD.bazel | grep -q 'check_defconfig = "disabled"'; then
  sed -i '/name = "kernel_aarch64",/a\    check_defconfig = "disabled",' common/BUILD.bazel
fi
rm -rf common/android/abi_gki_protected_exports_*
if grep -q 'protected_module_names_list' common/BUILD.bazel; then
  perl -pi -e 's/^\s*protected_module_names_list\s*=\s*":[A-Za-z0-9_]*_protected_module_names",\s*$//;' common/BUILD.bazel
fi

echo "[6/7] 清理 -dirty / -maybe-dirty 后缀..."
if [ -f "build/kernel/kleaf/impl/stamp.bzl" ]; then
  sed -i "/stable_scmversion_cmd/s/-maybe-dirty//g" build/kernel/kleaf/impl/stamp.bzl
fi
sed -i 's/-dirty//' common/scripts/setlocalversion

echo "[7/7] 提交本地变更以保持 KMI 版本号干净..."
cd "$KERNEL_ROOT/common"
git add -A
git commit -q -m "Integrate SukiSU-Nova v${SUKISU_VERSION_TAG} + SUSFS ${SUSFS_VERSION} + KPM"
echo "[+] Android 16 6.12 内核源码集成完成！"
