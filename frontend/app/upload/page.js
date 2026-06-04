"use client";

import { useState } from "react";
import AudioUpload from "../../components/AudioUpload";
import StageProgress from "../../components/StageProgress";

export default function UploadPage() {
  const languageOptions = [
    { value: "auto", label: "自动检测" },
    { value: "zh", label: "中文" },
    { value: "en", label: "英文" },
    { value: "ja", label: "日文" },
    { value: "ko", label: "韩文" },
    { value: "fr", label: "法文" },
    { value: "de", label: "德文" },
    { value: "es", label: "西班牙文" },
  ];

  const [uploadResult, setUploadResult] = useState(null);
  const [asrResult, setAsrResult] = useState(null);
  const [translationResult, setTranslationResult] = useState(null);
  const [ttsResult, setTtsResult] = useState(null);
  const [asrStatus, setAsrStatus] = useState("");
  const [translationStatus, setTranslationStatus] = useState("");
  const [ttsStatus, setTtsStatus] = useState("");
  const [stageStates, setStageStates] = useState({
    upload: "idle",
    asr: "idle",
    translation: "idle",
    tts: "idle",
  });
  const [stageDurations, setStageDurations] = useState({
    uploadMs: null,
    asrMs: null,
    translationMs: null,
    ttsMs: null,
  });
  const [error, setError] = useState(null);
  const [currentPage, setCurrentPage] = useState(0); // 0: input, 1: output (mobile)
  const [selectedSourceLanguage, setSelectedSourceLanguage] = useState("auto");
  const [selectedTargetLanguage, setSelectedTargetLanguage] = useState("auto");
  const hasRightContent = Boolean(
    asrStatus ||
      asrResult ||
      translationStatus ||
      translationResult ||
      ttsStatus ||
      ttsResult
  );

  const stageOrder = ["upload", "asr", "translation", "tts"];

  const getStageLabel = (state) => {
    if (state === "done") return "完成";
    if (state === "loading") return "处理中";
    if (state === "error") return "失败";
    return "待开始";
  };

  const workflowStages = [
    { key: "upload", title: "上传", status: getStageLabel(stageStates.upload) },
    { key: "asr", title: "识别", status: getStageLabel(stageStates.asr) },
    {
      key: "translation",
      title: "翻译",
      status: getStageLabel(stageStates.translation),
    },
    { key: "tts", title: "合成", status: getStageLabel(stageStates.tts) },
  ];

  const completedStageCount = stageOrder.filter(
    (stageKey) => stageStates[stageKey] === "done"
  ).length;
  const activeStageCount = stageOrder.filter(
    (stageKey) => stageStates[stageKey] === "loading"
  ).length;
  const workflowProgress =
    completedStageCount === 0 && activeStageCount === 0
      ? 0
      : Math.min(100, completedStageCount * 25 + (activeStageCount ? 12 : 0));

  const currentStageLabel =
    stageStates.tts === "loading"
      ? "语音合成"
      : stageStates.translation === "loading"
      ? "翻译"
      : stageStates.asr === "loading"
      ? "语音识别"
      : stageStates.upload === "loading"
      ? "上传"
      : completedStageCount === 4
      ? "全部完成"
      : "等待开始";

  const formatDuration = (durationMs) => {
    if (durationMs == null) return null;
    if (durationMs >= 1000) {
      return `${(durationMs / 1000).toFixed(2)} 秒`;
    }
    return `${durationMs.toFixed(0)} 毫秒`;
  };

  const handleUploadSuccess = async (result) => {
    setUploadResult(result);
    setStageStates({
      upload: "done",
      asr: "loading",
      translation: "idle",
      tts: "idle",
    });
    setStageDurations({
      uploadMs: result.uploadDurationMs ?? null,
      asrMs: null,
      translationMs: null,
      ttsMs: null,
    });
    setError(null);
    setAsrResult(null);
    setTranslationResult(null);
    setTtsResult(null);
    setAsrStatus("正在开始语音识别...");

    try {
      // Call ASR endpoint with the uploaded file path
      const asrStart = performance.now();
      const API_BASE =
        process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
      const asrResponse = await fetch(`${API_BASE}/api/v1/asr`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ filepath: result.filepath }),
      });

      const asrData = await asrResponse.json();

      if (asrResponse.ok) {
        setAsrResult(asrData);
        setAsrStatus("语音识别完成！");
        setStageDurations((previous) => ({
          ...previous,
          asrMs: Math.max(0, performance.now() - asrStart),
        }));

        // Trigger translation after ASR completes
        await handleTranslation(
          asrData.transcription,
          asrData.detected_language
        );
      } else {
        setError(`语音识别错误：${asrData.error}`);
        setAsrStatus("");
      }
    } catch (err) {
      setError(`语音识别请求失败：${err.message}`);
      setAsrStatus("");
    }
  };

  const normalizeLanguage = (language) => {
    if (!language) return "auto";
    const lower = String(language).toLowerCase();
    if (lower.startsWith("zh")) return "zh";
    if (lower.startsWith("en")) return "en";
    if (lower.startsWith("ja")) return "ja";
    if (lower.startsWith("ko")) return "ko";
    if (lower.startsWith("fr")) return "fr";
    if (lower.startsWith("de")) return "de";
    if (lower.startsWith("es")) return "es";
    return lower;
  };

  const handleTranslation = async (text, sourceLanguage) => {
    setTranslationStatus("正在翻译文本...");
    setStageStates((previous) => ({
      ...previous,
      translation: "loading",
    }));
    const translationStart = performance.now();

    try {
      const detectedSource = normalizeLanguage(sourceLanguage);
      const effectiveSourceLanguage =
        selectedSourceLanguage === "auto"
          ? detectedSource
          : selectedSourceLanguage;

      const effectiveTargetLanguage =
        selectedTargetLanguage === "auto"
          ? effectiveSourceLanguage === "zh"
            ? "en"
            : "zh"
          : selectedTargetLanguage;

      if (
        effectiveSourceLanguage !== "auto" &&
        effectiveSourceLanguage === effectiveTargetLanguage
      ) {
        setError("源语言和目标语言不能相同，请重新选择");
        setTranslationStatus("");
        return;
      }

      const API_BASE =
        process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
      const translationResponse = await fetch(`${API_BASE}/api/v1/translate`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          text: text,
          source_language: effectiveSourceLanguage,
          target_language: effectiveTargetLanguage,
        }),
      });

      const translationData = await translationResponse.json();

      if (translationResponse.ok) {
        setTranslationResult(translationData);
        setTranslationStatus("翻译完成！");
        setStageStates((previous) => ({
          ...previous,
          translation: "done",
          tts: "loading",
        }));
        setStageDurations((previous) => ({
          ...previous,
          translationMs: Math.max(0, performance.now() - translationStart),
        }));

        // Trigger TTS for both original and translated text
        await handleTTS(
          text,
          effectiveSourceLanguage,
          translationData.translated_text,
          effectiveTargetLanguage
        );
      } else {
        setError(`翻译错误：${translationData.error}`);
        setTranslationStatus("");
        setStageStates((previous) => ({
          ...previous,
          translation: "error",
          tts: "idle",
        }));
      }
    } catch (err) {
      setError(`翻译请求失败：${err.message}`);
      setTranslationStatus("");
      setStageStates((previous) => ({
        ...previous,
        translation: "error",
        tts: "idle",
      }));
    }
  };

  const handleTTS = async (
    originalText,
    originalLanguage,
    translatedText,
    translatedLanguage
  ) => {
    setTtsStatus("正在生成语音...");
    setStageStates((previous) => ({
      ...previous,
      tts: "loading",
    }));
    const ttsStart = performance.now();

    try {
      // Generate TTS for translated text
      const API_BASE =
        process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
      const ttsResponse = await fetch(`${API_BASE}/api/v1/tts`, {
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
        setTtsStatus("语音合成完成！");
        setStageStates((previous) => ({
          ...previous,
          tts: "done",
        }));
        setStageDurations((previous) => ({
          ...previous,
          ttsMs: Math.max(0, performance.now() - ttsStart),
        }));
      } else {
        setError(`语音合成错误：${ttsData.error}`);
        setTtsStatus("");
        setStageStates((previous) => ({
          ...previous,
          tts: "error",
        }));
      }
    } catch (err) {
      setError(`语音合成请求失败：${err.message}`);
      setTtsStatus("");
      setStageStates((previous) => ({
        ...previous,
        tts: "error",
      }));
    }
  };

  const handleUploadError = (errorMessage) => {
    setError(errorMessage);
    setUploadResult(null);
    setStageStates({
      upload: "error",
      asr: "idle",
      translation: "idle",
      tts: "idle",
    });
  };

  return (
    <div className="min-h-screen bg-gray-50 py-3 px-2 sm:px-4 lg:py-6 lg:px-8">
      <div className="max-w-6xl mx-auto">
        <div className="text-center mb-3 lg:mb-6">
          <h1 className="text-2xl lg:text-3xl font-bold text-gray-900 mb-1 lg:mb-2">
            语音翻译器
          </h1>
          <p className="text-sm lg:text-lg text-gray-600">
            上传音频，完成识别、翻译与语音合成
          </p>
        </div>

        {/* Mobile: simple pager buttons */}
        <div className="block lg:hidden mb-2">
          <div className="flex rounded-md overflow-hidden border">
            <button
              onClick={() => setCurrentPage(0)}
              className={`w-1/2 py-1.5 text-xs ${
                currentPage === 0 ? "bg-slate-500 font-medium" : "bg-slate-300"
              }`}
            >
              输入
            </button>
            <button
              onClick={() => setCurrentPage(1)}
              className={`w-1/2 py-1.5 text-xs ${
                currentPage === 1 ? "bg-slate-500 font-medium" : "bg-slate-300"
              }`}
            >
              输出
            </button>
          </div>
        </div>

        <div className="lg:flex lg:items-stretch">
          {/* Left column: upload + settings */}
          <div className="lg:w-1/2">
            <div
              className={`bg-white rounded-lg p-2 lg:p-4 mb-3 lg:mb-6 h-full ${
                currentPage !== 0 && "hidden lg:block"
              }`}
            >
              <div className="bg-gray-100 rounded-lg shadow-md p-3 lg:p-6 mx-1 lg:mx-4 h-full">
                <div className="mb-3 rounded-md border border-gray-200 bg-gray-100 p-2 lg:p-3">
                  <h3 className="mb-2 text-sm lg:text-base font-medium text-gray-800">
                    语言设置
                  </h3>
                  <div className="grid grid-cols-2 gap-2 lg:gap-3">
                    <div>
                      <label className="mb-1 block text-xs lg:text-sm text-gray-700">
                        源语言
                      </label>
                      <select
                        value={selectedSourceLanguage}
                        onChange={(e) =>
                          setSelectedSourceLanguage(e.target.value)
                        }
                        className="w-full rounded-md border border-gray-300 bg-white px-2 py-1.5 text-black text-xs lg:text-sm"
                      >
                        {languageOptions.map((option) => (
                          <option
                            key={`source-${option.value}`}
                            value={option.value}
                          >
                            {option.label}
                          </option>
                        ))}
                      </select>
                    </div>
                    <div>
                      <label className="mb-1 block text-xs lg:text-sm text-gray-700">
                        目标语言
                      </label>
                      <select
                        value={selectedTargetLanguage}
                        onChange={(e) =>
                          setSelectedTargetLanguage(e.target.value)
                        }
                        className="w-full rounded-md border border-gray-300 bg-white px-2 py-1.5 text-black text-xs lg:text-sm"
                      >
                        {languageOptions.map((option) => (
                          <option
                            key={`target-${option.value}`}
                            value={option.value}
                          >
                            {option.label}
                          </option>
                        ))}
                      </select>
                    </div>
                  </div>
                </div>

                <AudioUpload
                  onUploadSuccess={handleUploadSuccess}
                  canDownload={!!translationResult}
                />
                {(uploadResult || error) && (
                  <div className="mt-3 mb-1 rounded-md bg-gray-100 p-2 lg:p-4 shadow-sm">
                    <h3 className="mb-2 text-base lg:text-lg font-semibold text-gray-800">
                      上传结果
                    </h3>

                    {uploadResult && (
                      <div className="rounded-md border border-green-200 bg-green-50 p-2 lg:p-4">
                        <h4 className="mb-1 lg:mb-2 text-sm lg:text-base font-medium text-green-800">
                          上传成功！
                        </h4>
                        <ul className="space-y-1 text-xs lg:text-sm text-gray-800">
                          <li>
                            <span className="font-medium">文件名：</span>
                            {uploadResult.filename}
                          </li>
                          <li>
                            <span className="font-medium">大小：</span>
                            {uploadResult.size} 字节
                          </li>
                        </ul>
                        <div className="mt-2 grid grid-cols-2 gap-x-4 gap-y-1 text-[11px] lg:text-xs text-gray-700">
                          <div>
                            <span className="font-medium">上传耗时：</span>
                            {formatDuration(stageDurations.uploadMs) || "-"}
                          </div>
                          <div>
                            <span className="font-medium">识别耗时：</span>
                            {formatDuration(stageDurations.asrMs) || "-"}
                          </div>
                          <div>
                            <span className="font-medium">翻译耗时：</span>
                            {formatDuration(stageDurations.translationMs) ||
                              "-"}
                          </div>
                          <div>
                            <span className="font-medium">合成耗时：</span>
                            {formatDuration(stageDurations.ttsMs) || "-"}
                          </div>
                        </div>
                      </div>
                    )}

                    {error && (
                      <div className="rounded-md border border-red-200 bg-red-50 p-2 lg:p-4">
                        <h4 className="mb-1 lg:mb-2 text-sm lg:text-base font-medium text-red-800">
                          错误
                        </h4>
                        <p className="text-xs lg:text-sm text-gray-800">
                          {error}
                        </p>
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>

            {/* On mobile show supported formats below input */}
            <div
              className={`block lg:hidden ${
                currentPage !== 0 ? "hidden" : "block"
              }`}
            >
              <div className="bg-white rounded-lg shadow-md p-4">
                <p className="text-xs text-gray-500">支持格式：MP3、WAV、M4A</p>
              </div>
            </div>
          </div>

          {/* Right column: results */}
          <div className="lg:w-1/2 lg:flex lg:flex-col">
            <div
              className={` ${
                currentPage !== 1 && "hidden lg:block"
              } bg-gray-100 rounded-lg p-2 lg:p-4 h-full`}
            >
              <div
                className={`bg-white rounded-lg shadow-md p-3 lg:p-6 mx-1 lg:mx-4 h-full ${
                  !hasRightContent ? "min-h-[360px]" : ""
                }`}
              >
                {(asrStatus || asrResult) && (
                  <div className="bg-white mb-3 lg:mb-4">
                    <h2 className="text-base lg:text-xl font-semibold mb-2 lg:mb-4 text-gray-800">
                      1. 语音识别（ASR）
                    </h2>

                    {asrStatus && !asrResult && (
                      <div className="bg-blue-50 border border-blue-200 rounded-md p-2 lg:p-4">
                        <h3 className="font-medium text-blue-800 text-sm lg:text-base mb-1 lg:mb-2">
                          处理中...
                        </h3>
                        <p className="text-xs lg:text-sm text-blue-700">
                          {asrStatus}
                        </p>
                      </div>
                    )}

                    {asrResult && (
                      <div className="bg-purple-50 border border-purple-200 rounded-md p-2 lg:p-4 mx-1 lg:mx-4">
                        <h3 className="font-medium text-purple-800 text-sm lg:text-base mb-1 lg:mb-2">
                          原文
                        </h3>
                        <div className="mt-1 lg:mt-2 p-2 lg:p-3 bg-white rounded border max-h-36 lg:max-h-40 overflow-auto">
                          <p className="text-xs lg:text-sm text-gray-800 whitespace-pre-wrap">
                            {asrResult.transcription}
                          </p>
                        </div>
                        <p className="mt-1 lg:mt-2 text-xs lg:text-sm text-purple-700">
                          <span className="font-medium">语言：</span>
                          {asrResult.detected_language}
                        </p>
                      </div>
                    )}
                  </div>
                )}

                {(translationStatus || translationResult) && (
                  <div className="bg-white mb-3 lg:mb-4">
                    <h2 className="text-base lg:text-xl font-semibold mb-2 lg:mb-4 text-gray-800">
                      2. 翻译
                    </h2>

                    {translationStatus && !translationResult && (
                      <div className="bg-blue-50 border border-blue-200 rounded-md p-2 lg:p-4">
                        <h3 className="font-medium text-blue-800 text-sm lg:text-base mb-1 lg:mb-2">
                          处理中...
                        </h3>
                        <p className="text-xs lg:text-sm text-blue-700">
                          {translationStatus}
                        </p>
                      </div>
                    )}

                    {translationResult && (
                      <div className="bg-emerald-50 border border-emerald-200 rounded-md p-2 lg:p-4 mx-1 lg:mx-4">
                        <h3 className="font-medium text-emerald-800 text-sm lg:text-base mb-1 lg:mb-2">
                          译文
                        </h3>
                        <div className="mt-1 lg:mt-2 p-2 lg:p-3 bg-white rounded border max-h-36 lg:max-h-40 overflow-auto">
                          <p className="text-xs lg:text-sm text-gray-800 whitespace-pre-wrap">
                            {translationResult.translated_text}
                          </p>
                        </div>
                        <p className="mt-1 lg:mt-2 text-xs lg:text-sm text-emerald-700">
                          <span className="font-medium">语言：</span>
                          {translationResult.target_language}
                        </p>
                      </div>
                    )}
                  </div>
                )}

                {(ttsStatus || ttsResult) && (
                  <div className="bg-white mb-3 lg:mb-4">
                    <h2 className="text-base lg:text-xl font-semibold mb-2 lg:mb-4 text-gray-800">
                      3. 语音合成（TTS）
                    </h2>

                    {ttsStatus && !ttsResult && (
                      <div className="bg-blue-50 border border-blue-200 rounded-md p-2 lg:p-4">
                        <h3 className="font-medium text-blue-800 text-sm lg:text-base mb-1 lg:mb-2">
                          处理中...
                        </h3>
                        <p className="text-xs lg:text-sm text-blue-700">
                          {ttsStatus}
                        </p>
                      </div>
                    )}

                    {ttsResult && (
                      <div className="bg-indigo-50 border border-indigo-200 rounded-md p-2 lg:p-4 mx-1 lg:mx-4">
                        <h3 className="font-medium text-indigo-800 text-sm lg:text-base mb-1 lg:mb-2">
                          音频播放器
                        </h3>
                        <div className="mt-2 lg:mt-3">
                          <audio
                            key={Date.now()}
                            controls
                            src={`${
                              process.env.NEXT_PUBLIC_API_BASE_URL ||
                              "http://localhost:8000"
                            }/api/v1/audio?t=${Date.now()}`}
                            className="w-full"
                          >
                            浏览器不支持音频播放。
                          </audio>
                        </div>
                        <p className="mt-1 lg:mt-2 text-xs lg:text-sm text-indigo-700">
                          <span className="font-medium">语言：</span>
                          {ttsResult.language}
                        </p>
                      </div>
                    )}
                  </div>
                )}

                {!hasRightContent && (
                  <div className="flex h-full min-h-[280px] items-center justify-center text-sm text-gray-500">
                    暂无输出内容
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
