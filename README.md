# 小米数字系列 & 红米 K 系列 GKI 内核统一构建仓库

统一覆盖 **小米数字系列（Xiaomi 13 / 14 / 15 / 17 全系）** 与 **红米 K 系列（Redmi K60 / K70 / K80 / K90 / K100 Pro 全系）** 共 **29 款** 可编译机型，内置 **SukiSU Nova (Built-in)**、**SUSFS** 与 **KPM** 支持。

采用 **「4 条 GKI 内核基线并行编译 → 全系 29 款机型批量重打包官方 `boot.img`」** 架构，每次更新仅发布最多 4 条清晰 Release，每条 Release 内均提供该基线全机型通用的 AnyKernel3 卡刷包及各机型专属 Fastboot 线刷 `boot.img`。

---

## 一、支持机型与最新下载导航

> 下表由自动更新流水线在每次编译校验通过后自动刷新；每条 GKI 基线默认保留最近 **3 个** Release 版本便于回退。

<!-- DEVICE_TABLE_START -->
### 1. GKI 内核基线总览（4 条基线覆盖全系 29 款机型）

| GKI 基线 | 内核版本 | 覆盖机型数 | SukiSU Nova | SUSFS | 最新 Release（含通用卡刷包 + 各机型线刷包） |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **`android16-6.12`** | `6.12.69-android16-6` | 9 | `v3.0.1` (`c776d8ab`) | `v2.4.0` (`6f9e0f80`) | [`android16-6.12-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20261231`](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android16-6.12-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **`android15-6.6`** | `6.6.118-android15-8` | 7 | `v3.0.1` (`c776d8ab`) | `v2.4.0` (`51df29b7`) | [`android15-6.6-v6.6.118-sukisu3.0.1-susfs2.4.0-kpm-20261231`](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android15-6.6-v6.6.118-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **`android14-6.1`** | `6.1.157-android14-11` | 7 | `v3.0.1` (`c776d8ab`) | `v2.4.0` (`46a45be8`) | [`android14-6.1-v6.1.157-sukisu3.0.1-susfs2.4.0-kpm-20261231`](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android14-6.1-v6.1.157-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **`android13-5.15`** | `5.15.197-android13-8` | 6 | `v3.0.1` (`c776d8ab`) | `v2.4.0` (`35502a89`) | [待首次发布](https://github.com/yanhuo218/redmi-gki-kernel/releases) |

### 小米数字系列（共 14 款）

| 机型 | 代号 | 所属 GKI 基线 | 最新国行 ROM 基线 | 对应 Fastboot 线刷包 | 最新下载 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Xiaomi 17** | `pudding` | `android16-6.12` | `OS4.0.8.0.XPCCNXM` | `boot-KPM-fixed-pudding-OS4.0.8.0.XPCCNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android16-6.12-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Xiaomi 17 Pro** | `pandora` | `android16-6.12` | `OS4.0.10.0.XBLCNXM` | `boot-KPM-fixed-pandora-OS4.0.10.0.XBLCNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android16-6.12-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Xiaomi 17 Pro Max** | `popsicle` | `android16-6.12` | `OS4.0.10.0.XPBCNXM` | `boot-KPM-fixed-popsicle-OS4.0.10.0.XPBCNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android16-6.12-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Xiaomi 17 Ultra** | `nezha` | `android16-6.12` | `OS4.0.9.0.XPACNXM` | `boot-KPM-fixed-nezha-OS4.0.9.0.XPACNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android16-6.12-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Xiaomi 17 Max** | `byron` | `android16-6.12` | `OS4.0.5.0.XAFCNXM` | `boot-KPM-fixed-byron-OS4.0.5.0.XAFCNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android16-6.12-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Xiaomi 15** | `dada` | `android15-6.6` | `OS4.0.5.0.XOCCNXM` | `boot-KPM-fixed-dada-OS4.0.5.0.XOCCNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android15-6.6-v6.6.118-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Xiaomi 15 Pro** | `haotian` | `android15-6.6` | `OS4.0.5.0.XOBCNXM` | `boot-KPM-fixed-haotian-OS4.0.5.0.XOBCNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android15-6.6-v6.6.118-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Xiaomi 15 Ultra** | `xuanyuan` | `android15-6.6` | `OS4.0.5.0.XOACNXM` | `boot-KPM-fixed-xuanyuan-OS4.0.5.0.XOACNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android15-6.6-v6.6.118-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Xiaomi 14** | `houji` | `android14-6.1` | `OS4.0.2.0.XNCCNXM` | `boot-KPM-fixed-houji-OS4.0.2.0.XNCCNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android14-6.1-v6.1.157-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Xiaomi 14 Pro / Ti** | `shennong` | `android14-6.1` | `OS4.0.2.0.XNBCNXM` | `boot-KPM-fixed-shennong-OS4.0.2.0.XNBCNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android14-6.1-v6.1.157-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Xiaomi 14 Ultra** | `aurora` | `android14-6.1` | `OS4.0.2.0.XNACNXM` | `boot-KPM-fixed-aurora-OS4.0.2.0.XNACNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android14-6.1-v6.1.157-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Xiaomi 13** | `fuxi` | `android13-5.15` | `OS4.0.3.0.XMCCNXM` | `boot-KPM-fixed-fuxi-OS4.0.3.0.XMCCNXM.img.zip` | [Releases](https://github.com/yanhuo218/redmi-gki-kernel/releases) |
| **Xiaomi 13 Pro** | `nuwa` | `android13-5.15` | `OS4.0.2.0.XMBCNXM` | `boot-KPM-fixed-nuwa-OS4.0.2.0.XMBCNXM.img.zip` | [Releases](https://github.com/yanhuo218/redmi-gki-kernel/releases) |
| **Xiaomi 13 Ultra** | `ishtar` | `android13-5.15` | `OS4.0.2.0.XMACNXM` | `boot-KPM-fixed-ishtar-OS4.0.2.0.XMACNXM.img.zip` | [Releases](https://github.com/yanhuo218/redmi-gki-kernel/releases) |

### 红米 K 系列（共 15 款）

| 机型 | 代号 | 所属 GKI 基线 | 最新国行 ROM 基线 | 对应 Fastboot 线刷包 | 最新下载 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **REDMI K100 Pro** | `athens` | `android16-6.12` | `OS4.0.100.4.XPICNXM` | `boot-KPM-fixed-athens-OS4.0.100.4.XPICNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android16-6.12-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **REDMI K100 Pro Max** | `songyuan` | `android16-6.12` | `OS4.0.100.4.XGNCNXM` | `boot-KPM-fixed-songyuan-OS4.0.100.4.XGNCNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android16-6.12-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **REDMI K90 Pro Max** | `myron` | `android16-6.12` | `OS4.0.8.0.XPMCNXM` | `boot-KPM-fixed-myron-OS4.0.8.0.XPMCNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android16-6.12-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **REDMI K90 Max** | `prague` | `android16-6.12` | `OS4.0.7.0.XAACNXM` | `boot-KPM-fixed-prague-OS4.0.7.0.XAACNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android16-6.12-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **REDMI K90** | `annibale` | `android15-6.6` | `OS4.0.7.0.XPKCNXM` | `boot-KPM-fixed-annibale-OS4.0.7.0.XPKCNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android15-6.6-v6.6.118-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **REDMI K90 至尊版** | `warsaw` | `android15-6.6` | `OS4.0.100.1.XHPCNXM` | `boot-KPM-fixed-warsaw-OS4.0.100.1.XHPCNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android15-6.6-v6.6.118-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **REDMI K80 Pro** | `miro` | `android15-6.6` | `OS4.0.4.0.XOMCNXM` | `boot-KPM-fixed-miro-OS4.0.4.0.XOMCNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android15-6.6-v6.6.118-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **REDMI K80 至尊版** | `dali` | `android15-6.6` | `OS4.0.4.0.XONCNXM` | `boot-KPM-fixed-dali-OS4.0.4.0.XONCNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android15-6.6-v6.6.118-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **REDMI K80** | `zorn` | `android14-6.1` | `OS4.0.5.0.XOKCNXM` | `boot-KPM-fixed-zorn-OS4.0.5.0.XOKCNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android14-6.1-v6.1.157-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Redmi K70 Pro** | `manet` | `android14-6.1` | `OS4.0.4.0.XNMCNXM` | `boot-KPM-fixed-manet-OS4.0.4.0.XNMCNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android14-6.1-v6.1.157-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Redmi K70 至尊版** | `rothko` | `android14-6.1` | `OS4.0.2.0.XNNCNXM` | `boot-KPM-fixed-rothko-OS4.0.2.0.XNNCNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android14-6.1-v6.1.157-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Redmi K70E** | `duchamp` | `android14-6.1` | `OS4.0.1.0.XNLCNXM` | `boot-KPM-fixed-duchamp-OS4.0.1.0.XNLCNXM.img.zip` | [直达 Release](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/android14-6.1-v6.1.157-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **Redmi K70** | `vermeer` | `android13-5.15` | `OS4.0.2.0.XNKCNXM` | `boot-KPM-fixed-vermeer-OS4.0.2.0.XNKCNXM.img.zip` | [Releases](https://github.com/yanhuo218/redmi-gki-kernel/releases) |
| **Redmi K60 Pro** | `socrates` | `android13-5.15` | `OS3.0.305.0.WMKCNXM` | `boot-KPM-fixed-socrates-OS3.0.305.0.WMKCNXM.img.zip` | [Releases](https://github.com/yanhuo218/redmi-gki-kernel/releases) |
| **Redmi K60 至尊版** | `corot` | `android13-5.15` | `OS4.0.3.0.XMLCNXM` | `boot-KPM-fixed-corot-OS4.0.3.0.XMLCNXM.img.zip` | [Releases](https://github.com/yanhuo218/redmi-gki-kernel/releases) |

### 暂待上游 `susfs4ksu` 支持 `android17-6.18` 的机型（5 款）

| 机型 | 代号 | 当前国行 ROM | 原厂内核版本 | 状态说明 |
| :--- | :--- | :--- | :--- | :--- |
| **Xiaomi 18** | `venice` | `OS4.0.100.1.XEQCNXM` | `6.18.21-android17-5` | 等待 susfs4ksu 新增 gki-android17-6.18 分支 |
| **Xiaomi 18 Pro** | `hongkong` | `OS4.0.100.4.XFRCNXM` | `6.18.21-android17-5` | 等待 susfs4ksu 新增 gki-android17-6.18 分支 |
| **Xiaomi 18 Pro Max** | `madrid` | `OS4.0.100.4.XEOCNXM` | `6.18.21-android17-5` | 等待 susfs4ksu 新增 gki-android17-6.18 分支 |
| **Xiaomi 18 Fold** | `lhasa` | `OS4.0.100.1.XPNCNXM` | `6.18.21-android17-5` | 等待 susfs4ksu 新增 gki-android17-6.18 分支 |
| **Xiaomi 15S Pro** | `dijun` | `OS4.0.6.0.XODCNXM` | `6.18.21-android17-5` | 等待 susfs4ksu 新增 gki-android17-6.18 分支 |
<!-- DEVICE_TABLE_END -->

---

## 二、产物说明与刷入方法

根据上方表格进入所属 GKI 基线的 **Release 页面**，在 **Assets** 中按需下载：

| 文件名 | 用途 | 适用场景 |
| :--- | :--- | :--- |
| `AnyKernel3-<profile>-*-KPM.zip` | **通用卡刷包（推荐）** | 该 GKI 基线下所有机型通用，在 SukiSU Nova 管理器或第三方 Recovery（TWRP / OrangeFox）中直接刷入 |
| `AnyKernel3-<profile>-*-noKPM.zip` | 无 KPM 通用备用卡刷包 | 不需要 KPM 或排查问题时使用 |
| `boot-KPM-fixed-<代号>-<ROM>.img.zip` | **机型专属 Fastboot 线刷 `boot.img`** | 解压后直接 `fastboot flash boot`，适合首次刷入或救砖一步到位 |
| `boot-stock-<代号>-<ROM>.img.zip` | 机型官方原版 `boot.img` | 救砖还原、OTA 更新前恢复官方内核 |
| `Image-kpm-fixed` | KPM 修补后裸内核 | 供高级用户自行解包重打包使用 |
| `SHA256SUMS.txt` | 完整性校验值 | 刷入前核对文件完整性 |

### 1. AnyKernel3 卡刷（推荐）
1. 备份当前可用的原版 `boot.img`。
2. 在 **SukiSU Nova 管理器**（匹配对应 Release 说明中的版本及以上）或第三方 Recovery 中选择对应 GKI 基线的 `AnyKernel3-*-KPM.zip` 刷入。
3. 重启后打开 SukiSU Nova 管理器，确认工作模式为 **`Built-in`**、SuSFS 状态正常，且主页出现 **`KPM`** 卡片。

### 2. Fastboot 线刷 / 黑屏救砖
1. 关机或黑屏状态下，长按 **电源键 + 音量减键** 10～15 秒进入 Fastboot 界面。
2. 连接电脑，解压对应机型代号与 ROM 版本的 `.img.zip` 后执行：
   ```bash
   # 直接刷入修复版 KPM 内核
   fastboot flash boot boot-KPM-fixed-<代号>-<ROM>.img
   fastboot reboot

   # 或刷回官方原版内核救砖
   fastboot flash boot boot-stock-<代号>-<ROM>.img
   fastboot reboot
   ```

---

## 三、刷入后基础参考

> 本仓库仅提供内核与刷机包，不包含完整的隐藏环境教程，以下仅为刷入后的防冲突参考。

- **Zygisk 防冲突**：若已使用 `Zygisk Next` / `ReZygisk`，请关闭 SukiSU 的**内置 Zygisk**。
- **SUSFS 防冲突**：SukiSU Nova 管理器已自带 SUSFS 配置面板，勿与独立 `susfs4ksu` 配置模块重复配置冲突项。
- **Keystore 防冲突**：同类模块（如 `CustomMyKeymint` 与 `TrickyStore`）不要同时启用。

---

## 四、自动更新与扩展新机型

- **无人值守自动更新**：定时工作流 `.github/workflows/auto-update.yml` 每天北京时间 **10:00** 自动扫描 4 条 `profiles/*/profile.env`，检测到 **SukiSU Nova** 或对应分支 **SUSFS** 有新提交/新版本时自动并行编译、校验、发布新版 Release，并回写基线与刷新上方 29 机型导航表；编译失败时保留原基线并自动提 Issue 告警。
- **手动触发**：可在 Actions 页面运行 `.github/workflows/build-kernel.yml`，自由指定单个或多个 `profiles`，以及可选 `devices` 过滤与 `latest` 参数。
- **新增同 GKI 基线机型**：只需在 `config/devices.json` 中追加一条机型记录（代号、名称、所属 `profile`、国行 `rom_tag` 与官方 `stock_ota_url`）即可，**不增加任何内核编译耗时**。
