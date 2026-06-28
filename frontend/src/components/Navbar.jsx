import { DownloadCloud, Github } from "lucide-react";

export default function Navbar() {
  return (
    <header className="mx-auto flex w-full max-w-6xl items-center justify-between px-5 py-5 sm:px-8">
      <div className="flex items-center gap-3">
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-teal-400 text-slate-950 shadow-glow">
          <DownloadCloud size={22} strokeWidth={2.4} />
        </div>
        <div>
          <p className="text-sm font-bold tracking-wide text-white">VideoDock</p>
          <p className="text-xs text-slate-400">Universal downloader</p>
        </div>
      </div>
      <a
        className="hidden items-center gap-2 rounded-lg border border-white/10 px-3 py-2 text-sm font-medium text-slate-300 transition hover:border-teal-300/50 hover:text-white sm:flex"
        href="https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md"
        target="_blank"
        rel="noreferrer"
      >
        <Github size={16} />
        Supported sites
      </a>
    </header>
  );
}
