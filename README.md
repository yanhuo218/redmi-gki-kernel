# 小米数字系列 & 红米 K 系列 GKI 内核统一构建仓库

统一覆盖 **小米数字系列（Xiaomi 13 / 14 / 15 / 15S Pro / 17 全系）** 与 **红米 K 系列（Redmi K60 / K70 / K80 / K90 / K100 Pro 全系）** 共 **30 款** 可编译机型，内置 **SukiSU Nova (Built-in)**、**SUSFS** 与 **KPM** 支持。

采用 **「4 条 GKI 内核基线并行编译 → 全系 30 款机型批量重打包官方 `boot.img`」** 架构，每条 Release 内均提供该基线全机型通用的 AnyKernel3 卡刷包及各机型专属 Fastboot 线刷包。

---

## 一、支持机型与最新下载

> 下表按最新发布历史排序；若某机型最新系统已升级至 `susfs4ksu` 暂不支持的内核大版本，则优先采用其最新可编译的历史系统版本。

<!-- DEVICE_TABLE_START -->
### 1. GKI 内核基线总览（按最新发布排序，共覆盖 30 款机型）

| GKI 基线 | 内核版本 | 覆盖机型数 | SukiSU Nova | SUSFS | 最新下载 |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **`android16-6.12`** | `6.12.69-android16-6` | 9 | `v3.0.1` (`6ab9d653`) | `v2.4.0` (`10cec8f1`) | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android16-6.12-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **`android15-6.6`** | `6.6.118-android15-8` | 8 | `v3.0.1` (`6ab9d653`) | `v2.4.0` (`8fc85e31`) | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android15-6.6-v6.6.118-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **`android13-5.15`** | `5.15.197-android13-8` | 6 | `v3.0.1` (`6ab9d653`) | `v2.4.0` (`a5196361`) | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android13-5.15-v5.15.197-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **`android14-6.1`** | `6.1.157-android14-11` | 7 | `v3.0.1` (`c776d8ab`) | `v2.4.0` (`46a45be8`) | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android14-6.1-v6.1.157-sukisu3.0.1-susfs2.4.0-kpm-20261231) |

### 小米数字系列（共 15 款）

