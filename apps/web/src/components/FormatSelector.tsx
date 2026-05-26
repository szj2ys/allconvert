"use client";

import { FORMAT_CATEGORIES } from "@/lib/api";

interface FormatSelectorProps {
  selectedFormat: string;
  onFormatChange: (format: string) => void;
  sourceCategory?: string | null;
}

export default function FormatSelector({
  selectedFormat,
  onFormatChange,
  sourceCategory,
}: FormatSelectorProps) {
  const categories = sourceCategory
    ? { [sourceCategory]: FORMAT_CATEGORIES[sourceCategory as keyof typeof FORMAT_CATEGORIES] }
    : FORMAT_CATEGORIES;

  return (
    <div className="w-full">
      <label className="block text-sm font-medium text-gray-700 mb-2">
        Convert to
      </label>
      <select
        value={selectedFormat}
        onChange={(e) => onFormatChange(e.target.value)}
        className="w-full px-4 py-3 border border-gray-300 rounded-lg text-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
      >
        <option value="">Select format...</option>
        {Object.entries(categories).map(([cat, { label, formats }]) => (
          <optgroup key={cat} label={label}>
            {formats.map((fmt) => (
              <option key={fmt} value={fmt}>
                .{fmt.toUpperCase()}
              </option>
            ))}
          </optgroup>
        ))}
      </select>
    </div>
  );
}
