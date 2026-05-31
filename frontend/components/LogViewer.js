"use client";
import { useState } from "react";

export default function LogViewer() {
  const [logs, setLogs] = useState("");
  const [loading, setLoading] = useState(false);

  async function fetchLogs() {
    setLoading(true);
    try {
      const base =
        process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
      const urlResp = await fetch(`${base}/api/v1/download-url`);
      if (!urlResp.ok) throw new Error("no url");
      const { download_url } = await urlResp.json();
      const txtResp = await fetch(download_url);
      if (!txtResp.ok) throw new Error("no log");
      const text = await txtResp.text();
      setLogs(text);
    } catch (e) {
      setLogs(`无法获取日志: ${e.message}`);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mt-4">
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-medium text-gray-800">运行日志</h3>
        <div>
          <button
            onClick={fetchLogs}
            className="text-xs px-2 py-1 bg-gray-100 rounded-md"
          >
            {loading ? "加载中..." : "刷新"}
          </button>
        </div>
      </div>
      <pre className="mt-2 p-3 bg-gray-50 rounded text-sm whitespace-pre-wrap">
        {logs}
      </pre>
    </div>
  );
}
