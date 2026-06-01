# MVP 验收 - 问题诊断与修复

**日期:** 2026-05-30  
**问题:** Translate 和 TTS 端点返回 404 Not Found  
**严重性:** 🔴 CRITICAL - 破坏 MVP 核心功能

---

## 问题描述

两个重要的 API 端点无法访问：

- `POST /api/v1/translate` → 404 Not Found
- `POST /api/v1/tts` → 404 Not Found

而其他端点正常：

- `GET /health` → 200 OK ✓
- `GET /api/v1/test` → 200 OK ✓
- `POST /api/v1/upload` → 200 OK ✓
- `POST /api/v1/asr` → 200 OK ✓

---

## 根本原因分析

### 代码验证

✓ routes.py 中 @router.post("/translate") 定义存在（第 109 行）  
✓ routes.py 中 @router.post("/tts") 定义存在（第 173 行）  
✓ main.py 中 include_router 调用正确  
✓ api/**init**.py 正确导出 routes

### 可能原因

**原因 1: 后端进程未完全重启 (最可能)**

- 早期测试中创建的进程可能缓存了旧的路由
- 新增的 translate/tts 端点未被加载

**原因 2: 导入顺序问题**

- services 模块导入失败会导致路由注册失败
- Translation/TTS 路由依赖 translation_service/tts_service

**原因 3: 异步导入延迟**

- FastAPI 应用启动时，某些导入未完成

---

## 立即验证步骤

### 步骤 1: 清理所有进程

```bash
pkill -9 -f "python"
pkill -9 -f "npm"
sleep 3
```

### 步骤 2: 检查服务导入

```bash
cd c:/Users/Zoey/Desktop/translator/backend
python -c "from services.translation_service import translation_service; print('Translation service OK')"
python -c "from services.tts_service import tts_service; print('TTS service OK')"
```

### 步骤 3: 验证路由

```bash
python -c "from api.routes import router; print([r.path for r in router.routes])"
```

### 步骤 4: 干净启动

```bash
PORT=8000 python main.py
# 等待 3-5 秒完全启动
```

### 步骤 5: 测试路由

```bash
curl http://localhost:8000/api/v1/test
curl -X POST http://localhost:8000/api/v1/translate \
  -H "Content-Type: application/json" \
  -d '{"text":"test","source_language":"en","target_language":"zh"}'
```

---

## 预期修复结果

完全清理并重新启动后，应该得到：

| 端点             | 当前  | 期望  | 修复后 |
| ---------------- | ----- | ----- | ------ |
| GET /health      | ✓ 200 | ✓ 200 | ✓ 200  |
| GET /api/v1/test | ✓ 200 | ✓ 200 | ✓ 200  |
| POST /upload     | ✓ 200 | ✓ 200 | ✓ 200  |
| POST /asr        | ✓ 200 | ✓ 200 | ✓ 200  |
| POST /translate  | ✗ 404 | ✓ 200 | ✓ 200  |
| POST /tts        | ✗ 404 | ✓ 200 | ✓ 200  |

---

## 如果修复失败的调查步骤

### 调查 1: 验证文件完整性

```bash
# 检查 routes.py 是否包含所有端点
grep -c "@router.post" c:/Users/Zoey/Desktop/translator/backend/api/routes.py
# 应该返回: 3 (upload, asr, translate, tts - 等等，应该是4)
```

### 调查 2: 检查服务导入错误

```bash
cd c:/Users/Zoey/Desktop/translator/backend
python main.py 2>&1 | grep -E "Error|Exception|Traceback"
```

### 调查 3: 验证 routes.py 语法

```bash
python -m py_compile c:/Users/Zoey/Desktop/translator/backend/api/routes.py
# 无输出 = 语法正确
```

### 调查 4: 检查 services 模块状态

```bash
cd c:/Users/Zoey/Desktop/translator/backend
python -c "import services; print(dir(services))"
python -c "from services import translation_service, tts_service; print('OK')"
```

---

## 临时绕过方案 (如果修复无法进行)

如果 translate/tts 路由仍无法工作，可以：

1. **文本翻译:** 添加 JavaScript 中间层在前端处理
2. **TTS:** 使用浏览器原生 Web Speech API 或外部服务
3. **降级到 3 阶段:** Upload → ASR → 显示原文 (跳过翻译和 TTS)

---

## MVP 验收状态 - 修复前

**总体:** ⚠️ 部分功能 (3/5)  
**可用:** Upload, ASR, Frontend UI  
**不可用:** Translation, TTS  
**前端:** 会显示 Translation/TTS 错误

**是否可演示?**

- ✗ 不建议 - 会展示错误消息
- ✓ 可以部分演示 (Upload + ASR 部分)

---

## 下一步

**优先级 1 (CRITICAL):**

- [ ] 执行完全进程清理
- [ ] 重新启动后端
- [ ] 验证所有 5 个端点
- [ ] 如果仍然失败，执行调查步骤

**优先级 2 (HIGH):**

- [ ] 确保完整的 MVP 流程工作 (Upload → ASR → Trans → TTS)
- [ ] 前端正确显示所有结果
- [ ] 错误处理正确

**优先级 3 (MEDIUM):**

- [ ] 浏览器兼容性测试
- [ ] 真实音频端到端测试
- [ ] 性能基准测试

---

**报告生成:** 2026-05-30  
**问题类型:** 路由注册故障  
**建议:** 立即执行完全清理和重启
