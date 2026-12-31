# Redmi / Xiaomi GKI 内核统一构建仓库

统一管理多款 Redmi / Xiaomi 机型的 GKI 内核自动编译与发布，内置 **SukiSU Nova (Built-in)**、**SUSFS** 与 **KPM** 支持。

---

## 一、支持机型与最新下载

> 下表由自动更新流水线在每次编译校验通过后自动刷新；每个机型默认保留最近 **3 个** Release 版本便于回退。

<!-- DEVICE_TABLE_START -->
| 机型 | 代号 | GKI 内核基线 | ROM 基线 | SukiSU Nova | SUSFS | 最新下载 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Redmi K70 Pro** | `manet` | `6.1.157-android14-11` | `OS4.0.4.0.XNMCNXM` | `v3.0.1` (`c776d8ab`) | `v2.4.0` (`46a45be8`) | [`manet-v6.1.157-sukisu3.0.1-susfs2.4.0-kpm-20261231`](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/manet-v6.1.157-sukisu3.0.1-susfs2.4.0-kpm-20261231) |
| **REDMI K90 Pro Max** | `myron` | `6.12.69-android16-6` | `OS4.0.8.0.XPMCNXM` | `v3.0.1` (`c776d8ab`) | `v2.4.0` (`6f9e0f80`) | [`myron-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20261231-c776d8ab`](https://github.com/yanhuo218/redmi-gki-kernel/releases/tag/myron-v6.12.69-sukisu3.0.1-susfs2.4.0-kpm-20261231-c776d8ab) |
<!-- DEVICE_TABLE_END -->

---

## 二、产物说明与刷入方法

进入对应机型的 **Release 页面**，在 **Assets** 中按需下载：

| 文件名 | 用途 | 适用场景 |
| :--- | :--- | :--- |
| `AnyKernel3-*-KPM.zip` | **卡刷包（推荐）** | 已有 Root（SukiSU Nova 管理器）或第三方 Recovery（TWRP / OrangeFox）直接刷入 |
| `AnyKernel3-*-noKPM.zip` | 无 KPM 卡刷备用包 | 不需要 KPM 或排查问题时使用 |
| `boot-KPM-fixed-*.img.zip` | **Fastboot 线刷 `boot.img`** | 解压后直接 `fastboot flash boot`，适合首次刷入或救砖一步到位 |
| `boot-stock-*.img.zip` | 官方原版 `boot.img` | 救砖还原、OTA 更新前恢复官方内核 |
| `Image-kpm-fixed` | KPM 修补后裸内核 | 供高级用户自行解包重打包使用 |
| `SHA256SUMS.txt` | 完整性校验值 | 刷入前核对文件是否完整 |

### 1. AnyKernel3 卡刷（推荐）
1. 备份当前可用的原版 `boot.img`。
2. 在 **SukiSU Nova 管理器**（匹配 Release 说明中的版本及以上）或第三方 Recovery 中选择下载好的 `AnyKernel3-*-KPM.zip` 刷入。
3. 重启后打开 SukiSU Nova 管理器，确认工作模式为 **`Built-in`**、SuSFS 状态正常，且主页出现 **`KPM`** 卡片。

### 2. Fastboot 线刷 / 黑屏救砖
1. 关机或黑屏状态下，长按 **电源键 + 音量减键** 10～15 秒进入 Fastboot 界面。
2. 连接电脑，解压对应机型的 `.img.zip` 后执行：
   ```bash
   # 直接刷入修复版 KPM 内核
   fastboot flash boot boot-KPM-fixed.img
   fastboot reboot

   # 或刷回官方原版内核救砖
   fastboot flash boot boot-stock-<ROM_TAG>.img
   fastboot reboot
   ```

---

## 三、刷入后基础参考

> 本仓库仅提供内核与刷机包，不包含完整的隐藏环境教程，以下仅为刷入后的基础参数与防冲突参考。

1. **SukiSU Nova 常用开关**
   - 可按需开启：**默认卸载模块**、**卸载模块（内核级）**。
   - **Zygisk 防冲突**：若已使用 `Zygisk Next` / `ReZygisk`，请关闭 SukiSU 的**内置 Zygisk**。
   - **SUSFS 防冲突**：SukiSU Nova 管理器已自带 SUSFS 配置面板，勿与独立 `susfs4ksu` 配置模块重复配置冲突项。
   - **Keystore 防冲突**：同类模块（如 `CustomMyKeymint` 与 `TrickyStore`）不要同时启用。
2. **各机型原厂内核版本信息参考**
   - **Redmi K70 Pro (`manet`, `OS4.0.4.0.XNMCNXM`)**
     - `uname release`：`6.1.157-android14-11-g14047afecd8b-ab16012876`
     - `uname version`：`#1 SMP PREEMPT Tue Aug  4 11:44:32 UTC 2026`（`Aug` 与 `4` 之间为两个空格）
   - **REDMI K90 Pro Max (`myron`, `OS4.0.8.0.XPMCNXM`)**
     - `uname release`：`6.12.69-android16-6-g43b5ab7e247d-abogki561813157-4k`
     - `uname version`：`#1 SMP PREEMPT Tue Sep  8 15:08:49 UTC 2026`（`Sep` 与 `8` 之间为两个空格）

---

## 四、自动更新与新增机型指南

### 1. 自动版本检索与矩阵编译
- 定时工作流 `.github/workflows/auto-update.yml` 每天北京时间 **10:00** 自动扫描 `devices/*/device.env`，一次拉取上游 **SukiSU Nova** 与各分支 **SUSFS** 状态。
- 仅对有更新的机型通过矩阵并行编译（`fail-fast: false`，单台失败不影响其他机型）；编译与 KPM 校验通过后按机型发布独立 Release、自动清理超出保留数（默认 3 个）的旧 Release，并统一提交更新对应 `device.env` 与上方下载导航表。
- 也可在 Actions 页面手动运行 `.github/workflows/build-kernel.yml`，选择单个机型或 `all`，填入 `latest` 直接拉取上游最新源码编译。

### 2. 扩展新机型
- **同 GKI 大版本（如 `android14-6.1`、`android16-6.12`）**：复制任意一份 `devices/<codename>/device.env` 到 `devices/<新机型代号>/device.env` 并填写机型与基线字段即可，无需复制脚本或修改工作流。
- **新 GKI 大版本（如 `android15-6.6`）**：在 `profiles/<新profile>/` 下新增 `integrate.sh` 与 `build.sh`，并在对应机型的 `device.env` 中指向该 `KERNEL_PROFILE`。
