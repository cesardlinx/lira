import type { TranscriptSegment } from "../types";
import { formatTime } from "../utils/timeFormatter";

interface TranscriptPanelProps {
  transcript: TranscriptSegment[];
  onSeek: (seconds: number) => void;
}

export default function TranscriptPanel({
  transcript,
  onSeek,
}: TranscriptPanelProps) {
  return (
    <div className="transcript">
      <h2>Transcript</h2>
      <div className="transcript-list">
        {transcript.map((segment, i) => (
          <div key={i} className="transcript-segment">
            <div className="segment-header">
              <span className="speaker">{segment.speaker}</span>
              <span
                className="timestamp clickable"
                onClick={() => onSeek(segment.t_start)}>
                {formatTime(segment.t_start)}
              </span>
            </div>
            <p className="segment-text">{segment.text}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
