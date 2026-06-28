import { useEffect, useRef, useState } from "react";
import Navbar from "../components/Navbar.jsx";
import Home from "../components/Home.jsx";
import { api, fileUrl, getApiError, progressStreamUrl } from "../api/client.js";

export default function App() {
  const [url, setUrl] = useState("");
  const [video, setVideo] = useState(null);
  const [selectedFormat, setSelectedFormat] = useState("best");
  const [loadingInfo, setLoadingInfo] = useState(false);
  const [downloading, setDownloading] = useState(false);
  const [progress, setProgress] = useState(null);
  const [error, setError] = useState("");
  const eventSourceRef = useRef(null);

  useEffect(() => {
    return () => eventSourceRef.current?.close();
  }, []);

  async function handleFetchInfo(event) {
    event.preventDefault();
    setError("");
    setVideo(null);
    setProgress(null);
    eventSourceRef.current?.close();

    if (!url.trim()) {
      setError("Paste a video URL first.");
      return;
    }

    try {
      setLoadingInfo(true);
      const response = await api.post("/info", { url: url.trim() });
      const data = response.data;
      setVideo(data);
      setSelectedFormat(data.formats?.[0]?.format_id || "best");
    } catch (requestError) {
      setError(getApiError(requestError));
    } finally {
      setLoadingInfo(false);
    }
  }

  async function handleDownload() {
    setError("");
    setProgress(null);
    eventSourceRef.current?.close();

    try {
      setDownloading(true);
      const response = await api.post("/download", {
        url: url.trim(),
        format_id: selectedFormat,
      });
      const downloadId = response.data.download_id;
      listenForProgress(downloadId);
    } catch (requestError) {
      setDownloading(false);
      setError(getApiError(requestError));
    }
  }

  function listenForProgress(downloadId) {
    const source = new EventSource(progressStreamUrl(downloadId));
    eventSourceRef.current = source;

    source.onmessage = (event) => {
      const payload = JSON.parse(event.data);
      setProgress(payload);

      if (payload.status === "complete") {
        setDownloading(false);
        source.close();
        window.location.assign(fileUrl(downloadId));
      }

      if (payload.status === "error" || payload.status === "cancelled") {
        setDownloading(false);
        source.close();
      }
    };

    source.onerror = () => {
      setDownloading(false);
      source.close();
      setError("Lost connection to the progress stream. The download may still be running.");
    };
  }

  function handleDownloadFile() {
    const downloadId = progress?.download_id;
    if (downloadId) window.location.assign(fileUrl(downloadId));
  }

  return (
    <div className="min-h-screen text-white">
      <Navbar />
      <Home
        url={url}
        setUrl={setUrl}
        onFetchInfo={handleFetchInfo}
        loadingInfo={loadingInfo}
        error={error}
        video={video}
        selectedFormat={selectedFormat}
        setSelectedFormat={setSelectedFormat}
        onDownload={handleDownload}
        downloading={downloading}
        progress={progress}
        onDownloadFile={handleDownloadFile}
      />
    </div>
  );
}
