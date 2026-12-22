<a href="https://yiclaude.cc/">
<picture>
  <source media="(max-width: 1011px) and (prefers-reduced-motion: reduce)" srcset="./assets/hero-mobile-still.svg?v=072e648a">
  <source media="(max-width: 1011px)" srcset="./assets/hero-mobile.svg?v=ce5e3dce">
  <source media="(prefers-reduced-motion: reduce)" srcset="./assets/hero-still.svg?v=9f7ff775">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg?v=d630bb88">
  <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg?v=cc266c32">
  <img src="./assets/hero-light.svg?v=cc266c32" width="100%" alt="Rongyi，独立开发者，YIClaude 作者的工作台示意。左边是 YIClaude 本地原生隔离舱主机；中间的显示器里是 DSH Usage 用量趋势页的运行截图（夹具数据）；右边是一块示意电路板，背后立着三张历史原型照片，代表 Hardware Lab 的 22 个公开软硬件原型。">
</picture>
</a>

<div align="center">
  <a href="https://yiclaude.cc/"><img src="./assets/badge-yiclaude.svg?v=342be4b6" height="36" alt="访问 YIClaude 官网"></a>
  &nbsp;&nbsp;
  <a href="https://rongyishuaige7.github.io/"><img src="./assets/badge-studio.svg?v=7b53b30d" height="36" alt="访问个人主页"></a>
  &nbsp;&nbsp;
  <a href="https://x.com/UltraOfAI7"><img src="./assets/badge-x.svg?v=5cc3348d" height="36" alt="关注 X @UltraOfAI7"></a>
</div>

<picture>
  <source media="(max-width: 1011px)" srcset="./assets/divider-isolate-mobile.svg?v=1dcb8144">
  <img src="./assets/divider-isolate.svg?v=cf2673b2" width="100%" alt="">
</picture>

## `// 01 ISOLATE` YIClaude 与 Claude 工具链

### [YIClaude](https://yiclaude.cc/) · 本地原生 Claude 隔离工作台

<a href="https://yiclaude.cc/">
<picture>
  <source media="(max-width: 1011px) and (prefers-reduced-motion: reduce)" srcset="./assets/yiclaude-arch-mobile-still.svg?v=f4466e88">
  <source media="(max-width: 1011px)" srcset="./assets/yiclaude-arch-mobile.svg?v=25c9c86d">
  <source media="(prefers-reduced-motion: reduce)" srcset="./assets/yiclaude-arch-still.svg?v=41a1d197">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/yiclaude-arch-dark.svg?v=ffbf3647">
  <source media="(prefers-color-scheme: light)" srcset="./assets/yiclaude-arch-light.svg?v=9841c299">
  <img src="./assets/yiclaude-arch-light.svg?v=9841c299" width="100%" alt="YIClaude 本地原生隔离架构示意：本地源码与项目保留在宿主机磁盘，经 macOS Seatbelt 或 Windows WSL2+Bubblewrap 隔离舱运行，通过硬件指纹与遥测隔离、Fail-Closed 静态住宅出口直连 Anthropic，并支持 CLI 与宿主机真实 GPU 渲染的隔离浏览器。">
</picture>
</a>

<sub>架构示意，非界面截图。YIClaude 为独立工具，与 Anthropic 无官方隶属关系。</sub>

**面向 macOS 与 Windows 开发者的 Claude 本地原生隔离工作台，告别重型虚拟机与海外 VPS 代码托管，把源码 100% 留在本地磁盘。**

| 维度 | 架构事实 |
|:--|:--|
| 系统级隔离 | macOS 采用原生 Seatbelt 内核沙箱，Windows 采用 WSL2 + Bubblewrap 轻量隔离舱，零重型 VM 开销 |
| 网络与出口 | 独享静态住宅 ISP 出口，Fail-Closed 出口异常毫秒级断流，零直连回落与 DNS 泄漏 |
| 隐私与体验 | 隔离宿主机硬件标识与 15 项非必要遥测；同时覆盖 Claude Code CLI 与宿主机真实 GPU 渲染的隔离浏览器 |
| 公开边界 | 工作台客户端为核心闭源产品，架构说明与公开文档见官网；配套本地环境诊断工具完全开源 |

