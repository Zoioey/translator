# Speech Translator

一个端到端的语音翻译桌面应用程序，支持音频上传、自动语音识别、多语言翻译和文本转语音。

## 项目概述

Speech Translator 是一个基于 Next.js 14 + FastAPI 的语音翻译系统，提供了完整的音频处理链路：上传音频 → ASR（语音识别）→ 翻译 → TTS（文本转语音）→ 音频播放。

## 功能特性

- ✅ **音频上传**: 支持 MP3、WAV、M4A 格式
- ✅ **自动语音识别**: 基于 faster-whisper 的多语言 ASR
- ✅ **多语言翻译**: 支持多种种语言的文本翻译
- ✅ **文本转语音**: 支持多种语言的 TTS，包含 edge-tts 和 pyttsx3 后备方案
- ✅ **音频缓存**: 基于哈希的 TTS 缓存系统
- ✅ **完整工作流**: 端到端的音频翻译处理
- ✅ **桌面应用**: Tauri 集成（开发中）

## 技术栈

### 前端

- **框架**: Next.js 14.0.0
- **UI**: React 18 + Tailwind CSS 3
- **运行**: Node.js 18+

### 后端

- **框架**: FastAPI 0.104.1
- **服务器**: Uvicorn 0.24.0
- **ASR**: faster-whisper (PyTorch/CPU 优化)
- **翻译**: deep-translator (Google Translate 后端)
- **TTS**: edge-tts + pyttsx3 (备用)

### 桌面应用 (开发中)

- **框架**: Tauri 2
- **打包**: Windows .exe + MSI 安装包

## 项目状态

### 已完成

- ✅ Stage 1: 项目初始化
- ✅ Stage 2: 音频上传功能
- ✅ Stage 3: ASR 语音识别
- ✅ Stage 4: 文本翻译
- ✅ Stage 5: 文本转语音
- ✅ Stage 5.5: MVP 硬化

### 进行中

- ⏳ Stage 6: Tauri 桌面应用集成（编译环境问题阻塞）

## 安装和运行

### 前置要求

#### 必需

- Node.js 18+
- npm
- Python 3.8+

#### 开发环境 (可选)

- Visual Studio Build Tools 2022 (用于 Tauri 桌面应用)

### 安装步骤

1. **克隆项目**

   ```bash
   git clone <repository-url>
   cd translator
   ```

2. **安装前端依赖**

   ```bash
   cd frontend
   npm install
   ```

3. **安装 Python 依赖**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

### 运行应用

#### Web 版本

1. **启动后端** (新终端)

   ```bash
   cd backend
   python main.py
   ```

   后端将在 http://127.0.0.1:8000 运行

2. **启动前端** (新终端)

   ```bash
   cd frontend
   npm run dev
   ```

   前端将在 http://localhost:3000 运行

3. **访问应用**
   打开浏览器访问 http://localhost:3000

## API 端点

### 健康检查

```
GET /health
```

返回应用健康状态

### 上传音频

```
POST /api/v1/upload
Content-Type: multipart/form-data
```

上传音频文件并保存

### 语音识别

```
POST /api/v1/asr
Content-Type: application/json
{
  "filepath": "uploads/audio.wav"
}
```

将音频转换为文本

### 文本翻译

```
POST /api/v1/translate
Content-Type: application/json
{
  "text": "hello world",
  "source_language": "en",
  "target_language": "zh"
}
```

翻译文本到目标语言

### 文本转语音

```
POST /api/v1/tts
Content-Type: application/json
{
  "text": "你好世界",
  "language": "zh"
}
```

将文本转换为语音

## 项目结构

```
translator/
├── frontend/                 # Next.js 前端
│   ├── app/                 # Next.js App Router
│   │   ├── page.js         # 主页
│   │   ├── upload/         # 上传页面
│   │   └── layout.js       # 布局
│   ├── components/         # React 组件
│   ├── services/           # API 服务
│   └── package.json
├── backend/                 # FastAPI 后端
│   ├── api/                # API 路由
│   │   ├── __init__.py
│   │   └── routes.py       # 端点定义
│   ├── services/           # 业务逻辑
│   │   ├── asr_service.py  # ASR 服务
│   │   ├── translation_service.py  # 翻译服务
│   │   ├── tts_service.py  # TTS 服务
│   │   └── providers/      # TTS 提供商
│   ├── uploads/            # 用户上传的音频
│   ├── tts_cache/          # TTS 缓存
│   └── main.py             # FastAPI 入口
├── src-tauri/              # Tauri 桌面应用 (开发中)
│   ├── src/
│   │   └── main.rs        # Rust 主程序
│   ├── Cargo.toml
│   └── tauri.conf.json
├── build/                 # 后端构建产物
│   └── dist/
│       └── backend.exe    # 打包的后端可执行文件
└── README.md              # 本文件
```

## 开发

### 添加新功能

1. **后端**: 在 `backend/services/` 中添加新的服务
2. **API**: 在 `backend/api/routes.py` 中添加新端点
3. **前端**: 在 `frontend/components/` 中添加新组件
4. **页面**: 在 `frontend/app/` 中添加新页面

### 代码规范

- Python: 遵循 PEP 8
- JavaScript/React: 使用 ESLint
- Git: 提交前进行代码审查

## 已知问题

### 当前问题

1. **Tauri 桌面应用编译**

   - **问题**: Git Bash 环境中的链接器冲突
   - **影响**: 无法编译 Tauri Rust 代码
   - **解决方案**: 使用 Visual Studio Developer Command Prompt

2. **ASR 首次加载时间**

   - **问题**: 模型首次加载需要 20-30 秒
   - **影响**: 用户体验
   - **解决方案**: 后续启动会缓存，速度提升到 2-5 秒

3. **包体积**
   - **问题**: backend.exe 约 293 MB (包含 PyTorch)
   - **影响**: 下载和安装时间
   - **解决方案**: 这是预期行为，现代网络可接受

## 文档

详细的设计文档和开发日志：

- `PROJECT_STATE.md` - 项目当前状态
- `DEVLOG.md` - 开发日志
- `TODO.md` - 待办事项
- `API规范.md` - API 详细规范
- `TAURI_DESIGN.md` - Tauri 设计文档
- `STAGE7_*.md` - Stage 7 相关文档

## 贡献

欢迎贡献！请遵循以下步骤：

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 开启 Pull Request

## 许可证

MIT License

## 联系方式

如有问题或建议，请通过 Issue 或 Pull Request 联系。

---

**注意**: 本项目为实习演示项目，专注于功能完整性和可用性。
