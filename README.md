# Kimi Resume Autofill (`kimi-webbridge` Skill)

基于本地 **Kimi 浏览器插件通道 (`kimi-webbridge`)** 的 AI Agent 自动网申/填简历技能包。

只要把本仓库的 Skill 放进你的工作区（或全局 Skills 目录），你的 AI 编程助手（Antigravity / Claude Code / Codex 等）就能直接连接你平时正在使用的 Chrome 浏览器——**复用已有登录态**，读取你本地的个人简历主档案，自动完成网申表单填写、下拉框点选、失焦校验与附件上传，并在最后一步交还给你人工复核与提交。

![Kimi Resume Autofill Demo](demo/demo.gif)

> 说明：为保护个人隐私并避免污染真实企业网申账号，上方演示动图基于本地模拟网申页（`demo/mock_portal.html`）与完全虚构的后端工程师示例档案（`examples/profile.example.txt`）录制；实际使用时直接将目标网址替换为真实企业网申链接即可，底层 `kimi-webbridge` 操作流程完全一致。

## 完整投递工作流（Human-in-the-Loop）

在实际秋招/春招场景中，**“找岗位”与“最终提交”由人掌控，中间最繁琐的“重复填表”交给 AI**：

```mermaid
flowchart LR
    A["1. 人工挑选心仪岗位<br/>并在 Chrome 登录打开填表页"] --> B["2. 将当前网申链接发给 AI<br/>触发 resume-autofill skill"]
    B --> C["3. AI 通过 Kimi 浏览器插件<br/>接管已登录标签页并读取 profile.txt"]
    C --> D["4. 自动填写表单、点选下拉、<br/>触发失焦校验并上传附件"]
    D --> E["5. 人工复核待确认项<br/>勾选声明并点击提交投递"]
```

> 为什么保留“自己先打开岗位填表页再把链接给 AI”？
> 1. 岗位匹配度、工作地点和意向部门需要你自己判断；
> 2. 企业招聘门户普遍需要手机验证码/微信扫码登录，由你先打开填表页，AI 即可直接复用你的真实登录态，既安全又省去反复验证。

## 别人下载后怎么使用？

> [!IMPORTANT]
> **核心前提：必须先安装 Kimi 浏览器插件并接通本地桥接服务（`kimi-webbridge`）！**
> 本 Skill 不会自带浏览器，也不会启动无头浏览器，而是通过 Kimi 官方浏览器插件的本地桥接通道直接操作你正在使用的 Chrome（从而保留全部网申登录态）。**如果未安装或未连接 Kimi 浏览器插件，本 Skill 无法工作。**

### 第一步：安装并连接 Kimi 浏览器插件（必装）

1. 在 Chrome / Edge 浏览器中安装 **Kimi 浏览器插件（Kimi Browser Extension / Kimi WebBridge）**（可参考 [MoonshotAI/kimi-code](https://github.com/MoonshotAI/kimi-code) 生态指引或在浏览器扩展商店搜索安装），并按插件提示完成本地 `kimi-webbridge` 守护进程初始化。
2. 在终端验证插件与本地桥接是否已连接：
   ```powershell
   & "$env:USERPROFILE\.kimi-webbridge\bin\kimi-webbridge.exe" status
   ```
   看到输出中同时包含 `"running": true` 且 `"extension_connected": true` 即表示浏览器桥接已就绪。
3. **开启文件上传权限（如需自动传简历/证件照）**：在 Chrome 地址栏打开 `chrome://extensions` → 找到 **Kimi** → 点击 **详细信息** → 开启 **允许访问文件网址（Allow access to file URLs）**。

### 第二步：下载并安装本 Skill

你可以选择以下任意一种方式把 `resume-autofill` 装到你的 AI Agent 中：

- **方式 A：克隆整个项目作为你的网申工作区（推荐）**
  ```powershell
  git clone https://github.com/Burni3/kimi-resume-autofill.git
  cd kimi-resume-autofill
  ```
- **方式 B：只下载 Skill 到你现有的项目或全局目录**
  将本仓库中的 `.agents/skills/resume-autofill/` 文件夹整个复制到：
  - **当前工作区生效**：`<你的项目>/.agents/skills/resume-autofill/`
  - **全局生效（所有项目可用）**：
    - Antigravity：`~/.gemini/config/skills/resume-autofill/`
    - Claude Code：`~/.claude/skills/resume-autofill/`
    - Codex：`~/.codex/skills/resume-autofill/`

### 第三步：准备你的个人简历主档案

1. 复制仓库提供的虚构模板为 `profile.txt`（已在 `.gitignore` 中配置忽略，不会误提交到 GitHub）：
   ```powershell
   Copy-Item .\examples\profile.example.txt .\profile.txt
   ```
2. 把 `profile.txt` 里的内容替换成你自己的真实信息（教育经历、实习/项目、奖项、附件路径等）。

### 第四步：在 Chrome 打开网申页并让 AI 开始填写

1. 先在 Chrome 中打开你要投递的企业网申页面并**完成登录**。
2. 在 Antigravity / Claude Code / Codex 中直接对 Agent 说：
   > “请使用 `resume-autofill` skill，通过 Kimi 浏览器插件通道，根据我本地的 `profile.txt` 帮我填写当前打开的网申简历页面：<粘贴网申URL>”
3. Agent 会自动完成：
   - 接管你已登录的 Chrome 标签页（不会新开未登录窗口）；
   - 逐项核对并填写表单、点选自动补全下拉框、触发失焦校验、上传附件；
   - **绝不擅自点击“提交投递”**，填完后会汇报待确认项，由你人工复核后点击提交。

---

## 目录结构

```text
kimi-resume-autofill/
├── .agents/
│   └── skills/
│       └── resume-autofill/
│           ├── SKILL.md              # Agent 填表工作流与各平台踩坑指南
│           └── scripts/
│               └── webbridge.py      # UTF-8 安全的 kimi-webbridge Python 客户端
├── examples/
│   └── profile.example.txt           # 完全虚构的简历主档案模板（后端工程师示例）
├── demo/                             # 演示录屏脚本与动图
├── .gitignore                        # 自动忽略 profile.txt / *.pdf / 个人照片
├── LICENSE
└── README.md
```

## 核心特性

- **复用真实登录态**：通过 `kimi-webbridge` 接管真实 Chrome 标签页，无需导出 Cookie。
- **UTF-8 安全通信**：内置 [webbridge.py](.agents/skills/resume-autofill/scripts/webbridge.py)，解决 Windows PowerShell 传中文变乱码的问题。
- **适配主流招聘系统**：针对 **Moka (Sugar Design)**、**国聘 (iguopin)**、**北森**、**Ant Design / ElementUI** 封装了真实指针点击（`mouse_click`）、自动补全点选与失焦校验（blur commit）实践。
- **安全边界**：不绕过验证码、短信验证与手机签名；不擅自提交最终投递。

## 致谢与底层依赖

- 本项目的浏览器桥接能力基于 Moonshot AI（月之暗面）推出的 **Kimi 浏览器插件（Kimi WebBridge / Kimi Browser Extension）**，本地守护进程监听 `10086` 端口并向浏览器扩展转发操作指令，从而在保留用户真实登录态的前提下完成自动化操作。
- 配套生态参考：[MoonshotAI/kimi-code](https://github.com/MoonshotAI/kimi-code)

