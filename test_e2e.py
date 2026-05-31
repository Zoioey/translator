import json
import requests
import time
import os

BASE_URL = "http://localhost:8003/api/v1"
TEST_AUDIO = "test_audio.mp3"

print("=== END-TO-END TEST ===\n")

# Test 1: Upload
print("1. Upload...")
start = time.time()
with open(TEST_AUDIO, 'rb') as f:
    r = requests.post(f"{BASE_URL}/upload", files={'file': f})
upload_time = time.time() - start
print(f"   Status: {r.status_code}, Time: {upload_time:.2f}s")
if r.status_code == 200:
    filepath = r.json().get("filepath")
    print(f"   Filepath: {filepath}")
else:
    print(f"   Error: {r.json()}")
    exit(1)

# Test 2: ASR
print("\n2. ASR...")
start = time.time()
r = requests.post(f"{BASE_URL}/asr?filepath={filepath}")
asr_time = time.time() - start
print(f"   Status: {r.status_code}, Time: {asr_time:.2f}s")
if r.status_code == 200:
    data = r.json()
    text = data.get("transcription", "")[:80]
    lang = data.get("detected_language", "en")
    print(f"   Language: {lang}")
    print(f"   Text: {text}...")
else:
    print(f"   Error: {r.json()}")

# Test 3: Translation
print("\n3. Translation...")
start = time.time()
r = requests.post(f"{BASE_URL}/translate", json={
    "text": "hello world",
    "source_language": "en",
    "target_language": "zh"
})
trans_time = time.time() - start
print(f"   Status: {r.status_code}, Time: {trans_time:.2f}s")
if r.status_code == 200:
    print(f"   Translated: {r.json().get('translated_text', '')}")
else:
    print(f"   Error: {r.json()}")

# Test 4: TTS
print("\n4. TTS...")
start = time.time()
r = requests.post(f"{BASE_URL}/tts", json={
    "text": "你好世界",
    "language": "zh-CN"
})
tts_time = time.time() - start
print(f"   Status: {r.status_code}, Time: {tts_time:.2f}s")
if r.status_code == 200:
    data = r.json()
    path = data.get("audio_path", "")
    print(f"   Audio path: {path}")
    full_path = f"backend/{path}"
    if os.path.exists(full_path):
        size = os.path.getsize(full_path)
        print(f"   File size: {size} bytes")
else:
    print(f"   Error: {r.json()}")

print(f"\nTotal: {upload_time + asr_time + trans_time + tts_time:.2f}s")
