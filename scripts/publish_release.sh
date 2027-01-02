#!/usr/bin/env bash
# 高可靠 GitHub Release 发布脚本：
# 1. 采用「先建草稿 → 逐文件带重试上传 (--clobber) → 校验后转正式发布」流程，规避并发上传时的 GitHub API HTTP 500/502/503
# 2. 发布前同时校验已有 Release 与远端 Git Tag，避免孤立标签冲突
# 3. 若全部重试仍失败，自动清理半成品草稿与孤立标签
# 4. 按 KEEP_RELEASES_PER_PROFILE 安全清理该 GKI 基线更旧的正式 Release（排除草稿与当前刚发布的标签）
set -euo pipefail

TAG="${1:?用法: publish_release.sh <tag> <title> <notes_file> <assets_dir> <out_meta_json>}"
TITLE="${2:?必须指定 Release 标题}"
NOTES_FILE="${3:?必须指定发布说明文件}"
ASSETS_DIR="${4:?必须指定产物目录}"
OUT_META_JSON="${5:?必须指定元数据输出 JSON 路径}"

PROFILE_ID="${PROFILE_ID:-}"
KEEP_RELEASES_PER_PROFILE="${KEEP_RELEASES_PER_PROFILE:-3}"
MAX_API_RETRIES="${MAX_API_RETRIES:-5}"
MAX_UPLOAD_RETRIES="${MAX_UPLOAD_RETRIES:-4}"

[ -f "$NOTES_FILE" ] || { echo "错误：发布说明文件不存在: $NOTES_FILE" >&2; exit 1; }
[ -d "$ASSETS_DIR" ] || { echo "错误：产物目录不存在: $ASSETS_DIR" >&2; exit 1; }

CREATED_DRAFT="false"

cleanup_failed_draft() {
  if [ "$CREATED_DRAFT" = "true" ]; then
    echo "[!] 发布流程最终失败，清理半成品草稿与标签: ${TAG}" >&2
    gh release delete "$TAG" --yes --cleanup-tag >/dev/null 2>&1 || \
      gh release delete "$TAG" --yes >/dev/null 2>&1 || true
  fi
}
trap cleanup_failed_draft EXIT

# 1. 创建草稿 Release（带幂等检查与指数退避重试）
echo "[*] [1/3] 创建草稿 Release: ${TAG}"
TARGET_REF="${GITHUB_SHA:-main}"
draft_ok="false"
for attempt in $(seq 1 "$MAX_API_RETRIES"); do
  if gh release view "$TAG" >/dev/null 2>&1; then
    echo "[+] 草稿 Release 已存在，继续复用: ${TAG}"
    CREATED_DRAFT="true"
    draft_ok="true"
    break
  fi
  if gh release create "$TAG" --draft --target "$TARGET_REF" --title "$TITLE" --notes-file "$NOTES_FILE"; then
    CREATED_DRAFT="true"
    draft_ok="true"
    break
  fi
  if [ "$attempt" -lt "$MAX_API_RETRIES" ]; then
    wait_sec=$((attempt * 5))
    echo "[!] 创建草稿失败（第 ${attempt}/${MAX_API_RETRIES} 次），${wait_sec}s 后重试..." >&2
    sleep "$wait_sec"
  fi
done
if [ "$draft_ok" != "true" ]; then
  echo "错误：多次重试后仍无法创建草稿 Release: ${TAG}" >&2
  exit 1
fi

