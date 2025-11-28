import { useEffect, useRef, useState } from "react";
import "./App.css";
import AudioPlayer from "./components/AudioPlayer";
import ErrorNotification from "./components/ErrorNotification";
import Footer from "./components/Footer";
import Header from "./components/Header";
import InsightsPanel from "./components/InsightsPanel";
import ProgressIndicator from "./components/ProgressIndicator";
import RunHistorySection from "./components/RunHistorySection";
import TranscriptPanel from "./components/TranscriptPanel";
import UploadSection from "./components/UploadSection";
import type {
  JobState,
  Language,
  ProcessAudioResponse,
  RunDetail,
} from "./types";

const API_BASE_URL = "http://localhost:8000";

function App() {
  const [file, setFile] = useState<File | null>(null);
  const [language, setLanguage] = useState<Language>("en");
  const [runId, setRunId] = useState<string | null>(null);
  const [jobState, setJobState] = useState<JobState | null>(null);
  const [uploading, setUploading] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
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
        setErrorMessage("Upload failed. Please try again.");
      }
    } catch (error) {
      console.error("Error uploading file:", error);
      setErrorMessage("Upload failed. Please check your connection.");
    } finally {
      setUploading(false);
    }
  };

  const handleBackToRuns = () => {
    // Clear current run state and return to home/history view
    setFile(null);
    setLanguage("en");
    setRunId(null);
    setJobState(null);
    if (audioUrlRef.current) {
      URL.revokeObjectURL(audioUrlRef.current);
      audioUrlRef.current = null;
    }
  };

  const handleRunDeleted = (deletedRunId: string) => {
    // If the deleted run is currently selected, return to home view
    if (runId === deletedRunId) {
      handleBackToRuns();
    }
  };

  const loadHistoricalRun = async (historicalRunId: string) => {
    try {
      // Fetch full run details from database
      const response = await fetch(
        `${API_BASE_URL}/runs/${historicalRunId}/detail`
      );
      if (response.ok) {
        const data: RunDetail = await response.json();

        // Populate job state with historical data
        setJobState({
          status: data.status,
          progress:
            data.status === "complete"
              ? "Processing complete!"
              : `Run ${data.status}`,
          transcript: data.transcript || undefined,
          insights: data.insights || undefined,
          error: data.error || undefined,
          language: data.language,
        });

        // Set run ID to show results view
        setRunId(data.id);

        // Set audio URL if available
        if (data.audio_path) {
          if (audioUrlRef.current) {
            URL.revokeObjectURL(audioUrlRef.current);
          }
          // Point to backend audio serving endpoint
          audioUrlRef.current = `${API_BASE_URL}/audio/${data.id}`;
        }
      } else {
        setErrorMessage("Failed to load run. It may have been deleted.");
      }
    } catch (error) {
      console.error("Error loading historical run:", error);
      setErrorMessage("Error loading run. Please try again.");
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

      <ErrorNotification
        message={errorMessage}
        onClose={() => setErrorMessage(null)}
      />

      <main className="main">
        {!runId ? (
          <>
            <UploadSection
              file={file}
              uploading={uploading}
              language={language}
              onFileChange={handleFileChange}
              onLanguageChange={setLanguage}
              onUpload={handleUpload}
            />

            <RunHistorySection
              onSelectRun={loadHistoricalRun}
              currentRunId={runId}
              onDeleteRun={handleRunDeleted}
            />
          </>
        ) : (
          <div className="results-section">
            <button onClick={handleBackToRuns} className="back-button">
              ← Back to all runs
            </button>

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

            <button onClick={handleBackToRuns} className="reset-button">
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