| 机型 | 代号 | 所属 GKI 基线 | 国行 ROM 基线 | Fastboot 线刷包 / 原版备份 | 最新下载 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Xiaomi 17** | `pudding` | `android16-6.12` | `OS4.0.8.0.XPCCNXM` | `boot-KPM-fixed-pudding.zip` / `boot-pudding.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android16-6.12-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **Xiaomi 17 Pro** | `pandora` | `android16-6.12` | `OS4.0.10.0.XBLCNXM` | `boot-KPM-fixed-pandora.zip` / `boot-pandora.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android16-6.12-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **Xiaomi 17 Pro Max** | `popsicle` | `android16-6.12` | `OS4.0.10.0.XPBCNXM` | `boot-KPM-fixed-popsicle.zip` / `boot-popsicle.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android16-6.12-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **Xiaomi 17 Ultra** | `nezha` | `android16-6.12` | `OS4.0.9.0.XPACNXM` | `boot-KPM-fixed-nezha.zip` / `boot-nezha.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android16-6.12-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **Xiaomi 17 Max** | `byron` | `android16-6.12` | `OS4.0.5.0.XAFCNXM` | `boot-KPM-fixed-byron.zip` / `boot-byron.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android16-6.12-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **Xiaomi 15** | `dada` | `android15-6.6` | `OS4.0.5.0.XOCCNXM` | `boot-KPM-fixed-dada.zip` / `boot-dada.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android15-6.6-v6.6.118-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **Xiaomi 15 Pro** | `haotian` | `android15-6.6` | `OS4.0.5.0.XOBCNXM` | `boot-KPM-fixed-haotian.zip` / `boot-haotian.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android15-6.6-v6.6.118-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **Xiaomi 15 Ultra** | `xuanyuan` | `android15-6.6` | `OS4.0.5.0.XOACNXM` | `boot-KPM-fixed-xuanyuan.zip` / `boot-xuanyuan.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android15-6.6-v6.6.118-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **Xiaomi 15S Pro** | `dijun` | `android15-6.6` | `OS3.0.304.0.WODCNXM` *(历史支持版)* | `boot-KPM-fixed-dijun.zip` / `boot-dijun.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android15-6.6-v6.6.118-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **Xiaomi 14** | `houji` | `android14-6.1` | `OS4.0.2.0.XNCCNXM` | `boot-KPM-fixed-houji.zip` / `boot-houji.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android14-6.1-v6.1.157-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Xiaomi 14 Pro / Ti** | `shennong` | `android14-6.1` | `OS4.0.2.0.XNBCNXM` | `boot-KPM-fixed-shennong.zip` / `boot-shennong.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android14-6.1-v6.1.157-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Xiaomi 14 Ultra** | `aurora` | `android14-6.1` | `OS4.0.2.0.XNACNXM` | `boot-KPM-fixed-aurora.zip` / `boot-aurora.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android14-6.1-v6.1.157-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Xiaomi 13** | `fuxi` | `android13-5.15` | `OS4.0.3.0.XMCCNXM` | `boot-KPM-fixed-fuxi.zip` / `boot-fuxi.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android13-5.15-v5.15.197-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **Xiaomi 13 Pro** | `nuwa` | `android13-5.15` | `OS4.0.2.0.XMBCNXM` | `boot-KPM-fixed-nuwa.zip` / `boot-nuwa.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android13-5.15-v5.15.197-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **Xiaomi 13 Ultra** | `ishtar` | `android13-5.15` | `OS4.0.2.0.XMACNXM` | `boot-KPM-fixed-ishtar.zip` / `boot-ishtar.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android13-5.15-v5.15.197-sukisu3.0.1-susfs2.4.0-kpm-20270102) |

### 红米 K 系列（共 15 款）

| 机型 | 代号 | 所属 GKI 基线 | 国行 ROM 基线 | Fastboot 线刷包 / 原版备份 | 最新下载 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **REDMI K100 Pro** | `athens` | `android16-6.12` | `OS4.0.100.4.XPICNXM` | `boot-KPM-fixed-athens.zip` / `boot-athens.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android16-6.12-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **REDMI K100 Pro Max** | `songyuan` | `android16-6.12` | `OS4.0.100.4.XGNCNXM` | `boot-KPM-fixed-songyuan.zip` / `boot-songyuan.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android16-6.12-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **REDMI K90 Pro Max** | `myron` | `android16-6.12` | `OS4.0.8.0.XPMCNXM` | `boot-KPM-fixed-myron.zip` / `boot-myron.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android16-6.12-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **REDMI K90 Max** | `prague` | `android16-6.12` | `OS4.0.7.0.XAACNXM` | `boot-KPM-fixed-prague.zip` / `boot-prague.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android16-6.12-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **REDMI K90** | `annibale` | `android15-6.6` | `OS4.0.7.0.XPKCNXM` | `boot-KPM-fixed-annibale.zip` / `boot-annibale.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android15-6.6-v6.6.118-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **REDMI K90 至尊版** | `warsaw` | `android15-6.6` | `OS4.0.100.1.XHPCNXM` | `boot-KPM-fixed-warsaw.zip` / `boot-warsaw.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android15-6.6-v6.6.118-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **REDMI K80 Pro** | `miro` | `android15-6.6` | `OS4.0.4.0.XOMCNXM` | `boot-KPM-fixed-miro.zip` / `boot-miro.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android15-6.6-v6.6.118-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **REDMI K80 至尊版** | `dali` | `android15-6.6` | `OS4.0.4.0.XONCNXM` | `boot-KPM-fixed-dali.zip` / `boot-dali.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android15-6.6-v6.6.118-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **REDMI K80** | `zorn` | `android14-6.1` | `OS4.0.5.0.XOKCNXM` | `boot-KPM-fixed-zorn.zip` / `boot-zorn.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android14-6.1-v6.1.157-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Redmi K70 Pro** | `manet` | `android14-6.1` | `OS4.0.4.0.XNMCNXM` | `boot-KPM-fixed-manet.zip` / `boot-manet.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android14-6.1-v6.1.157-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Redmi K70 至尊版** | `rothko` | `android14-6.1` | `OS4.0.2.0.XNNCNXM` | `boot-KPM-fixed-rothko.zip` / `boot-rothko.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android14-6.1-v6.1.157-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Redmi K70E** | `duchamp` | `android14-6.1` | `OS4.0.1.0.XNLCNXM` | `boot-KPM-fixed-duchamp.zip` / `boot-duchamp.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android14-6.1-v6.1.157-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Redmi K70** | `vermeer` | `android13-5.15` | `OS4.0.2.0.XNKCNXM` | `boot-KPM-fixed-vermeer.zip` / `boot-vermeer.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android13-5.15-v5.15.197-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **Redmi K60 Pro** | `socrates` | `android13-5.15` | `OS3.0.305.0.WMKCNXM` | `boot-KPM-fixed-socrates.zip` / `boot-socrates.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android13-5.15-v5.15.197-sukisu3.0.1-susfs2.4.0-kpm-20270102) |
| **Redmi K60 至尊版** | `corot` | `android13-5.15` | `OS4.0.3.0.XMLCNXM` | `boot-KPM-fixed-corot.zip` / `boot-corot.zip` | [Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android13-5.15-v5.15.197-sukisu3.0.1-susfs2.4.0-kpm-20270102) |

### 暂待上游 `susfs4ksu` 支持 `android17-6.18` 的机型（4 款）

| 机型 | 代号 | 当前国行 ROM | 原厂内核版本 | 状态说明 |
| :--- | :--- | :--- | :--- | :--- |
| **Xiaomi 18** | `venice` | `OS4.0.100.1.XEQCNXM` | `6.18.21-android17-5` | 出厂原生 6.18（无更早支持历史版），等待 susfs4ksu 新增 gki-android17-6.18 分支 |
| **Xiaomi 18 Pro** | `hongkong` | `OS4.0.100.4.XFRCNXM` | `6.18.21-android17-5` | 出厂原生 6.18（无更早支持历史版），等待 susfs4ksu 新增 gki-android17-6.18 分支 |
| **Xiaomi 18 Pro Max** | `madrid` | `OS4.0.100.4.XEOCNXM` | `6.18.21-android17-5` | 出厂原生 6.18（无更早支持历史版），等待 susfs4ksu 新增 gki-android17-6.18 分支 |
| **Xiaomi 18 Fold** | `lhasa` | `OS4.0.100.1.XPNCNXM` | `6.18.21-android17-5` | 出厂原生 6.18（无更早支持历史版），等待 susfs4ksu 新增 gki-android17-6.18 分支 |
<!-- DEVICE_TABLE_END -->

---

## 二、产物说明与刷入方法

根据上方表格进入所属 GKI 基线的 **Release 页面**，在 **Assets** 中按需下载：

| 文件名 | 用途 | 适用场景 |
| :--- | :--- | :--- |
| `AnyKernel3-<profile>-*-KPM.zip` | **通用卡刷包（推荐）** | 该 GKI 基线下所有机型通用，在 Root 管理器或第三方 Recovery（TWRP / OrangeFox）中直接刷入 |
| `AnyKernel3-<profile>-*-noKPM.zip` | 无 KPM 通用备用卡刷包 | 不需要 KPM 或排查问题时使用 |
| `boot-KPM-fixed-<代号>.zip` | **机型专属 Fastboot 线刷包** | 解压得 `boot-KPM-fixed-<代号>.img`，直接 `fastboot flash boot` 一步到位 |
| `boot-<代号>.zip` | **机型官方原版 `boot.img`** | 解压得 `boot-<代号>.img`，用于救砖还原或 OTA 更新前恢复官方内核 |
| `Image-kpm-fixed` | KPM 修补后裸内核 | 供高级用户自行解包重打包使用 |
| `SHA256SUMS.txt` | 完整性校验值 | 刷入前核对文件完整性 |

### 1. AnyKernel3 卡刷（推荐）
1. 提前备份当前可用的原版 `boot.img`。
2. 在兼容的 **Root 管理器**（推荐 SukiSU Nova 管理器）或第三方 Recovery 中选择对应 GKI 基线的 `AnyKernel3-*-KPM.zip` 刷入。
3. 重启后打开管理器，确认工作模式为 **`Built-in`**、SuSFS 状态正常，且主页出现 **`KPM`** 卡片。

### 2. Fastboot 线刷 / 黑屏救砖
1. 关机或黑屏状态下，长按 **电源键 + 音量减键** 10～15 秒进入 Fastboot 界面。
2. 连接电脑，解压对应机型代号的 `.zip` 后执行：
   ```bash
   # 直接刷入修复版 KPM 内核
   fastboot flash boot boot-KPM-fixed-<代号>.img
   fastboot reboot

   # 或刷回官方原版内核救砖
   fastboot flash boot boot-<代号>.img
   fastboot reboot
   ```

---

## 三、刷入后配置与兼容管理器参考

> 本仓库仅提供内核与刷机包，不包含完整的隐藏环境教程，以下仅为刷入后的管理器选型、基础开关与防冲突参考。

### 1. 支持的 Root 管理器一览
本内核编译自 `shirkneko/SukiSU` (`builtin`)，源码 `apk_sign.c` 内置多套管理器签名白名单，**并非仅限 `v3.0.1`**，以下管理器均可直接识别 Root：

| 管理器 | 兼容状态 | 功能完整度与使用建议 |
| :--- | :---: | :--- |
| **SukiSU Nova 官方版**（`v3.0.0` / `v3.0.1` / `manager-ci` 及同 3.x UAPI 后续版本） | ✅ 完整支持（推荐） | 原生支持内置 SUSFS 配置面板、KPM 模块管理与内置 NyaZygisk |
| **SukiSU Ultra（同源 3.x 兼容版本）** | ✅ 兼容 | 与 SukiSU Nova 共享签名；旧版本可能缺少部分新版 SUSFS / KPM 面板项 |
| **KOWX712/KernelSU（RKSU 管理器）** | ✅ 基础兼容 | 内核已内置签名白名单，支持 Root 授权与常规模块管理（不含 SukiSU 专属 SUSFS/KPM 面板） |
| **midori01/KernelSU 管理器** | ✅ 基础兼容 | 内核已内置签名白名单，支持 Root 授权与常规模块管理 |
| 原版 `tiann/KernelSU` / KernelSU Next / Magisk / APatch | ❌ 不原生支持 | 签名不在内置白名单且协议分叉，无法直接识别本内核 |

### 2. 推荐基础开关与状态核对
1. 打开 **SukiSU Nova 管理器**，确认主页显示 **`Built-in`**、SuSFS 版本与 Release 一致且 **`KPM`** 卡片可见。
2. 在设置中按需开启：**默认卸载模块**、**卸载模块（内核级）**；日常无需调试时可关闭 **ADB Root**。
3. 若需更新系统 OTA，可先通过 Fastboot 刷回附件中的 `boot-<代号>.zip` 官方原版内核，或按管理器指引保留 Root 更新。

### 3. 常见模块防冲突对照

| 功能域 | 常见冲突组合 | 建议做法 |
| :--- | :--- | :--- |
| **Zygisk** | `Zygisk Next` / `ReZygisk` 与 SukiSU 内置 Zygisk | **二选一**；使用独立 Zygisk 模块时请关闭 SukiSU 内置 Zygisk |
| **SUSFS 配置** | SukiSU Nova 内置 SUSFS 面板与独立 `susfs4ksu` 配置模块 | 优先使用管理器自带面板，勿在两处重复配置冲突项 |
| **Keystore / 密钥伪装** | `CustomMyKeymint` 与 `TrickyStore` 等同类模块 | **仅启用一个**，避免 Hook 互相覆盖导致失效 |

---

## 四、拓展新机型教程

本仓库将 **GKI 内核基线 (`profiles/`)** 与 **机型清单 (`config/devices.json`)** 解耦，按目标机型的内核版本分为以下两种接入方式：

### 1. 第一步：探测目标机型的代号与原厂内核版本
1. 确定目标机型的 **小米代号**（如 `houji`、`pudding`、`manet`）及最新国行稳定版全量 Recovery OTA 链接（可从 [XiaomiFirmwareUpdater/miui-updates-tracker](https://github.com/XiaomiFirmwareUpdater/miui-updates-tracker) 检索，并将域名替换为 `bkt-sgp-miui-ota-update-alisgp.oss-ap-southeast-1.aliyuncs.com`）。
2. 使用 `payload-dumper-rust`（通过 HTTP Range 仅拉取约 40 MB 的 `boot.img`，无需下载整包）与 `kptools-linux` 查看原厂内核版本：
   ```bash
   payload_dumper --partitions boot --out ./probe "<官方OTA直链>"
   cd probe && kptools-linux unpack boot.img
   strings kernel | grep -m1 "^Linux version "
   ```
3. 根据输出的 `Linux version X.Y.Z-androidNN-...` 判断归属：
   - 若为 `5.15.*-android13-*` → 归属 **`android13-5.15`**
   - 若为 `6.1.*-android14-*` → 归属 **`android14-6.1`**
   - 若为 `6.6.*-android15-*` → 归属 **`android15-6.6`**
   - 若为 `6.12.*-android16-*` → 归属 **`android16-6.12`**
   - 若最新系统已升至 `6.18.*-android17-*`（`susfs4ksu` 暂未支持），请先回溯检索该机型历史稳定版 ROM（例如 `OS3.x` / Android 16），找到最新仍停留在 `6.12` 或 `6.6` 的版本接入；若出厂即原生 `6.18` 无可用历史版，则暂登记至 `config/devices.json` 的 `pending_upstream` 数组。

### 2. 情况 A：归属已有 GKI 基线（推荐，只需修改 1 个文件）
在 [`config/devices.json`](config/devices.json) 的 `devices` 数组中添加一条记录即可（无需复制任何脚本，且不增加额外内核编译时长）：

```json
{
  "codename": "你的机型代号",
  "name": "机型展示名称（如 Xiaomi 16）",
  "series": "小米数字系列",
  "soc": "处理器型号（如 SM8850）",
  "profile": "android16-6.12",
  "rom_tag": "OS4.0.8.0.XXXXCNXM",
  "stock_ota_url": "https://bkt-sgp-miui-ota-update-alisgp.oss-ap-southeast-1.aliyuncs.com/OS4.0.8.0.XXXXCNXM/xxx-ota_full-....zip",
  "stock_kernel": "6.12.69-android16-6"
}
```

- `series`：填 `"小米数字系列"` 或 `"红米 K 系列"`（将自动归类到首页对应表格）。
- `note`（可选）：若因最新系统内核暂不支持而锁定历史支持版 ROM，可添加 `"note": "最新 OSx.x 已升至 6.18，当前编译支持最高历史版本"`，首页表格会自动标注 *(历史支持版)*。

### 3. 情况 B：接入全新 GKI 大版本（例如未来新增 `android17-6.18`）
当 `simonpunk/susfs4ksu` 新增对应分支后，只需在 `profiles/` 下新建目录 `profiles/<新基线名>/` 并添加 3 个文件：
1. **`profile.env`**：声明 `PROFILE_ID`、`PROFILE_TITLE`、`PROFILE_SUMMARY`、`KERNEL_MAJOR_MINOR`、`KERNEL_ANDROID_TAG`、`MANIFEST_BRANCH`、`KERNEL_COMMIT`、`SUSFS_BRANCH`、`SUSFS_COMMIT`、`SUKISU_*` 等字段（可复制 `profiles/android16-6.12/profile.env` 修改）。
2. **`integrate.sh`**：将 SukiSU Nova、对应 `susfs4ksu` 分支补丁及 Kconfig 集成到 AOSP 源码树（参考 `profiles/android15-6.6/integrate.sh` 或 `profiles/android16-6.12/integrate.sh`）。
3. **`build.sh`**：编写该 AOSP 版本对应的 `tools/bazel build` 命令与 `.config` / `Image` 符号校验逻辑。
4. 在 `config/devices.json` 中将对应新机型的 `"profile"` 字段指向该 `<新基线名>`。

### 4. 本地校验与触发编译
修改完成后，执行以下命令校验配置与自动刷新首页表格：
```bash
# 1. 校验 OTA 链接可达性（应返回 200）
curl -fsSLI -o /dev/null -w "%{http_code}\n" "<你的 stock_ota_url>"

# 2. 校验机型能被正确识别并刷新 README 导航表
python3 scripts/check_updates.py list-profile-devices --profile android16-6.12
python3 scripts/check_updates.py render-readme
```
提交推送后，前往 GitHub **Actions → 构建全系列 GKI 内核 → Run workflow**，在 `profiles` 中填入对应基线（如 `android16-6.12`），`devices` 填入新机型代号（或 `all`）即可验证编译与打包。
