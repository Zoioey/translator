"use client";

export default function LanguageSelector({ value, onChange }) {
  const options = [
    { code: "auto", label: "自动检测" },
    { code: "zh", label: "中文" },
    { code: "en", label: "英文" },
    { code: "ja", label: "日文" },
    { code: "ko", label: "韩文" },
    { code: "fr", label: "法文" },
    { code: "de", label: "德文" },
    { code: "es", label: "西班牙文" },
  ];

  return (
    <div className="flex items-center space-x-2">
      <label className="text-sm text-gray-700">目标语言</label>
      <select
        value={value}
        onChange={(e) => onChange && onChange(e.target.value)}
        className="ml-2 px-3 py-1 border rounded-md text-sm"
      >
        {options.map((o) => (
          <option key={o.code} value={o.code}>
            {o.label}
          </option>
        ))}
      </select>
    </div>
  );
}
