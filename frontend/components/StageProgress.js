"use client";

export default function StageProgress({ stages = [] }) {
  return (
    <div className="space-y-2">
      {stages.map((s, idx) => (
        <div
          key={idx}
          className="flex items-center justify-between rounded-md border border-gray-200 bg-white px-3 py-2"
        >
          <div className="text-sm font-medium text-gray-800">{s.title}</div>
          <div
            className={`text-xs font-medium ${
              s.status === "完成"
                ? "text-emerald-600"
                : s.status === "处理中"
                ? "text-blue-600"
                : s.status === "失败"
                ? "text-red-600"
                : "text-gray-500"
            }`}
          >
            {s.status}
          </div>
        </div>
      ))}
    </div>
  );
}
