import { CheckCircle2, Clock3, Gauge, HardDriveDownload } from "lucide-react";

export default function ProgressBar({ progress, onDownloadFile }) {
  if (!progress) return null;

  const percentage = Math.min(100, Math.max(0, Number(progress.percentage || 0)));
  const complete = progress.status === "complete";
  const failed = progress.status === "error";

  return (
    <section className="glass rounded-xl p-5">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div>
          <p className="text-sm font-semibold uppercase tracking-[0.18em] text-teal-200">
            {complete ? "Download Complete" : failed ? "Download Failed" : progress.message || "Downloading..."}
          </p>
          <p className="mt-1 text-3xl font-black text-white">{percentage.toFixed(0)}%</p>
        </div>
        {complete && <CheckCircle2 className="text-teal-300" size={34} />}
      </div>

      <div className="h-4 overflow-hidden rounded-full bg-slate-950/80 ring-1 ring-white/10">
        <div
          className={`h-full rounded-full transition-all duration-500 ${failed ? "bg-red-400" : "bg-gradient-to-r from-teal-300 via-cyan-300 to-amber-200"}`}
          style={{ width: `${percentage}%` }}
        />
      </div>

      {failed ? (
        <p className="mt-4 rounded-lg border border-red-400/30 bg-red-500/10 p-4 text-sm text-red-100">{progress.message}</p>
      ) : (
        <div className="mt-5 grid gap-3 sm:grid-cols-3">
          <Metric icon={<Gauge size={18} />} label="Speed" value={progress.speed || "0 MB/s"} />
          <Metric icon={<HardDriveDownload size={18} />} label="Downloaded" value={`${progress.downloaded || "0 MB"} / ${progress.total || "Unknown"}`} />
          <Metric icon={<Clock3 size={18} />} label="ETA" value={progress.eta || "Calculating"} />
        </div>
      )}

      {complete && (
        <button
          type="button"
          onClick={onDownloadFile}
          className="mt-5 flex min-h-12 w-full items-center justify-center gap-2 rounded-lg border border-teal-300/40 bg-teal-300/10 px-4 py-3 font-bold text-teal-100 transition hover:bg-teal-300/20"
        >
          <HardDriveDownload size={19} />
          Download File
        </button>
      )}
    </section>
  );
}

function Metric({ icon, label, value }) {
  return (
    <div className="rounded-lg border border-white/10 bg-white/[0.04] p-4">
      <div className="mb-2 flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.14em] text-slate-400">
        {icon}
        {label}
      </div>
      <p className="break-words text-sm font-bold text-white">{value}</p>
    </div>
  );
}
