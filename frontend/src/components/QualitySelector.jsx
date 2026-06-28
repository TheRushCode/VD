import { SlidersHorizontal } from "lucide-react";

export default function QualitySelector({ formats, value, onChange }) {
  return (
    <label className="block">
      <span className="mb-2 flex items-center gap-2 text-sm font-semibold text-slate-200">
        <SlidersHorizontal size={16} />
        Quality
      </span>
      <select
        value={value}
        onChange={(event) => onChange(event.target.value)}
        className="h-12 w-full rounded-lg border border-white/10 bg-slate-950/70 px-4 text-sm font-medium text-white outline-none transition focus:border-teal-300 focus:ring-4 focus:ring-teal-300/10"
      >
        {formats.map((format) => (
          <option key={`${format.format_id}-${format.label}`} value={format.format_id}>
            {format.label} {format.filesize_label ? `- ${format.filesize_label}` : ""}
          </option>
        ))}
      </select>
    </label>
  );
}
