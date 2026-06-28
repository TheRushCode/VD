import { Clock, UserRound } from "lucide-react";
import QualitySelector from "./QualitySelector.jsx";
import DownloadButton from "./DownloadButton.jsx";

export default function VideoCard({ video, selectedFormat, setSelectedFormat, onDownload, downloading }) {
  if (!video) return null;

  return (
    <section className="glass overflow-hidden rounded-xl">
      <div className="grid gap-0 md:grid-cols-[280px_1fr]">
        <div className="aspect-video bg-slate-950 md:aspect-auto">
          {video.thumbnail ? (
            <img className="h-full w-full object-cover" src={video.thumbnail} alt={video.title || "Video thumbnail"} />
          ) : (
            <div className="flex h-full min-h-48 items-center justify-center text-slate-500">No thumbnail</div>
          )}
        </div>
        <div className="p-5 sm:p-6">
          <h2 className="line-clamp-2 text-xl font-black leading-tight text-white sm:text-2xl">{video.title || "Untitled video"}</h2>
          <div className="mt-4 flex flex-wrap gap-3 text-sm text-slate-300">
            <span className="flex items-center gap-2 rounded-lg bg-white/[0.05] px-3 py-2">
              <UserRound size={16} />
              {video.uploader || "Unknown uploader"}
            </span>
            <span className="flex items-center gap-2 rounded-lg bg-white/[0.05] px-3 py-2">
              <Clock size={16} />
              {formatDuration(video.duration)}
            </span>
          </div>
          <div className="mt-6 grid gap-4 lg:grid-cols-[1fr_220px]">
            <QualitySelector formats={video.formats || []} value={selectedFormat} onChange={setSelectedFormat} />
            <div className="flex items-end">
              <DownloadButton onClick={onDownload} loading={downloading} disabled={!selectedFormat} />
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

function formatDuration(seconds) {
  if (!seconds) return "Unknown duration";
  const total = Number(seconds);
  const hours = Math.floor(total / 3600);
  const minutes = Math.floor((total % 3600) / 60);
  const secs = total % 60;
  if (hours) return `${hours}:${String(minutes).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
  return `${minutes}:${String(secs).padStart(2, "0")}`;
}
