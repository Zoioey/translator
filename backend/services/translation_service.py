from typing import Optional, Dict, Any
from deep_translator import GoogleTranslator

class TranslationService:
    def __init__(self):
        print("Initializing Translation Service with deep-translator...")
        self.service_ready = True
        # Map common language codes to deep-translator language codes
        self.lang_map = {
            'en': 'english',
            'zh': 'chinese (simplified)',
            'zh-CN': 'chinese (simplified)',
            'zh-TW': 'chinese (traditional)',
            'es': 'spanish',
            'fr': 'french',
            'de': 'german',
            'ja': 'japanese',
            'ko': 'korean',
            'ru': 'russian',
            'pt': 'portuguese',
            'it': 'italian',
            'ar': 'arabic',
            'auto': 'auto'
        }

    def translate(self, text: str, source_lang: str, target_lang: str) -> Optional[Dict[str, Any]]:
        """
        Translate text from source language to target language using deep-translator

        Args:
            text: Text to translate
            source_lang: Source language code (e.g., 'en', 'zh', 'auto')
            target_lang: Target language code (e.g., 'zh', 'en')

        Returns:
            Dict with translated_text and metadata
        """
        try:
            if not text or len(text.strip()) == 0:
                raise ValueError("Text cannot be empty")

            if len(text) > 5000:
                raise ValueError("Text exceeds maximum length of 5000 characters")

            # Map input codes to deep-translator language names
            source_lang_mapped = self.lang_map.get(source_lang, source_lang)
            target_lang_mapped = self.lang_map.get(target_lang, target_lang)

            # Validate mapped language codes
            if source_lang_mapped == source_lang and source_lang not in ['auto'] and source_lang not in self.lang_map:
                raise ValueError(f"Unsupported source language: {source_lang}")
            if target_lang_mapped == target_lang and target_lang not in self.lang_map:
                raise ValueError(f"Unsupported target language: {target_lang}")

            print(f"Translating ({source_lang_mapped} → {target_lang_mapped}): {text[:50]}...")

            # Create translator instance
            # deep-translator expects language names, not codes
            translator = GoogleTranslator(source_auto=(source_lang == 'auto'),
                                         source=source_lang_mapped if source_lang != 'auto' else 'auto',
                                         target=target_lang_mapped)
            translated_text = translator.translate(text)

            result = {
                "translated_text": translated_text,
                "original_text": text,
                "source_language": source_lang,
                "target_language": target_lang
            }

            print(f"Translation complete: {translated_text[:50]}...")
            return result

        except ValueError as e:
            print(f"Validation error: {str(e)}")
            return {
                "error": str(e),
                "translated_text": None,
                "original_text": text
            }
        except Exception as e:
            print(f"Translation error: {str(e)}")
            return {
                "error": str(e),
                "translated_text": None,
                "original_text": text
            }

# Global singleton instance
translation_service = TranslationService()

