"use client";

import { useState } from "react";
import AudioUpload from "../../components/AudioUpload";

export default function UploadPage() {
  const [uploadResult, setUploadResult] = useState(null);
  const [asrResult, setAsrResult] = useState(null);
  const [translationResult, setTranslationResult] = useState(null);
  const [ttsResult, setTtsResult] = useState(null);
  const [asrStatus, setAsrStatus] = useState("");
  const [translationStatus, setTranslationStatus] = useState("");
  const [ttsStatus, setTtsStatus] = useState("");
  const [error, setError] = useState(null);

  const handleUploadSuccess = async (result) => {
    setUploadResult(result);
    setError(null);
    setAsrResult(null);
    setTranslationResult(null);
    setTtsResult(null);
    setAsrStatus("Starting ASR transcription...");

    try {
      // Call ASR endpoint with the uploaded file path
      const asrResponse = await fetch("http://localhost:8000/api/v1/asr", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ filepath: result.filepath }),
      });

      const asrData = await asrResponse.json();

      if (asrResponse.ok) {
        setAsrResult(asrData);
        setAsrStatus("ASR transcription completed!");

        // Trigger translation after ASR completes
        await handleTranslation(
          asrData.transcription,
          asrData.detected_language
        );
      } else {
        setError(`ASR Error: ${asrData.error}`);
        setAsrStatus("");
      }
    } catch (err) {
      setError(`ASR Request failed: ${err.message}`);
      setAsrStatus("");
    }
  };

  const handleTranslation = async (text, sourceLanguage) => {
    setTranslationStatus("Translating text...");

    try {
      // Determine target language (opposite of source)
      const targetLanguage =
        sourceLanguage === "zh" || sourceLanguage === "zh-CN" ? "en" : "zh";

      const translationResponse = await fetch(
        "http://localhost:8000/api/v1/translate",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            text: text,
            source_language: sourceLanguage,
            target_language: targetLanguage,
          }),
        }
      );

      const translationData = await translationResponse.json();

      if (translationResponse.ok) {
        setTranslationResult(translationData);
        setTranslationStatus("Translation completed!");

        // Trigger TTS for both original and translated text
        await handleTTS(
          text,
          sourceLanguage,
          translationData.translated_text,
          targetLanguage
        );
      } else {
        setError(`Translation Error: ${translationData.error}`);
        setTranslationStatus("");
      }
    } catch (err) {
      setError(`Translation Request failed: ${err.message}`);
      setTranslationStatus("");
    }
  };

  const handleTTS = async (
    originalText,
    originalLanguage,
    translatedText,
    translatedLanguage
  ) => {
    setTtsStatus("Generating speech...");

    try {
      // Generate TTS for translated text
      const ttsResponse = await fetch("http://localhost:8000/api/v1/tts", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          text: translatedText,
          language: translatedLanguage,
        }),
      });

      const ttsData = await ttsResponse.json();

      if (ttsResponse.ok) {
        setTtsResult(ttsData);
        setTtsStatus("Speech synthesis completed!");
      } else {
        setError(`TTS Error: ${ttsData.error}`);
        setTtsStatus("");
      }
    } catch (err) {
      setError(`TTS Request failed: ${err.message}`);
      setTtsStatus("");
    }
  };

  const handleUploadError = (errorMessage) => {
    setError(errorMessage);
    setUploadResult(null);
  };

  return (
    <div className="min-h-screen bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-3xl mx-auto">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            Speech Translator
          </h1>
          <p className="text-lg text-gray-600">
            Upload audio to transcribe, translate, and synthesize speech
          </p>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6 mb-8">
          <AudioUpload
            onUploadSuccess={handleUploadSuccess}
            canDownload={!!translationResult}
          />
        </div>

        {(uploadResult || error) && (
          <div className="bg-white rounded-lg shadow-md p-6 mb-8">
            <h2 className="text-xl font-semibold mb-4 text-gray-800">
              Upload Result
            </h2>

            {uploadResult && (
              <div className="bg-green-50 border border-green-200 rounded-md p-4">
                <h3 className="font-medium text-green-800 mb-2">
                  Upload Success!
                </h3>
                <ul className="text-sm text-green-700 space-y-1">
                  <li>
                    <span className="font-medium">Filename:</span>{" "}
                    {uploadResult.filename}
                  </li>
                  <li>
                    <span className="font-medium">Size:</span>{" "}
                    {uploadResult.size} bytes
                  </li>
                </ul>
              </div>
            )}

            {error && (
              <div className="bg-red-50 border border-red-200 rounded-md p-4">
                <h3 className="font-medium text-red-800 mb-2">Error</h3>
                <p className="text-sm text-red-700">{error}</p>
              </div>
            )}
          </div>
        )}

        {(asrStatus || asrResult) && (
          <div className="bg-white rounded-lg shadow-md p-6 mb-8">
            <h2 className="text-xl font-semibold mb-4 text-gray-800">
              1. Transcription (ASR)
            </h2>

            {asrStatus && !asrResult && (
              <div className="bg-blue-50 border border-blue-200 rounded-md p-4">
                <h3 className="font-medium text-blue-800 mb-2">
                  Processing...
                </h3>
                <p className="text-sm text-blue-700">{asrStatus}</p>
              </div>
            )}

            {asrResult && (
              <div className="bg-purple-50 border border-purple-200 rounded-md p-4">
                <h3 className="font-medium text-purple-800 mb-2">
                  Original Text
                </h3>
                <div className="mt-2 p-3 bg-white rounded border">
                  <p className="text-gray-800">{asrResult.transcription}</p>
                </div>
                <p className="mt-2 text-sm text-purple-700">
                  <span className="font-medium">Language:</span>{" "}
                  {asrResult.detected_language}
                </p>
              </div>
            )}
          </div>
        )}

        {(translationStatus || translationResult) && (
          <div className="bg-white rounded-lg shadow-md p-6 mb-8">
            <h2 className="text-xl font-semibold mb-4 text-gray-800">
              2. Translation
            </h2>

            {translationStatus && !translationResult && (
              <div className="bg-blue-50 border border-blue-200 rounded-md p-4">
                <h3 className="font-medium text-blue-800 mb-2">
                  Processing...
                </h3>
                <p className="text-sm text-blue-700">{translationStatus}</p>
              </div>
            )}

            {translationResult && (
              <div className="bg-emerald-50 border border-emerald-200 rounded-md p-4">
                <h3 className="font-medium text-emerald-800 mb-2">
                  Translated Text
                </h3>
                <div className="mt-2 p-3 bg-white rounded border">
                  <p className="text-gray-800">
                    {translationResult.translated_text}
                  </p>
                </div>
                <p className="mt-2 text-sm text-emerald-700">
                  <span className="font-medium">Language:</span>{" "}
                  {translationResult.target_language}
                </p>
              </div>
            )}
          </div>
        )}

        {(ttsStatus || ttsResult) && (
          <div className="bg-white rounded-lg shadow-md p-6 mb-8">
            <h2 className="text-xl font-semibold mb-4 text-gray-800">
              3. Speech Synthesis (TTS)
            </h2>

            {ttsStatus && !ttsResult && (
              <div className="bg-blue-50 border border-blue-200 rounded-md p-4">
                <h3 className="font-medium text-blue-800 mb-2">
                  Processing...
                </h3>
                <p className="text-sm text-blue-700">{ttsStatus}</p>
              </div>
            )}

            {ttsResult && (
              <div className="bg-indigo-50 border border-indigo-200 rounded-md p-4">
                <h3 className="font-medium text-indigo-800 mb-2">
                  Audio Player
                </h3>
                <div className="mt-3">
                  <audio controls className="w-full">
                    <source
                      src={`http://localhost:8000/${ttsResult.audio_path}`}
                      type="audio/mpeg"
                    />
                    Your browser does not support the audio element.
                  </audio>
                </div>
                <p className="mt-2 text-sm text-indigo-700">
                  <span className="font-medium">Language:</span>{" "}
                  {ttsResult.language}
                </p>
              </div>
            )}
          </div>
        )}

        <div className="mt-8 text-center text-sm text-gray-500">
          <p>Supported formats: MP3, WAV, M4A</p>
        </div>
      </div>
    </div>
  );
}
