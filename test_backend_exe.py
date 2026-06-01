#!/usr/bin/env python3
"""
Backend.exe Verification Test Suite

Tests all API endpoints to verify backend.exe functionality:
- Health check
- API test endpoint
- File upload
- ASR transcription
- Text translation
- Text-to-speech
"""

import requests
import json
import time
import subprocess
import os
import sys
from pathlib import Path

class BackendTester:
    def __init__(self, base_url="http://localhost:8000", timeout=60):
        self.base_url = base_url
        self.timeout = timeout
        self.session = requests.Session()
        self.passed = 0
        self.failed = 0
        self.results = []

    def log(self, level, message):
        prefix = {
            'INFO': '[INFO]',
            'PASS': '[✓ PASS]',
            'FAIL': '[✗ FAIL]',
            'ERROR': '[ERROR]',
        }.get(level, '[LOG]')
        print(f"{prefix} {message}")

    def test_health_check(self):
        """Test 1: GET /health"""
        self.log('INFO', 'Test 1: Health Check (GET /health)')
        try:
            response = self.session.get(
                f"{self.base_url}/health",
                timeout=self.timeout
            )

            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'healthy':
                    self.log('PASS', f"Health check passed: {data}")
                    self.passed += 1
                    self.results.append(('Health Check', 'PASS', data))
                    return True
                else:
                    self.log('FAIL', f"Unexpected response: {data}")
                    self.failed += 1
                    self.results.append(('Health Check', 'FAIL', str(data)))
                    return False
            else:
                self.log('FAIL', f"Status code {response.status_code}")
                self.failed += 1
                self.results.append(('Health Check', 'FAIL', f"Status {response.status_code}"))
                return False

        except Exception as e:
            self.log('ERROR', f"Exception: {str(e)}")
            self.failed += 1
            self.results.append(('Health Check', 'ERROR', str(e)))
            return False

    def test_api_test_endpoint(self):
        """Test 2: GET /api/v1/test"""
        self.log('INFO', 'Test 2: API Test Endpoint (GET /api/v1/test)')
        try:
            response = self.session.get(
                f"{self.base_url}/api/v1/test",
                timeout=self.timeout
            )

            if response.status_code == 200:
                data = response.json()
                self.log('PASS', f"API test passed: {data}")
                self.passed += 1
                self.results.append(('API Test', 'PASS', data))
                return True
            else:
                self.log('FAIL', f"Status code {response.status_code}")
                self.failed += 1
                self.results.append(('API Test', 'FAIL', f"Status {response.status_code}"))
                return False

        except Exception as e:
            self.log('ERROR', f"Exception: {str(e)}")
            self.failed += 1
            self.results.append(('API Test', 'ERROR', str(e)))
            return False

    def test_upload(self):
        """Test 3: POST /api/v1/upload"""
        self.log('INFO', 'Test 3: File Upload (POST /api/v1/upload)')
        try:
            # Create a test audio file (simple WAV header + silence)
            test_file = Path("test_audio_temp.wav")
            self._create_test_wav(test_file)

            with open(test_file, 'rb') as f:
                files = {'file': ('test_audio.wav', f, 'audio/wav')}
                response = self.session.post(
                    f"{self.base_url}/api/v1/upload",
                    files=files,
                    timeout=self.timeout
                )

            test_file.unlink()  # Clean up

            if response.status_code == 200:
                data = response.json()
                if 'filepath' in data and 'filename' in data:
                    self.log('PASS', f"Upload passed: {data['filename']} ({data['size']} bytes)")
                    self.passed += 1
                    self.results.append(('File Upload', 'PASS', data))
                    return data['filepath']
                else:
                    self.log('FAIL', f"Missing fields in response: {data}")
                    self.failed += 1
                    self.results.append(('File Upload', 'FAIL', str(data)))
                    return None
            else:
                self.log('FAIL', f"Status code {response.status_code}: {response.text}")
                self.failed += 1
                self.results.append(('File Upload', 'FAIL', f"Status {response.status_code}"))
                return None

        except Exception as e:
            self.log('ERROR', f"Exception: {str(e)}")
            self.failed += 1
            self.results.append(('File Upload', 'ERROR', str(e)))
            return None

    def test_asr(self, filepath):
        """Test 4: POST /api/v1/asr"""
        self.log('INFO', 'Test 4: ASR Transcription (POST /api/v1/asr)')
        try:
            payload = {"filepath": filepath}
            response = self.session.post(
                f"{self.base_url}/api/v1/asr",
                json=payload,
                timeout=120  # ASR takes longer
            )

            if response.status_code == 200:
                data = response.json()
                if 'transcription' in data or 'detected_language' in data:
                    self.log('PASS', f"ASR passed: language={data.get('detected_language')}")
                    self.passed += 1
                    self.results.append(('ASR', 'PASS', {
                        'language': data.get('detected_language'),
                        'transcription': data.get('transcription', '')[:50]
                    }))
                    return True
                else:
                    self.log('FAIL', f"Missing fields in response: {data}")
                    self.failed += 1
                    self.results.append(('ASR', 'FAIL', str(data)))
                    return False
            else:
                self.log('FAIL', f"Status code {response.status_code}: {response.text}")
                self.failed += 1
                self.results.append(('ASR', 'FAIL', f"Status {response.status_code}"))
                return False

        except Exception as e:
            self.log('ERROR', f"Exception: {str(e)}")
            self.failed += 1
            self.results.append(('ASR', 'ERROR', str(e)))
            return False

    def test_translate(self):
        """Test 5: POST /api/v1/translate"""
        self.log('INFO', 'Test 5: Text Translation (POST /api/v1/translate)')
        try:
            payload = {
                "text": "hello world",
                "source_language": "en",
                "target_language": "zh"
            }
            response = self.session.post(
                f"{self.base_url}/api/v1/translate",
                json=payload,
                timeout=self.timeout
            )

            if response.status_code == 200:
                data = response.json()
                if 'translated_text' in data:
                    self.log('PASS', f"Translation passed: '{payload['text']}' → '{data['translated_text']}'")
                    self.passed += 1
                    self.results.append(('Translation', 'PASS', {
                        'source': payload['text'],
                        'target': data['translated_text']
                    }))
                    return True
                else:
                    self.log('FAIL', f"Missing fields in response: {data}")
                    self.failed += 1
                    self.results.append(('Translation', 'FAIL', str(data)))
                    return False
            else:
                self.log('FAIL', f"Status code {response.status_code}: {response.text}")
                self.failed += 1
                self.results.append(('Translation', 'FAIL', f"Status {response.status_code}"))
                return False

        except Exception as e:
            self.log('ERROR', f"Exception: {str(e)}")
            self.failed += 1
            self.results.append(('Translation', 'ERROR', str(e)))
            return False

    def test_tts(self):
        """Test 6: POST /api/v1/tts"""
        self.log('INFO', 'Test 6: Text-to-Speech (POST /api/v1/tts)')
        try:
            payload = {
                "text": "你好世界",
                "language": "zh"
            }
            response = self.session.post(
                f"{self.base_url}/api/v1/tts",
                json=payload,
                timeout=self.timeout
            )

            if response.status_code == 200:
                data = response.json()
                if 'audio_path' in data:
                    provider = data.get('provider', 'unknown')
                    self.log('PASS', f"TTS passed: {provider} (cached={data.get('cached', False)})")
                    self.passed += 1
                    self.results.append(('TTS', 'PASS', {
                        'provider': provider,
                        'cached': data.get('cached', False)
                    }))
                    return True
                else:
                    self.log('FAIL', f"Missing fields in response: {data}")
                    self.failed += 1
                    self.results.append(('TTS', 'FAIL', str(data)))
                    return False
            else:
                self.log('FAIL', f"Status code {response.status_code}: {response.text}")
                self.failed += 1
                self.results.append(('TTS', 'FAIL', f"Status {response.status_code}"))
                return False

        except Exception as e:
            self.log('ERROR', f"Exception: {str(e)}")
            self.failed += 1
            self.results.append(('TTS', 'ERROR', str(e)))
            return False

    def _create_test_wav(self, filepath, duration=2, sample_rate=16000):
        """Create a simple test WAV file with silence"""
        import struct
        import wave

        # Create silent WAV file
        with wave.open(str(filepath), 'wb') as f:
            f.setnchannels(1)  # Mono
            f.setsampwidth(2)  # 16-bit
            f.setframerate(sample_rate)

            # Generate silence (zeros)
            num_frames = duration * sample_rate
            audio_data = struct.pack('<' + 'h' * num_frames, *([0] * num_frames))
            f.writeframes(audio_data)

    def run_all_tests(self):
        """Run all tests in sequence"""
        self.log('INFO', '=' * 50)
        self.log('INFO', 'Backend.exe Test Suite')
        self.log('INFO', '=' * 50)

        # Wait for backend to be ready
        self.log('INFO', 'Waiting for backend to be ready...')
        max_retries = 10
        for i in range(max_retries):
            try:
                if self.test_health_check():
                    self.log('INFO', 'Backend is ready!')
                    break
            except:
                self.log('INFO', f'Attempt {i+1}/{max_retries}: Backend not ready yet...')
                time.sleep(3)

        self.log('INFO', '')

        # Run tests
        self.test_health_check()
        self.test_api_test_endpoint()

        filepath = self.test_upload()
        if filepath:
            self.test_asr(filepath)

        self.test_translate()
        self.test_tts()

        # Print summary
        self.print_summary()

    def print_summary(self):
        """Print test summary"""
        total = self.passed + self.failed

        self.log('INFO', '')
        self.log('INFO', '=' * 50)
        self.log('INFO', 'Test Summary')
        self.log('INFO', '=' * 50)
        self.log('INFO', f'Total Tests: {total}')
        self.log('PASS', f'Passed: {self.passed}')
        self.log('FAIL', f'Failed: {self.failed}')

        if self.failed == 0:
            self.log('PASS', '✓ ALL TESTS PASSED')
        else:
            self.log('FAIL', f'✗ {self.failed} TEST(S) FAILED')

        self.log('INFO', '')
        self.log('INFO', 'Detailed Results:')
        self.log('INFO', '─' * 50)
        for test_name, status, detail in self.results:
            icon = '✓' if status == 'PASS' else '✗'
            self.log('INFO', f"{icon} {test_name:<20} {status:<8} {str(detail)[:40]}")

        return self.failed == 0

if __name__ == "__main__":
    tester = BackendTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)