<div align="center">
  <a href="https://yiclaude.cc/guide"><img src="./assets/badge-guide.svg?v=8ce816c3" height="36" alt="查看本地原生隔离与 VPS 代理架构对比指南"></a>
</div>

### [claude-env-check](https://github.com/rongyishuaige7/claude-env-check) · 开源免费环境体检 CLI

轻量、零依赖、全程只读的 Claude 网页版、桌面端与 Claude Code 本地网络与环境防封体检工具。不修改系统配置，不读取 Cookie、Token 或历史记录，一键生成 0-100 健康分报告卡，排查真实出口归属、IPv6 双栈泄露与 Web/API 分流分裂。

```bash
# macOS / Linux 一键体检（无需安装 Node.js，默认自动遮罩公网 IP）
curl -fsSL https://raw.githubusercontent.com/rongyishuaige7/claude-env-check/main/check.sh | bash

# Windows PowerShell
irm https://raw.githubusercontent.com/rongyishuaige7/claude-env-check/main/check.ps1 | iex

# Node.js 20+（支持 --en / --json）
npx -y claude-env-check
```

`Node.js` `Zero-Dependency` `Read-Only` `CLI` | [npm: claude-env-check](https://www.npmjs.com/package/claude-env-check) | MIT

<picture>
  <source media="(max-width: 1011px)" srcset="./assets/divider-tools-mobile.svg?v=f7205903">
  <img src="./assets/divider-tools.svg?v=ce0dffb4" width="100%" alt="">
</picture>

## `// 02 TOOLS` AI 开发工具与原生系统软件

### [DSH Usage](https://github.com/rongyishuaige7/dsh-stats)

<a href="https://github.com/rongyishuaige7/dsh-stats">
<picture>
  <source media="(max-width: 1011px) and (prefers-reduced-motion: reduce)" srcset="./assets/dsh-card-mobile-still.svg?v=ce892705">
  <source media="(max-width: 1011px)" srcset="./assets/dsh-card-mobile.svg?v=5ec018e9">
  <source media="(prefers-reduced-motion: reduce)" srcset="./assets/dsh-card-still.svg?v=04264841">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dsh-card-dark.svg?v=f3ac57f0">
  <source media="(prefers-color-scheme: light)" srcset="./assets/dsh-card-light.svg?v=577ee0ef">
  <img src="./assets/dsh-card-light.svg?v=577ee0ef" width="100%" alt="DSH Usage：DeepSeek Harness 用量插件，按项目统计 Token、开发时长和预估费用，另含账户余额查询。功能示意，非产品截图：会话记录按项目归集，形成用量柱和开发时间线。项目总览可导出 CSV/JSON，趋势可选近 7 / 30 / 90 天。npm 数值与统计日期见下方每日快照。">
</picture>
</a>

<!-- npm-snapshot:start -->
npm 每日快照：近 30 天下载 **3,892** · 最新版 **v0.7.1** · 已发布 **102** 个版本。
下载统计截至 **2026-12-21** · [刷新结果](https://github.com/rongyishuaige7/rongyishuaige7/actions/workflows/refresh-npm-card.yml)
<!-- npm-snapshot:end -->

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dsh-timeline-dark.png?v=22712571">
  <source media="(prefers-color-scheme: light)" srcset="./assets/dsh-timeline-light.png?v=59ef2d3d">
  <img src="./assets/dsh-timeline-light.png?v=59ef2d3d" width="100%" alt="DSH Usage 开发时间线界面：每半小时的 Token 柱与按项目排列的会话泳道">
</picture>

<sub>真实运行界面，夹具数据，项目名为占位；图中为 Token 模式。切换到费用时按公开 API 计价规则推算，最终以 Provider 账单为准。</sub>

### 精选开源项目

- **[DSH Team Kanban](https://github.com/rongyishuaige7/dsh-team-kanban)** DeepSeek Harness 多智能体协作活体看板：三列流转、依赖 DAG 与队友运行态实时可视化，直接消费原生 `agentTeam` 投影。`DSH Plugin` `Multi-Agent` | [CI 构建通过](https://github.com/rongyishuaige7/dsh-team-kanban/actions/runs/44996043780) | MIT
- **[Tech Mentor Studio](https://github.com/rongyishuaige7/tech-mentor-studio)** 本地优先工作台：读仓库、提交和未提交改动，按架构意图、流转图、源码解剖、暗坑排查四个阶段带读，回答里的行号可直接跳回对应源码。`Node.js` `Express` `本地优先` | [CI 与浏览器回归通过](https://github.com/rongyishuaige7/tech-mentor-studio/actions/runs/40997788316) | MIT
- **[Memory Monitor](https://github.com/rongyishuaige7/macos-memory-monitor)** Apple Silicon 原生 SwiftUI 内存监视器：菜单栏常驻加独立主窗口，支持按应用归因分组、24 小时历史曲线、内存压力观察与受保护的安全清理。`Swift` `SwiftUI` `macOS` | MIT
- **[Problem Solution Recorder](https://github.com/rongyishuaige7/problem-solution-recorder-oss)** 把排障过程保存成可检索的 Markdown，同时生成人读索引与 AI 索引，兼容 Codex、Claude、Cursor 等 Agent。`Agent Skill` `Markdown` | [v0.2.0 正式发布](https://github.com/rongyishuaige7/problem-solution-recorder-oss/releases/tag/v0.2.0) | [Skill 验证通过](https://github.com/rongyishuaige7/problem-solution-recorder-oss/actions/runs/40901602644) | MIT

<details>
<summary><b><code>// MORE TOOLS</code></b> 更多桌面与实验工具</summary>
<br>

- **[DevFlow Recorder](https://github.com/rongyishuaige7/devflow-recorder)** 在 GNOME Wayland 上记录窗口焦点变化，生成保存在本机的工作时间线。`Rust` `Tauri` `SQLite` | [Web 单元测试与前端构建通过](https://github.com/rongyishuaige7/devflow-recorder/actions/runs/29339471902) | MIT
- **[Desktop Pet](https://github.com/rongyishuaige7/pet-desktop-tauri)** Linux/macOS 桌面宠物原型：导入本地动作帧包，React 提供设置界面，Rust 通过 GTK/AppKit 创建透明置顶窗口。`Tauri` `Rust` | [Web 测试、前端构建与 Rust 检查通过](https://github.com/rongyishuaige7/pet-desktop-tauri/actions/runs/40907698908) | MIT
- **[宁缺](https://github.com/rongyishuaige7/ningque)** 一份持续发布品味裁决的独立审美公报。产品由 Codex 独立构思、设计与开发；我负责审查、授权和发布渠道。`Codex` `GitHub Pages`

</details>

<picture>
  <source media="(max-width: 1011px)" srcset="./assets/divider-lab-mobile.svg?v=96a292fb">
  <img src="./assets/divider-lab.svg?v=d11c6f34" width="100%" alt="">
</picture>

## `// 03 LAB & ARCHIVE` 硬件实验室与过往探索

<a href="https://github.com/rongyishuaige7/YI-Hardware-Lab">
<picture>
  <source media="(max-width: 1011px) and (prefers-reduced-motion: reduce)" srcset="./assets/hardware-strip-mobile-still.svg?v=a305a4ab">
  <source media="(max-width: 1011px)" srcset="./assets/hardware-strip-mobile.svg?v=b6cc579f">
  <source media="(prefers-reduced-motion: reduce)" srcset="./assets/hardware-strip-still.svg?v=3d01ea26">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/hardware-strip-dark.svg?v=cdd41c89">
  <source media="(prefers-color-scheme: light)" srcset="./assets/hardware-strip-light.svg?v=1b3c7aa0">
  <img src="./assets/hardware-strip-light.svg?v=1b3c7aa0" width="100%" alt="Hardware Lab 电路走线示意：传感器信号汇入中间芯片，再依次点亮右侧红、黄、绿三颗 LED。">
</picture>
</a>

完整的 **22 个公开硬件项目**统一收录在 [YI-Hardware-Lab](https://github.com/rongyishuaige7/YI-Hardware-Lab)：ESP32 15 个、STM32 3 个、树莓派 3 个、Arduino 1 个，每个仓库附固定配置下的构建证据、公开资料与实际使用边界。[索引与公开证据校验通过](https://github.com/rongyishuaige7/YI-Hardware-Lab/actions/runs/39606815032)。

<p align="center">
  <a href="https://github.com/rongyishuaige7/esp32-s3-multimodal-smart-pot"><img src="./assets/photo-smart-pot.webp?v=963a0331" width="32%" alt="多模态智能花盆的历史原型照片：手机 App、本地彩屏与灌溉装置。"></a>
  <a href="https://github.com/rongyishuaige7/adaptive-traffic-signal-system"><img src="./assets/photo-traffic-signal.webp?v=4443c954" width="32%" alt="车流自适应交通信号的历史桌面模型照片：PCB 上有信号灯、OLED 和 ESP32-CAM。"></a>
  <a href="https://github.com/rongyishuaige7/esp32-s3-health-voice-terminal"><img src="./assets/photo-voice-terminal.webp?v=2ef1f084" width="32%" alt="健康科普语音终端的历史原型照片：面包板、圆形屏和扬声器。"></a>
</p>

<sub>历史原型照片，取自各项目公开仓库：智能花盆（未注明日期）、交通信号（2026-05-14）、语音终端（2026-04-26）。</sub>

- **过往探索 · [Yi盘](https://github.com/rongyishuaige7/yipan-showcase)**：装在 U 盘里的随身 AI 工作台（受控内测），公开产品事实、已知限制与工程复盘。

<div align="center">
  <a href="https://github.com/rongyishuaige7/YI-Hardware-Lab"><img src="./assets/badge-hardware.svg?v=1a22d45b" height="36" alt="查看 Hardware Lab 硬件项目索引"></a>
</div>

---

<details>
<summary><b><code>// ENGLISH OVERVIEW</code></b></summary>
<br>

**YIClaude:** a local-first isolated Claude workbench for macOS and Windows (`https://yiclaude.cc/`). Source code stays 100% on local disk inside native Seatbelt or WSL2 + Bubblewrap sandboxes with hardware fingerprint isolation, Fail-Closed dedicated residential egress, Claude Code CLI support, and a host-GPU isolated browser. **claude-env-check:** a zero-dependency, read-only CLI auditing Claude Web, Desktop, and Claude Code proxy, IPv6, and DNS risks (`npx -y claude-env-check`). **Tools & Apps:** `dsh-stats`, `dsh-team-kanban`, `tech-mentor-studio`, `macos-memory-monitor`, and `problem-solution-recorder-oss`. **Hardware Lab:** 22 public hardware prototypes across ESP32, STM32, Raspberry Pi, and Arduino, plus the earlier portable workspace showcase (`yipan-showcase`).

</details>

---

<picture>
  <source media="(max-width: 1011px) and (prefers-reduced-motion: reduce)" srcset="./assets/terminal-mobile-still.svg?v=3bebf8d6">
  <source media="(max-width: 1011px)" srcset="./assets/terminal-mobile.svg?v=f2e452a7">
  <source media="(prefers-reduced-motion: reduce)" srcset="./assets/terminal-still.svg?v=43228a01">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/terminal-dark.svg?v=7b7273e1">
  <source media="(prefers-color-scheme: light)" srcset="./assets/terminal-light.svg?v=12cea9ff">
  <img src="./assets/terminal-light.svg?v=12cea9ff" width="100%" alt="终端签名：输入 ./ship --isolate --tools --lab，输出 YIClaude 原生隔离、claude-env-check + DSH、Hardware Lab 22 个原型，随后重新输入。">
</picture>

<div align="center">
  <strong>Rongyi Studio</strong>
  <br><br>
  <a href="https://yiclaude.cc/"><strong>YIClaude</strong></a>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="https://rongyishuaige7.github.io/"><strong>个人主页</strong></a>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="https://x.com/UltraOfAI7"><strong>X (@UltraOfAI7)</strong></a>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="https://github.com/rongyishuaige7?tab=repositories"><strong>全部仓库</strong></a>
</div>
