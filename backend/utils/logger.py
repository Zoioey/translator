from __future__ import annotations

import json
from copy import deepcopy
from datetime import datetime
from pathlib import Path
from threading import Lock
from uuid import uuid4


_OUTPUT_DIR = Path(__file__).resolve().parent.parent / "outputs"
_LOG_PATH = _OUTPUT_DIR / "run.txt"
_LOCK = Lock()


def _blank_record() -> dict:
	return {
		"timestamp": "",
		"session_id": "",
		"filename": "",
		"event": "",
		"asr_text": "",
		"detected_language": "",
		"translated_text": "",
		"tts_provider": "",
		"audio_path": "",
		"error": "",
	}


_CURRENT_RECORD = _blank_record()


def _ensure_outputs_dir() -> None:
	_OUTPUT_DIR.mkdir(exist_ok=True)


def _utc_now() -> str:
	return datetime.now().strftime("%Y-%m-%d %H:%M")


def _language_label(language_code: str, default: str) -> str:
	code = (language_code or "").lower()
	if code in {"zh", "zh-cn", "zh_cn", "chinese"}:
		return "中文"
	if code in {"en", "en-us", "en_gb", "english"}:
		return "英文"
	if code in {"ja", "jpn", "japanese"}:
		return "日文"
	if code in {"ko", "kor", "korean"}:
		return "韩文"
	if code in {"fr", "fra", "french"}:
		return "法文"
	if code in {"de", "deu", "german"}:
		return "德文"
	if code in {"es", "spa", "spanish"}:
		return "西班牙文"
	return default or language_code or "翻译"


def _snapshot() -> dict:
	return deepcopy(_CURRENT_RECORD)


def log_event(event: str, **fields) -> dict:
	_ensure_outputs_dir()

	with _LOCK:
		# maintain a current record for context (filename, etc.)
		if event == "upload":
			_CURRENT_RECORD.clear()
			_CURRENT_RECORD.update(_blank_record())
			_CURRENT_RECORD["session_id"] = uuid4().hex
		elif not _CURRENT_RECORD.get("session_id"):
			_CURRENT_RECORD["session_id"] = uuid4().hex

		# Update known fields
		for key, value in fields.items():
			if key in _CURRENT_RECORD:
				_CURRENT_RECORD[key] = value

		_CURRENT_RECORD["timestamp"] = _utc_now()
		_CURRENT_RECORD["event"] = event

		# When translation completes, write a compact txt file (overwrite) with required fields
		if event == "translate":
			filename = _CURRENT_RECORD.get("filename", "")
			timestamp = _CURRENT_RECORD.get("timestamp", _utc_now())
			detected_lang = _CURRENT_RECORD.get("detected_language", "")
			source_language = fields.get("source_language", _CURRENT_RECORD.get("source_language", ""))
			asr_text = _CURRENT_RECORD.get("asr_text", fields.get("asr_text", ""))
			target_lang = fields.get("target_language", _CURRENT_RECORD.get("target_language", ""))
			translated_text = fields.get("translated_text", _CURRENT_RECORD.get("translated_text", ""))
			source_label = _language_label(detected_lang or source_language, "识别")
			target_label = _language_label(target_lang, "翻译")

			lines = []
			lines.append(f"时间：{timestamp}")
			lines.append(f"文件：{filename}")
			lines.append(f"{source_label}：{asr_text}")
			lines.append(f"{target_label}：{translated_text}")

			content = "\n".join(lines) + "\n"
			with open(_LOG_PATH, "w", encoding="utf-8") as log_file:
				log_file.write(content)

		# For other events, just update current record in memory and return snapshot
		snapshot = _snapshot()
		return snapshot


def log_error(error: str, **fields) -> dict:
	return log_event("error", error=error, **fields)


def get_log_path() -> Path:
	_ensure_outputs_dir()
	return _LOG_PATH