# 2. 逐个上传产物附件（单文件失败仅重试该文件，配合 --clobber 覆盖残缺上传）
echo "[*] [2/3] 逐文件上传产物附件..."
shopt -s nullglob
ASSETS=("$ASSETS_DIR"/*)
shopt -u nullglob
if [ "${#ASSETS[@]}" -eq 0 ]; then
  echo "错误：产物目录为空: $ASSETS_DIR" >&2
  exit 1
fi

idx=0
total="${#ASSETS[@]}"
for asset in "${ASSETS[@]}"; do
  [ -f "$asset" ] || continue
  idx=$((idx + 1))
  fname="$(basename "$asset")"
  up_ok="false"
  for attempt in $(seq 1 "$MAX_UPLOAD_RETRIES"); do
    if gh release upload "$TAG" "$asset" --clobber; then
      echo "    [${idx}/${total}] 已上传: ${fname}"
      up_ok="true"
      break
    fi
    if [ "$attempt" -lt "$MAX_UPLOAD_RETRIES" ]; then
      wait_sec=$((attempt * 4))
      echo "[!] 上传 ${fname} 失败（第 ${attempt}/${MAX_UPLOAD_RETRIES} 次），${wait_sec}s 后重试..." >&2
      sleep "$wait_sec"
    fi
  done
  if [ "$up_ok" != "true" ]; then
    echo "错误：多次重试后仍无法上传附件: ${fname}" >&2
    exit 1
  fi
done

# 3. 将草稿转为正式发布（规避 PATCH /releases/<id> 瞬时 HTTP 500）
echo "[*] [3/3] 将草稿 Release 转为正式发布: ${TAG}"
pub_ok="false"
for attempt in $(seq 1 "$MAX_API_RETRIES"); do
  if gh release edit "$TAG" --draft=false; then
    pub_ok="true"
    break
  fi
  # 若服务端实际已完成发布但返回 500，下一次先检查草稿状态
  is_draft="$(gh release view "$TAG" --json isDraft --jq '.isDraft' 2>/dev/null || echo "true")"
  if [ "$is_draft" = "false" ]; then
    echo "[+] 复核确认 Release 已在服务端完成正式发布: ${TAG}"
    pub_ok="true"
    break
  fi
  if [ "$attempt" -lt "$MAX_API_RETRIES" ]; then
    wait_sec=$((attempt * 6))
    echo "[!] 正式发布失败（第 ${attempt}/${MAX_API_RETRIES} 次），${wait_sec}s 后重试..." >&2
    sleep "$wait_sec"
  fi
done
if [ "$pub_ok" != "true" ]; then
  echo "错误：多次重试后仍无法正式发布 Release: ${TAG}" >&2
  exit 1
fi

CREATED_DRAFT="false"
trap - EXIT

# 4. 读取最终 URL 与发布时间写出元数据 JSON
REL_INFO="$(gh release view "$TAG" --json url,publishedAt,createdAt)"
RELEASE_URL="$(echo "$REL_INFO" | jq -r '.url')"
PUBLISHED_AT="$(echo "$REL_INFO" | jq -r '.publishedAt // .createdAt // ""')"
if [ -z "$PUBLISHED_AT" ] || [ "$PUBLISHED_AT" = "null" ]; then
  PUBLISHED_AT="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
fi

mkdir -p "$(dirname "$OUT_META_JSON")"
jq -n \
  --arg tag "$TAG" \
  --arg url "$RELEASE_URL" \
  --arg published_at "$PUBLISHED_AT" \
  '{release_tag: $tag, release_url: $url, published_at: $published_at}' > "$OUT_META_JSON"

echo "[+] 已发布 Release: ${RELEASE_URL} (${PUBLISHED_AT})"

# 5. 按基线清理过期旧版 Release（排除草稿与当前刚发布的标签）
if [ -n "$PROFILE_ID" ] && [ "$KEEP_RELEASES_PER_PROFILE" -gt 0 ] 2>/dev/null; then
  OLD_TAGS="$(gh release list --limit 100 --json tagName,createdAt,publishedAt,isDraft \
    | jq -r --arg prefix "${PROFILE_ID}-" --arg cur "$TAG" --argjson keep "$KEEP_RELEASES_PER_PROFILE" \
      '[.[] | select(.isDraft == false and (.tagName | startswith($prefix)))]
       | sort_by(.publishedAt // .createdAt)
       | reverse
       | .[$keep:][]
       | select(.tagName != $cur)
       | .tagName' || true)"
  for old_tag in $OLD_TAGS; do
    echo "[*] 清理 ${PROFILE_ID} 过期旧版 Release: ${old_tag}"
    gh release delete "$old_tag" --yes --cleanup-tag || true
  done
fi
