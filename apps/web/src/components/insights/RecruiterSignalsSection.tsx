import type { RecruiterSignal } from '../../types'
import { formatTime } from '../../utils/timeFormatter'

interface RecruiterSignalsSectionProps {
  signals: RecruiterSignal[]
  onSeek: (seconds: number) => void
}

export default function RecruiterSignalsSection({ signals, onSeek }: RecruiterSignalsSectionProps) {
  return (
    <section className="insight-section">
      <h3>Recruiter Signals</h3>
      <div className="signals-list">
        {signals.map((signal, i) => (
          <div
            key={i}
            className={`signal-card clickable signal-${signal.signal}`}
            onClick={() => onSeek(signal.t_start)}
          >
            <div className="signal-header">
              <span className="signal-badge">{signal.signal}</span>
              <span className="timestamp">{formatTime(signal.t_start)}</span>
            </div>
            <p className="signal-quote">"{signal.quote}"</p>
          </div>
        ))}
      </div>
    </section>
  )
}

