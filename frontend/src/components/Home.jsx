import { AlertTriangle, Link2, Loader2, Search } from "lucide-react";
import VideoCard from "./VideoCard.jsx";
import ProgressBar from "./ProgressBar.jsx";

export default function Home({
  url,
  setUrl,
  onFetchInfo,
  loadingInfo,
  error,
  video,
  selectedFormat,
  setSelectedFormat,
  onDownload,
  downloading,
  progress,
  onDownloadFile,
}) {
  return (
    <main className="mx-auto w-full max-w-4xl px-5 pb-16 pt-4 sm:px-8">
      <section className="glass rounded-xl p-5 sm:p-8">
        <div className="mx-auto max-w-2xl text-center">
          <div className="mx-auto mb-5 flex h-16 w-16 items-center justify-center rounded-xl bg-gradient-to-br from-teal-300 to-amber-200 text-slate-950 shadow-glow">
            <Link2 size={30} strokeWidth={2.6} />
          </div>
          <h1 className="text-3xl font-black tracking-tight text-white sm:text-5xl">Universal Video Downloader</h1>
          <p className="mx-auto mt-4 max-w-xl text-base leading-7 text-slate-300">
            Paste a supported video link, choose a quality, and download with live server-side progress.
          </p>
        </div>

        <form className="mt-8 flex flex-col gap-3 sm:flex-row" onSubmit={onFetchInfo}>
          <div className="relative flex-1">
            <Link2 className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-slate-500" size={20} />
            <input
              value={url}
              onChange={(event) => setUrl(event.target.value)}
              placeholder="Paste YouTube, Instagram, Facebook, TikTok or other supported video URL"
              className="h-14 w-full rounded-lg border border-white/10 bg-slate-950/70 pl-12 pr-4 text-sm text-white outline-none transition placeholder:text-slate-500 focus:border-teal-300 focus:ring-4 focus:ring-teal-300/10"
            />
          </div>
          <button
            type="submit"
            disabled={loadingInfo}
            className="flex h-14 items-center justify-center gap-2 rounded-lg bg-white px-6 font-extrabold text-slate-950 transition hover:-translate-y-0.5 hover:bg-teal-100 disabled:cursor-not-allowed disabled:opacity-60 disabled:hover:translate-y-0"
          >
            {loadingInfo ? <Loader2 className="animate-spin" size={19} /> : <Search size={19} />}
            Get Video
          </button>
        </form>
      </section>

      {loadingInfo && <Skeleton />}

      {error && (
        <section className="mt-6 rounded-xl border border-red-400/30 bg-red-500/10 p-5 text-red-100 shadow-2xl">
          <div className="flex gap-3">
            <AlertTriangle className="mt-0.5 shrink-0" size={22} />
            <div>
              <p className="font-bold">Unable to continue</p>
              <p className="mt-1 text-sm text-red-100/85">{error}</p>
            </div>
          </div>
        </section>
      )}

      <div className="mt-6 space-y-6">
        <VideoCard
          video={video}
          selectedFormat={selectedFormat}
          setSelectedFormat={setSelectedFormat}
          onDownload={onDownload}
          downloading={downloading}
        />
        <ProgressBar progress={progress} onDownloadFile={onDownloadFile} />
      </div>
    </main>
  );
}

function Skeleton() {
  return (
    <section className="glass mt-6 rounded-xl p-5">
      <div className="grid gap-5 md:grid-cols-[260px_1fr]">
        <div className="h-44 rounded-lg shimmer" />
        <div className="space-y-4">
          <div className="h-8 rounded-lg shimmer" />
          <div className="h-5 w-2/3 rounded-lg shimmer" />
          <div className="h-12 rounded-lg shimmer" />
          <div className="h-12 w-44 rounded-lg shimmer" />
        </div>
      </div>
    </section>
  );
}
