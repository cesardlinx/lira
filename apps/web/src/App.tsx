import { useEffect, useRef, useState } from "react";
import "./App.css";
import ErrorNotification from "./components/ErrorNotification";
import Footer from "./components/Footer";
import Header from "./components/Header";
import InsightsPanel from "./components/InsightsPanel";
import ProgressIndicator from "./components/ProgressIndicator";
import RunHistorySection from "./components/RunHistorySection";
import TranscriptPanel from "./components/TranscriptPanel";
import UploadSection from "./components/UploadSection";
import WaveformPlayer, {
  type WaveformPlayerHandle,
} from "./components/WaveformPlayer";
import type {
  JobState,
  Language,
  ProcessAudioResponse,
  RunDetail,
} from "./types";
import { exportRunAsPdf } from "./utils/exportPdf";

const API_BASE_URL = "http://localhost:8000";

function App() {
  const [file, setFile] = useState<File | null>(null);
  const [language, setLanguage] = useState<Language>("en");
  const [runId, setRunId] = useState<string | null>(null);
  const [jobState, setJobState] = useState<JobState | null>(null);
  const [uploading, setUploading] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [currentRunDetail, setCurrentRunDetail] = useState<RunDetail | null>(
    null
  );
  const waveformRef = useRef<WaveformPlayerHandle>(null);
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

        // Create a basic RunDetail for PDF export
        setCurrentRunDetail({
          id: data.run_id,
          filename: file.name,
          language: language,
          status: "uploading",
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString(),
          audio_path: null,
          transcript: null,
          insights: null,
          error: null,
        });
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
    setCurrentRunDetail(null);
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

        // Store full run detail for PDF export
        setCurrentRunDetail(data);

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
    if (waveformRef.current) {
      waveformRef.current.seekTo(seconds);
    }
  };

  const handleExportPdf = async () => {
    if (!jobState || !currentRunDetail) {
      setErrorMessage("No data available to export.");
      return;
    }

    try {
      await exportRunAsPdf({
        filename: currentRunDetail.filename || file?.name || "interview",
        language: jobState.language || "en",
        created_at: currentRunDetail.created_at || new Date().toISOString(),
        insights: jobState.insights,
        transcript: jobState.transcript,
      });
    } catch (error) {
      console.error("Error exporting PDF:", error);
      setErrorMessage("Failed to export PDF. Please try again.");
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
          <>
            {/* Main scrollable content with bottom padding for audio bar */}
            <div className="results-section results-with-audio-bar">
              <div className="results-header-actions">
                <button onClick={handleBackToRuns} className="back-button">
                  ← Back to all runs
                </button>
                {jobState?.status === "complete" && jobState?.insights && (
                  <button
                    onClick={handleExportPdf}
                    className="export-pdf-button">
                    📄 Export Insights as PDF
                  </button>
                )}
              </div>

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

            {/* Floating Audio Bar - Always visible at bottom */}
            {audioUrlRef.current && (
              <div className="floating-audio-bar">
                <div className="floating-audio-bar-inner">
                  <WaveformPlayer
                    ref={waveformRef}
                    audioUrl={audioUrlRef.current}
                  />
                </div>
              </div>
            )}
          </>
        )}
      </main>

      <Footer />
    </div>
  );
}

export default App;
