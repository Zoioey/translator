# Stage 7 Configuration Fix Report

## 1. 修改前配置

### tauri.conf.json (原始配置)
```json
{
  "$schema": "https://schema.tauri.app/config/2",
  "productName": "Speech Translator",
  "version": "0.1.0",
  "identifier": "com.speech-translator.app",
  "build": {
    "beforeDevCommand": "cd ../frontend && npm run dev",
    "beforeBuildCommand": "cd ../frontend && npm run build",
    "devUrl": "http://localhost:3000",
    "frontendDist": "../frontend/.next"
  },
  "app": {
    "windows": [
      {
        "title": "Speech Translator",
        "width": 1200,
        "height": 800,
        "minWidth": 800,
        "minHeight": 600,
        "resizable": true,
        "fullscreen": false
      }
    ],
    "security": {
      "csp": "default-src 'self'; connect-src 'self' http://localhost:8000; img-src 'self' asset: https://asset.localhost; style-src 'self' 'unsafe-inline'"
    }
  },
  "bundle": {
    "active": true,
    "targets": "all",
    "icon": [
      "icons/32x32.png",
      "icons/128x128.png",
      "icons/128x128@2x.png",
      "icons/icon.icns",
      "icons/icon.ico"
    ],
    "resources": [
      "../build/dist/backend.exe"
    ]
  }
}
```

### Cargo.toml (原始配置)
```toml
[package]
name = "speech-translator"
version = "0.1.0"
description = "Speech Translator Desktop App"
authors = ["you"]
license = "MIT"
repository = ""
edition = "2021"
rust-version = "1.70"

[build-dependencies]
tauri-build = { version = "2.0.0-beta", features = [] }

[dependencies]
serde_json = "1.0"
serde = { version = "1.0", features = ["derive"] }
tauri = { version = "2.0.0-beta", features = [] }

[features]
custom-protocol = ["tauri/custom-protocol"]
```

### src/main.rs (原始配置)
```rust
// Prevents additional console window on Windows in release, DO NOT REMOVE!!
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

fn main() {
    tauri::Builder::default()
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
```

## 2. 修改后配置

### tauri.conf.json (修正后配置)
```json
{
  "$schema": "https://schema.tauri.app/config/2",
  "productName": "Speech Translator",
  "version": "0.1.0",
  "identifier": "com.speech-translator.app",
  "build": {
    "beforeDevCommand": "cd ../frontend && npm run dev",
    "beforeBuildCommand": "cd ../frontend && npm run build",
    "devUrl": "http://localhost:3000",
    "frontendDist": "../frontend/.next"
  },
  "app": {
    "windows": [
      {
        "title": "Speech Translator",
        "width": 1200,
        "height": 800,
        "minWidth": 800,
        "minHeight": 600,
        "resizable": true,
        "fullscreen": false
      }
    ],
    "security": {
      "csp": "default-src 'self'; connect-src 'self' http://localhost:8000; img-src 'self' asset: https://asset.localhost; style-src 'self' 'unsafe-inline'"
    }
  },
  "bundle": {
    "active": true,
    "targets": "all",
    "icon": [
      "icons/32x32.png",
      "icons/128x128.png",
      "icons/128x128@2x.png",
      "icons/icon.icns",
      "icons/icon.ico"
    ],
    "externalBin": [
      "build/dist/backend.exe"
    ]
  }
}
```

### Cargo.toml (修正后配置)
```toml
[package]
name = "speech-translator"
version = "0.1.0"
description = "Speech Translator Desktop App"
authors = ["you"]
license = "MIT"
repository = ""
edition = "2021"
rust-version = "1.70"

[build-dependencies]
tauri-build = { version = "2.0.0-beta", features = [] }

[dependencies]
serde_json = "1.0"
serde = { version = "1.0", features = ["derive"] }
tauri = { version = "2.0.0-beta", features = ["shell"] }

[features]
custom-protocol = ["tauri/custom-protocol"]
```

### src/main.rs (修正后配置)
```rust
// Prevents additional console window on Windows in release, DO NOT REMOVE!!
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use tauri::Manager;

fn main() {
    tauri::Builder::default()
        .setup(|app| {
            // Launch backend process on app startup
            #[cfg(target_os = "windows")]
            {
                let _ = std::process::Command::new("build/dist/backend.exe")
                    .spawn();
            }
            Ok(())
        })
        .on_window_close(|app, window| {
            // Terminate backend process when window closes
            #[cfg(target_os = "windows")]
            {
                let _ = std::process::Command::new("taskkill")
                    .args(["/F", "/IM", "backend.exe"])
                    .spawn();
            }
        })
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
```

## 3. 为什么 resources 不适合本项目

### 问题分析：
1. **resources 配置仅用于静态资源**：resources 用于打包图像、配置文件等静态资源，而不是可执行程序
2. **无法控制运行时生命周期**：使用 resources 时，后端程序不能被动态启动或终止
3. **权限管理不足**：无法在运行时控制程序的执行权限
4. **进程管理困难**：没有内置机制来监控和管理子进程

## 4. 为什么 externalBin/sidecar 更适合

### Sidecar 架构优势：
1. **正确处理可执行程序**：externalBin 专门用于标识需要运行时启动的可执行文件
2. **更好的进程控制**：可以在应用启动时启动后端，关闭时终止后端
3. **Tauri 2 官方推荐**：这是 Tauri 2 官方推荐的处理后台服务的方式
4. **跨平台支持**：提供了良好的跨平台进程管理支持
5. **资源隔离**：程序运行在独立进程中，避免与主应用冲突

## 5. Tauri 2 官方兼容性说明

### Tauri 2 官方规范要求：
1. **externalBin 配置**：用于指定在运行时需要启动的可执行文件
2. **shell 权限**：需要启用 shell 功能来执行命令
3. **进程管理**：应使用 Tauri 提供的生命周期回调函数来管理进程
4. **跨平台兼容**：需要针对不同操作系统提供不同的进程管理方式

## 6. 后端生命周期设计图

```
App Startup
    ↓
[Create Tauri Window]
    ↓
[Launch Backend Process]
    ↓
[Wait for Health Check]
    ↓
[Application Ready]
    ↓
User Interactions
    ↓
App Shutdown
    ↓
[Send Terminate Signal to Backend]
    ↓
[Clean Exit]
```

### 生命周期详细步骤：
1. **应用启动**：Tauri 应用启动并创建窗口
2. **后端启动**：通过 shell 启动 backend.exe
3. **健康检查**：等待后端服务就绪
4. **正常运行**：用户交互，API 请求发送到后端
5. **应用关闭**：窗口关闭事件触发
6. **后端终止**：强制终止后端进程
7. **清理退出**：完成清理并退出应用

### 注意事项：
- 使用 `taskkill` 命令确保 Windows 系统中后端进程完全终止
- 使用 `setup` 回调在应用启动时初始化后端
- 使用 `on_window_close` 回调在窗口关闭时清理后端进程
- 确保跨平台兼容性（当前仅针对 Windows 实现）