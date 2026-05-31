"use client";

import { useState } from "react";

export default function AudioUpload({ onUploadSuccess, canDownload = false }) {
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploadStatus, setUploadStatus] = useState("");
  const [uploadProgress, setUploadProgress] = useState(0);
  const [isUploading, setIsUploading] = useState(false);

  const handleFileChange = (event) => {
    const file = event.target.files[0];
    if (file) {
      // Validate file type
      const allowedTypes = [
        "audio/mpeg",
        "audio/wav",
        "audio/x-m4a",
        "audio/mp4",
      ];
      if (!allowedTypes.includes(file.type)) {
        alert("Please select a valid audio file (MP3, WAV, M4A)");
        return;
      }

      setSelectedFile(file);
      setUploadStatus("");
      setUploadProgress(0);
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      alert("Please select an audio file first");
      return;
    }

    setIsUploading(true);
    setUploadStatus("Uploading...");

    const formData = new FormData();
    formData.append("file", selectedFile);

    try {
      const response = await fetch("http://localhost:8000/api/v1/upload", {
        method: "POST",
        body: formData,
      });

      const result = await response.json();

      if (response.ok) {
        setUploadStatus("Upload successful!");
        setUploadProgress(100);
        if (onUploadSuccess) {
          onUploadSuccess(result);
        }
      } else {
        setUploadStatus(`Upload failed: ${result.error || "Unknown error"}`);
      }
    } catch (error) {
      setUploadStatus(`Upload error: ${error.message}`);
      console.error("Upload error:", error);
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="max-w-md mx-auto bg-white p-6 rounded-lg shadow-md">
      <h2 className="text-xl font-semibold mb-4 text-gray-800">Audio Upload</h2>

      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Select Audio File
        </label>
        <input
          type="file"
          accept="audio/mpeg,audio/wav,audio/x-m4a,audio/mp4"
          onChange={handleFileChange}
          disabled={isUploading}
          className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100 disabled:opacity-50 disabled:cursor-not-allowed"
        />

        {selectedFile && (
          <div className="mt-2 p-3 bg-gray-50 rounded-md">
            <p className="text-sm text-gray-600">
              Selected: <span className="font-medium">{selectedFile.name}</span>
            </p>
            <p className="text-sm text-gray-600">
              Size: {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
            </p>
          </div>
        )}
      </div>

      <button
        onClick={handleUpload}
        disabled={!selectedFile || isUploading}
        className={`w-full py-2 px-4 rounded-md text-white font-medium ${
          !selectedFile || isUploading
            ? "bg-gray-400 cursor-not-allowed"
            : "bg-blue-600 hover:bg-blue-700"
        }`}
      >
        {isUploading ? "Uploading..." : "Upload Audio"}
      </button>

      <button
        onClick={async () => {
          try {
            const resp = await fetch(
              "http://localhost:8000/api/v1/download-url"
            );
            if (!resp.ok) throw new Error("Failed to get download URL");
            const data = await resp.json();
            const url = data?.download_url;
            if (!url) throw new Error("No download URL returned");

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
        className={`w-full py-2 mt-3 px-4 rounded-md text-white font-medium ${
          !canDownload
            ? "bg-gray-400 cursor-not-allowed"
            : "bg-green-600 hover:bg-green-700"
        }`}
      >
        导出翻译结果
      </button>

      {(uploadStatus || uploadProgress > 0) && (
        <div className="mt-4">
          <div className="flex justify-between text-sm text-gray-600 mb-1">
            <span>Status:</span>
            <span>{uploadProgress}%</span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2.5">
            <div
              className="bg-blue-600 h-2.5 rounded-full transition-all duration-300 ease-in-out"
              style={{ width: `${uploadProgress}%` }}
            ></div>
          </div>
          <p
            className={`mt-2 text-sm ${
              uploadStatus.includes("failed") || uploadStatus.includes("error")
                ? "text-red-600"
                : "text-gray-600"
            }`}
          >
            {uploadStatus}
          </p>
        </div>
      )}

      <div className="mt-4 text-xs text-gray-500">
        <p>Supported formats: MP3, WAV, M4A</p>
      </div>
    </div>
  );
}
