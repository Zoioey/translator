"use client";

import { useState } from "react";

export default function AudioUpload({
  onUploadSuccess,
  onUploadError,
  canDownload = false,
}) {
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploadStatus, setUploadStatus] = useState("");
  const [uploadProgress, setUploadProgress] = useState(0);
  const [isUploading, setIsUploading] = useState(false);

  const handleFileChange = (event) => {
    const file = event.target.files[0];
    if (file) {
      const allowedTypes = [
        "audio/mpeg",
        "audio/wav",
        "audio/x-m4a",
        "audio/mp4",
      ];

      if (!allowedTypes.includes(file.type)) {
        alert("请选择有效的音频文件（MP3、WAV、M4A）");
        return;
      }

      setSelectedFile(file);
      setUploadStatus("");
      setUploadProgress(0);
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      alert("请先选择音频文件");
      return;
    }

    setIsUploading(true);
    setUploadStatus("上传中...");
    const uploadStart = performance.now();

    const formData = new FormData();
    formData.append("file", selectedFile);

    try {
      const API_BASE =
        process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
      const response = await fetch(`${API_BASE}/api/v1/upload`, {
        method: "POST",
        body: formData,
      });

      const result = await response.json();
      const uploadDurationMs = Math.max(0, performance.now() - uploadStart);

      if (response.ok) {
        setUploadStatus("上传成功！");
        setUploadProgress(100);
        if (onUploadSuccess) {
          onUploadSuccess({
            ...result,
            uploadDurationMs,
          });
        }
      } else {
        setUploadStatus(`上传失败：${result.error || "未知错误"}`);
        setUploadProgress(0);
        if (onUploadError) {
          onUploadError(result.error || "上传失败，请重试");
        }
      }
    } catch (error) {
      setUploadStatus(`上传错误：${error.message}`);
      setUploadProgress(0);
      if (onUploadError) {
        onUploadError(error.message || "上传请求失败");
      }
      console.error("Upload error:", error);
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="max-w-md mx-auto bg-gray-100 p-3 sm:p-4 lg:p-6 rounded-lg ">
      <h2 className="text-base sm:text-lg lg:text-xl font-semibold mb-2 lg:mb-4 text-black">
        音频上传
      </h2>

      <div className="mb-3 lg:mb-4">
        <label className="block text-xs sm:text-sm font-medium text-black mb-1 lg:mb-2">
          选择音频文件
        </label>
        <input
          type="file"
          accept="audio/mpeg,audio/wav,audio/x-m4a,audio/mp4"
          onChange={handleFileChange}
          disabled={isUploading}
          className="block w-full text-xs sm:text-sm text-gray-500 file:mr-2 lg:file:mr-4 file:py-1.5 lg:file:py-2 file:px-2 lg:file:px-4 file:rounded-md file:border-0 file:text-xs sm:file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100 disabled:opacity-50 disabled:cursor-not-allowed"
        />

        {selectedFile && (
          <div className="mt-2 p-2 lg:p-3 bg-gray-50 rounded-md">
            <p className="text-xs sm:text-sm text-black">
              已选择：<span className="font-medium">{selectedFile.name}</span>
            </p>
            <p className="text-xs sm:text-sm text-black">
              大小：{(selectedFile.size / 1024 / 1024).toFixed(2)} MB
            </p>
          </div>
        )}
      </div>

      <button
        onClick={handleUpload}
        disabled={!selectedFile || isUploading}
        className={`w-full py-1.5 lg:py-2 px-3 lg:px-4 rounded-md text-white text-sm lg:text-base font-medium ${
          !selectedFile || isUploading
            ? "bg-gray-400 cursor-not-allowed"
            : "bg-blue-600 hover:bg-blue-700"
        }`}
      >
        {isUploading ? "上传中..." : "上传音频"}
      </button>

      <button
        onClick={async () => {
          try {
            const API_BASE =
              process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
            const resp = await fetch(`${API_BASE}/api/v1/download-url`);
            if (!resp.ok) throw new Error("获取下载链接失败");
            const data = await resp.json();
            const url = data?.download_url;
            if (!url) throw new Error("未返回下载链接");

            const a = document.createElement("a");
            a.href = url;
            a.download = "run.txt";
            document.body.appendChild(a);
            a.click();
            a.remove();
          } catch (err) {
            console.error("Download error:", err);
            alert("导出失败，请检查后端是否运行");
          }
        }}
        disabled={!canDownload}
        className={`w-full py-1.5 lg:py-2 mt-2 lg:mt-3 px-3 lg:px-4 rounded-md text-white text-sm lg:text-base font-medium ${
          !canDownload
            ? "bg-gray-400 cursor-not-allowed"
            : "bg-green-600 hover:bg-green-700"
        }`}
      >
        导出翻译结果
      </button>

      {(uploadStatus || uploadProgress > 0) && (
        <div className="mt-3 lg:mt-4">
          <div className="flex justify-between text-xs sm:text-sm text-black mb-1">
            <span>状态：</span>
            <span>{uploadProgress}%</span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2.5">
            <div
              className="bg-blue-600 h-2.5 rounded-full transition-all duration-300 ease-in-out"
              style={{ width: `${uploadProgress}%` }}
            ></div>
          </div>
          <p
            className={`mt-1.5 lg:mt-2 text-xs sm:text-sm ${
              uploadStatus.includes("失败") || uploadStatus.includes("错误")
                ? "text-red-600"
                : "text-black"
            }`}
          >
            {uploadStatus}
          </p>
        </div>
      )}

      <div className="mt-3 lg:mt-4 text-[11px] sm:text-xs text-black/70">
        <p>支持格式：MP3、WAV、M4A</p>
      </div>
    </div>
  );
}
