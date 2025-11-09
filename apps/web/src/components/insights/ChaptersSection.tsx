import type { Chapter } from '../../types'
import { formatTime } from '../../utils/timeFormatter'

interface ChaptersSectionProps {
  chapters: Chapter[]
  onSeek: (seconds: number) => void
}

export default function ChaptersSection({ chapters, onSeek }: ChaptersSectionProps) {
  return (
    <section className="insight-section">
      <h3>Chapters</h3>
      <div className="chapters-grid">
        {chapters.map((chapter, i) => (
          <div
            key={i}
            className="chapter-card clickable"
            onClick={() => onSeek(chapter.t_start)}
          >
            <strong>{chapter.title}</strong>
            <span className="timestamp">
              {formatTime(chapter.t_start)} - {formatTime(chapter.t_end)}
            </span>
          </div>
        ))}
      </div>
    </section>
  )
}

