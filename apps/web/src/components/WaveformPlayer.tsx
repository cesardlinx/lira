import { useEffect, useRef, useState, forwardRef, useImperativeHandle } from "react";
import WaveSurfer from "wavesurfer.js";
import "./WaveformPlayer.css";

interface WaveformPlayerProps {
  audioUrl: string | null;
}

export interface WaveformPlayerHandle {
  seekTo: (seconds: number) => void;
  play: () => void;
  pause: () => void;
  getCurrentTime: () => number;
}

const WaveformPlayer = forwardRef<WaveformPlayerHandle, WaveformPlayerProps>(
  ({ audioUrl }, ref) => {
    const containerRef = useRef<HTMLDivElement>(null);
    const wavesurferRef = useRef<WaveSurfer | null>(null);
    const [isPlaying, setIsPlaying] = useState(false);
    const [currentTime, setCurrentTime] = useState(0);
    const [duration, setDuration] = useState(0);
    const [isLoading, setIsLoading] = useState(true);

    // Expose methods to parent component via ref
    useImperativeHandle(ref, () => ({
      seekTo: (seconds: number) => {
        if (wavesurferRef.current) {
          const duration = wavesurferRef.current.getDuration();
          if (duration && duration > 0) {
            const progress = Math.min(Math.max(seconds / duration, 0), 1);
            wavesurferRef.current.seekTo(progress);
            // Automatically start playing after seeking
            wavesurferRef.current.play();
          }
        }
      },
      play: () => {
        if (wavesurferRef.current) {
          wavesurferRef.current.play();
        }
      },
      pause: () => {
        if (wavesurferRef.current) {
          wavesurferRef.current.pause();
        }
      },
      getCurrentTime: () => {
        return wavesurferRef.current?.getCurrentTime() || 0;
      },
    }));

    // Format seconds to MM:SS
    const formatTime = (seconds: number): string => {
      const mins = Math.floor(seconds / 60);
      const secs = Math.floor(seconds % 60);
      return `${mins}:${secs.toString().padStart(2, "0")}`;
    };

    useEffect(() => {
      if (!containerRef.current || !audioUrl) return;

      // Initialize WaveSurfer
      const wavesurfer = WaveSurfer.create({
        container: containerRef.current,
        waveColor: "#7C3AED",
        progressColor: "#A78BFA",
        cursorColor: "#FFFFFF",
        barWidth: 2,
        barRadius: 2,
        barGap: 1,
        height: 80,
        normalize: true,
        backend: "WebAudio",
        url: audioUrl,
      });

      wavesurferRef.current = wavesurfer;

      // Event listeners
      wavesurfer.on("ready", () => {
        setDuration(wavesurfer.getDuration());
        setIsLoading(false);
      });

      wavesurfer.on("audioprocess", (time) => {
        setCurrentTime(time);
      });

      wavesurfer.on("timeupdate", (time) => {
        setCurrentTime(time);
      });

      wavesurfer.on("play", () => {
        setIsPlaying(true);
      });

      wavesurfer.on("pause", () => {
        setIsPlaying(false);
      });

      wavesurfer.on("finish", () => {
        setIsPlaying(false);
      });

      wavesurfer.on("error", (error) => {
        console.error("WaveSurfer error:", error);
        setIsLoading(false);
      });

      // Cleanup
      return () => {
        wavesurfer.destroy();
      };
    }, [audioUrl]);

    const handlePlayPause = () => {
      if (wavesurferRef.current) {
        wavesurferRef.current.playPause();
      }
    };

    if (!audioUrl) return null;

    return (
      <div className="waveform-player">
        <div className="waveform-header">
          <h3>Audio Preview</h3>
          <div className="waveform-time">
            {formatTime(currentTime)} / {formatTime(duration)}
          </div>
        </div>

        <div className="waveform-controls">
          <button
            className="waveform-play-button"
            onClick={handlePlayPause}
            disabled={isLoading}
            aria-label={isPlaying ? "Pause" : "Play"}>
            {isLoading ? (
              // Loading hourglass (spinning)
              <svg
                className="loading-spinner"
                xmlns="http://www.w3.org/2000/svg"
                viewBox="0 0 24 24"
                fill="currentColor">
                <path d="M6 2v6h.01L6 8.01 10 12l-4 4 .01.01H6V22h12v-5.99h-.01L18 16l-4-4 4-3.99-.01-.01H18V2H6zm10 14.5V20H8v-3.5l4-4 4 4zm-4-5l-4-4V4h8v3.5l-4 4z" />
              </svg>
            ) : isPlaying ? (
              // Pause icon (two bars with proper spacing)
              <svg
                xmlns="http://www.w3.org/2000/svg"
                className="play-icon"
                viewBox="0 0 24 24"
                fill="currentColor">
                <rect x="6" y="5" width="4" height="14" rx="1.2" />
                <rect x="14" y="5" width="4" height="14" rx="1.2" />
              </svg>
            ) : (
              // Play icon (with optical centering)
              <svg
                xmlns="http://www.w3.org/2000/svg"
                className="play-icon play-icon-triangle"
                fill="currentColor"
                viewBox="0 0 24 24">
                <g transform="translate(-1, 0)">
                  <path d="M10 6v12l8-6-8-6z" />
                </g>
              </svg>
            )}
          </button>

          <div
            ref={containerRef}
            className="waveform-container"
            style={{ flex: 1 }}
          />
        </div>

        {isLoading && (
          <div className="waveform-loading">Loading waveform...</div>
        )}
      </div>
    );
  }
);

WaveformPlayer.displayName = "WaveformPlayer";

export default WaveformPlayer;

