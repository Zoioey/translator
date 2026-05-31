"use client";

import { useState, useEffect } from "react";

export default function TestApiPage() {
  const [status, setStatus] = useState(null);
  const [backendData, setBackendData] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    const testApiConnection = async () => {
      try {
        setStatus("正在连接后端...");

        // 使用前端的服务模块来请求后端API
        const response = await fetch("http://localhost:8000/health");

        if (!response.ok) {
          throw new Error(`HTTP 错误！状态码：${response.status}`);
        }

        const data = await response.json();
        setBackendData(data);
        setStatus("已成功连接后端 API！");
      } catch (err) {
        setError(err.message);
        setStatus("连接后端 API 失败。");
      }
    };

    testApiConnection();
  }, []);

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-md w-full space-y-8">
        <div>
          <h2 className="mt-6 text-center text-3xl font-extrabold text-gray-900">
            API 连接测试
          </h2>
          <p className="mt-2 text-center text-sm text-gray-600">
            测试前端直连后端
          </p>
        </div>
        <div className="mt-8 bg-white py-8 px-4 shadow sm:rounded-lg sm:px-10">
          <div className="space-y-4">
            <div className="text-lg font-medium text-gray-800">
              状态：{status}
            </div>
            {backendData && (
              <div className="bg-green-50 p-4 rounded-md">
                <h3 className="text-md font-medium text-green-800">
                  后端响应：
                </h3>
                <pre className="mt-2 text-sm text-green-700">
                  {JSON.stringify(backendData, null, 2)}
                </pre>
              </div>
            )}
            {error && (
              <div className="bg-red-50 p-4 rounded-md">
                <h3 className="text-md font-medium text-red-800">错误：</h3>
                <p className="mt-1 text-sm text-red-700">{error}</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
