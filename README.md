# Speech Translator Desktop

一个基于 **Tauri + Next.js + FastAPI** 的端到端语音翻译桌面应用。

支持：

音频上传 → 语音识别（ASR）→ 文本翻译 → 文本转语音（TTS）→ 音频播放与下载

---

![alt text](docs/images/1.png)
![alt text](docs/images/2.png)
![alt text](docs/images/3.png)
![alt text](docs/images/4.png)

---

# 功能特性

- 支持 MP3 / WAV / M4A 音频上传
- 基于 Faster-Whisper 的离线语音识别
- 基于 Google Translate 的多语言翻译
- 支持中文、英文、日文等多语言 TTS
- 自动生成翻译语音文件
- 运行日志导出
- Tauri 桌面端封装
- 前后端一体化启动

---

# 技术栈

## Frontend

- Next.js 14
- React 18
- Tailwind CSS

## Backend

- FastAPI
- Uvicorn
- Faster-Whisper
- Deep-Translator
- gTTS
- pyttsx3

## Desktop

- Tauri 2
- Rust
- WebView2

---

# 项目结构

```text
translator/
│
├─ frontend/                 # Next.js 前端
│
├─ backend/                  # FastAPI 后端源码
│
├─ build/
│  └─ dist/
│      └─ backend.exe        # 打包后的后端
│
├─ src-tauri/
│  ├─ src/
│  │   └─ main.rs
│  │
│  ├─ icons/
│  ├─ Cargo.toml
│  └─ tauri.conf.json
│
└─ README.md
```

---

# 环境要求

## 必需软件

### Node.js

推荐：

- Node.js 18+

检查：

```bash
node -v
npm -v
```

### Python

推荐：

- Python 3.10+

检查：

```bash
python --version
```

### Rust

检查：

```bash
rustc --version
cargo --version
```

### Visual Studio 2022

安装：

- Desktop development with C++

必须包含：

- MSVC Toolchain
- Windows SDK

检查：

```bash
where link
```

应返回：

```text
...\VC\Tools\MSVC\...\link.exe
```

### WebView2 Runtime

Windows 11 通常已预装。

检查：

```powershell
Get-ChildItem "C:\Program Files (x86)\Microsoft\EdgeWebView\Application"
```

---

# 安装依赖

## 前端

```bash
cd frontend

npm install
```

## 后端

```bash
cd backend

pip install -r requirements.txt
```

---

# 启动桌面应用（开发模式）

项目根目录：

```bash
translator/
```

运行：

```bash
npx @tauri-apps/cli dev
```

启动后会自动：

1. 启动 Next.js
2. 启动 backend.exe
3. 打开 Tauri 窗口

---

# 后端修改后如何更新

修改：

```text
backend/
```

中的 Python 代码后，需要重新打包：

```bash
cd backend

pyinstaller backend.spec
```

生成：

```text
build/dist/backend.exe
```

随后重新运行：

```bash
npx @tauri-apps/cli dev
```

即可加载新的后端逻辑。

---

# 构建桌面安装包

项目根目录：

```bash
translator
```

执行：

```bash
npx @tauri-apps/cli build
```

或：

```bash
cargo tauri build
```

生成位置：

```text
src-tauri/target/release/bundle/
```

Windows 通常会生成：

```text
.msi
.exe
```

安装包。

---

# API 工作流

## 上传音频

```text
POST /api/v1/upload
```

↓

## 语音识别

```text
POST /api/v1/asr
```

↓

## 翻译

```text
POST /api/v1/translate
```

↓

## 文本转语音

```text
POST /api/v1/tts
```

↓

## 输出文件

```text
outputs/translated.mp3
```

---

# 输出文件

运行后会生成：

```text
outputs/
│
├─ translated.mp3
└─ run.txt
```

## translated.mp3

翻译后的语音文件。

## run.txt

记录：

- 上传时间
- 上传文件名
- ASR 原文
- 识别语言
- 翻译结果

---

# 开发说明

本项目采用：

```text
Next.js
        ↓
Tauri
        ↓
FastAPI
        ↓
Whisper / Translate / TTS
```

架构。

Tauri 负责桌面窗口管理，FastAPI 作为本地服务运行，前端通过 localhost API 与后端通信。
