import type { Technology } from '../../types'
import { formatTime } from '../../utils/timeFormatter'

interface TechnologiesSectionProps {
  technologies: Technology[]
  onSeek: (seconds: number) => void
}

export default function TechnologiesSection({ technologies, onSeek }: TechnologiesSectionProps) {
  return (
    <section className="insight-section">
      <h3>Technologies Mentioned</h3>
      <div className="tech-grid">
        {technologies.map((tech, i) => (
          <div key={i} className="tech-card">
            <strong>{tech.name}</strong>
            <p className="tech-snippet">"{tech.snippet}"</p>
            <div className="tech-timestamps">
              {tech.timestamps.map((ts, j) => (
                <span
                  key={j}
                  className="timestamp clickable"
                  onClick={() => onSeek(ts)}
                >
                  {formatTime(ts)}
                </span>
              ))}
            </div>
          </div>
        ))}
      </div>
    </section>
  )
}

