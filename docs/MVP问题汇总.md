# MVP 验收问题报告

**日期:** 2026-05-30  
**优先级:** 🔴 CRITICAL - MVP 无法完整使用  
**状态:** 需要修复

---

## 问题 1：首页缺少导航链接

### 表现

- http://localhost:3000 (首页) 和 http://localhost:3000/upload 之间无跳转按钮
- 用户必须手动在 URL 中输入 `/upload` 才能访问上传功能

### 根本原因

**frontend/app/page.js** (10 行) 只显示标题和描述，无任何链接或导航

```javascript
export default function Home() {
  return (
    <main>
      <h1>Speech Translator</h1>
      <p>End-to-end speech translation application</p>
      <!-- 缺少: 没有链接到 /upload -->
    </main>
  )
}
```

### 影响

❌ 用户无法从首页进入应用  
❌ 不符合基本 UX 要求

---

## 问题 2：ASR 端点调用失败 (422 错误)

### 表现

1. 上传成功后，前端显示 "ASR Error"
2. 浏览器 Network 选项卡显示 POST /api/v1/asr 返回 422

### 根本原因

**前端调用方式与后端期望不匹配**

**前端代码** (frontend/app/upload/page.js 第 26-31 行):

```javascript
await fetch("http://localhost:8000/api/v1/asr", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ filepath: result.filepath }), // ← JSON请求体
});
```

**后端期望** (backend/api/routes.py 第 64 行):

```python
async def asr_transcription(filepath: str = Query(...)):  # ← Query参数
```

### 问题分析

| 项目      | 前端发送             | 后端期望         | 匹配 |
| --------- | -------------------- | ---------------- | ---- |
| HTTP 方法 | POST                 | POST             | ✓    |
| URL       | /api/v1/asr          | /api/v1/asr      | ✓    |
| 参数格式  | JSON 请求体          | **URL 查询参数** | ✗    |
| 示例      | `{"filepath":"..."}` | `?filepath=...`  | ✗    |

### FastAPI 验证错误

当 FastAPI 期望查询参数但收到 JSON 请求体时，会返回：

```
422 Unprocessable Entity
"detail": [{"type": "missing", "loc": ["query", "filepath"], ...}]
```

### 验证

**后端实际测试 (工作正常):**

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/asr?filepath=uploads/real_audio_test.wav"
# 返回 200 OK ✓
```

**前端当前调用 (失败):**

```javascript
fetch("http://localhost:8000/api/v1/asr", {
  method: "POST",
  body: JSON.stringify({ filepath: "..." }),
});
// 返回 422 ✗
```

---

## 影响评估

| 问题         | 严重性  | 影响                 |
| ------------ | ------- | -------------------- |
| 导航缺失     | 🟡 中   | 用户无法自然进入应用 |
| ASR 调用错误 | 🔴 严重 | **完整管道无法工作** |

### 当前 MVP 状态

- ✓ 后端所有端点工作正常
- ✓ API 响应格式正确
- ✗ 前端无法调用 ASR
- ✗ 管道在第 2 步中断

---

## 修复方案

### 修复 1：添加首页导航

**文件:** `frontend/app/page.js`

需要添加：

- 到 /upload 页面的链接
- 一个 "Start Translation" 按钮或链接

### 修复 2：修正 ASR 调用方式

**文件:** `frontend/app/upload/page.js` 第 26 行

**当前:**

```javascript
await fetch("http://localhost:8000/api/v1/asr", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ filepath: result.filepath }),
});
```

**应改为:**

```javascript
await fetch(`http://localhost:8000/api/v1/asr?filepath=${result.filepath}`, {
  method: "POST",
});
```

或使用 URL 对象：

```javascript
const url = new URL("http://localhost:8000/api/v1/asr");
url.searchParams.append("filepath", result.filepath);
await fetch(url, { method: "POST" });
```

---

## 验收建议

**当前 MVP 状态:** ⚠️ **部分功能，需修复后才能验收**

修复这两个问题后：

- ✅ 用户可从首页进入
- ✅ 完整管道: Upload → ASR → Translation → TTS
- ✅ MVP 通过验收

---

**问题报告完成:** 2026-05-30  
**修复优先级:** P0 (立即修复)  
**预计修复时间:** <5 分钟
