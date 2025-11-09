import { useEffect, useRef, useState } from "react";
import "./App.css";
import AudioPlayer from "./components/AudioPlayer";
import Footer from "./components/Footer";
import Header from "./components/Header";
import InsightsPanel from "./components/InsightsPanel";
import ProgressIndicator from "./components/ProgressIndicator";
import TranscriptPanel from "./components/TranscriptPanel";
import UploadSection from "./components/UploadSection";
import type { JobState, Language, ProcessAudioResponse } from "./types";

const API_BASE_URL = "http://localhost:8000";

function App() {
  const [file, setFile] = useState<File | null>(null);
  const [language, setLanguage] = useState<Language>("en");
  const [runId, setRunId] = useState<string | null>(null);
  const [jobState, setJobState] = useState<JobState | null>(null);
  const [uploading, setUploading] = useState(false);
  const audioRef = useRef<HTMLAudioElement>(null);
  const audioUrlRef = useRef<string | null>(null);

  // Poll for job status
  useEffect(() => {
    if (!runId) return;

    const interval = setInterval(async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/runs/${runId}`);
        if (response.ok) {
          const data: JobState = await response.json();
          setJobState(data);

          // Stop polling if complete or error
          if (data.status === "complete" || data.status === "error") {
            clearInterval(interval);
          }
        }
      } catch (error) {
        console.error("Error polling status:", error);
      }
    }, 2000); // Poll every 2 seconds

    return () => clearInterval(interval);
  }, [runId]);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      setFile(selectedFile);
      // Create audio URL for playback
      if (audioUrlRef.current) {
        URL.revokeObjectURL(audioUrlRef.current);
      }
      audioUrlRef.current = URL.createObjectURL(selectedFile);
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    setUploading(true);
    const formData = new FormData();
    formData.append("file", file);
    formData.append("language", language);

    try {
      const response = await fetch(`${API_BASE_URL}/process-audio`, {
        method: "POST",
        body: formData,
      });

      if (response.ok) {
        const data: ProcessAudioResponse = await response.json();
        setRunId(data.run_id);
      } else {
        alert("Upload failed. Please try again.");
      }
    } catch (error) {
      console.error("Error uploading file:", error);
      alert("Upload failed. Please check your connection.");
    } finally {
      setUploading(false);
    }
  };

  const handleReset = () => {
    setFile(null);
    setLanguage("en");
    setRunId(null);
    setJobState(null);
    if (audioUrlRef.current) {
      URL.revokeObjectURL(audioUrlRef.current);
      audioUrlRef.current = null;
    }
  };

  const seekToTimestamp = (seconds: number) => {
    if (audioRef.current) {
      audioRef.current.currentTime = seconds;
      audioRef.current.play();
    }
  };

  return (
    <div className="app">
      <Header />

      <main className="main">
        {!runId ? (
          <UploadSection
            file={file}
            uploading={uploading}
            language={language}
            onFileChange={handleFileChange}
            onLanguageChange={setLanguage}
            onUpload={handleUpload}
          />
        ) : (
          <div className="results-section">
            <ProgressIndicator
              status={jobState?.status}
              progress={jobState?.progress}
              error={jobState?.error}
            />

            {jobState?.language && (
              <div className="language-info">
                <strong>
                  {jobState.language === "es" ? "Idioma" : "Language"}:
                </strong>{" "}
                {jobState.language === "en" ? "English" : "Español"}
              </div>
            )}

            <AudioPlayer audioRef={audioRef} audioUrl={audioUrlRef.current} />

            {jobState?.status === "complete" && (
              <>
                {jobState.insights && (
                  <InsightsPanel
                    insights={jobState.insights}
                    onSeek={seekToTimestamp}
                  />
                )}

                {jobState.transcript && (
                  <TranscriptPanel
                    transcript={jobState.transcript}
                    onSeek={seekToTimestamp}
                  />
                )}
              </>
            )}

            <button onClick={handleReset} className="reset-button">
              Process Another File
            </button>
          </div>
        )}
      </main>

      <Footer />
    </div>
  );
}

export default App;
