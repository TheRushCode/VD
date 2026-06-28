import { Download, Loader2 } from "lucide-react";

export default function DownloadButton({ disabled, loading, onClick }) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled || loading}
      className="group flex min-h-14 w-full items-center justify-center gap-3 rounded-lg bg-gradient-to-r from-teal-300 via-cyan-300 to-amber-200 px-5 py-4 text-base font-extrabold text-slate-950 shadow-glow transition hover:-translate-y-0.5 hover:shadow-2xl disabled:cursor-not-allowed disabled:opacity-55 disabled:hover:translate-y-0"
    >
      {loading ? <Loader2 className="animate-spin" size={21} /> : <Download className="transition group-hover:translate-y-0.5" size={21} />}
      Download
    </button>
  );
}
