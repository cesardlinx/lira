import type { KeyMoment } from '../../types'
import { formatTime } from '../../utils/timeFormatter'

interface KeyMomentsSectionProps {
  moments: KeyMoment[]
  onSeek: (seconds: number) => void
}

export default function KeyMomentsSection({ moments, onSeek }: KeyMomentsSectionProps) {
  return (
    <section className="insight-section">
      <h3>Key Moments</h3>
      <div className="moments-list">
        {moments.map((moment, i) => (
          <div
            key={i}
            className="moment-card clickable"
            onClick={() => onSeek(moment.t_start)}
          >
            <div className="moment-header">
              <strong>{moment.label}</strong>
              <span className="timestamp">{formatTime(moment.t_start)}</span>
            </div>
            <p>{moment.reason}</p>
          </div>
        ))}
      </div>
    </section>
  )
}

