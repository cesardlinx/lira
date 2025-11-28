import type { Question } from '../../types'
import { formatTime } from '../../utils/timeFormatter'

interface QuestionsSectionProps {
  questions: Question[]
  onSeek: (seconds: number) => void
}

export default function QuestionsSection({ questions, onSeek }: QuestionsSectionProps) {
  if (!questions || questions.length === 0) {
    return (
      <div className="insights-section">
        <h3>Questions Asked</h3>
        <p className="empty-message">No interviewer questions detected.</p>
      </div>
    )
  }

  return (
    <div className="insights-section">
      <h3>Questions Asked</h3>
      <div className="questions-list">
        {questions.map((q, idx) => (
          <div key={idx} className="question-item">
            <button
              className="timestamp-button"
              onClick={() => onSeek(q.t_start)}
              title={`Jump to ${formatTime(q.t_start)}`}
            >
              [{formatTime(q.t_start)}]
            </button>
            <span className="question-text">{q.question}</span>
          </div>
        ))}
      </div>
    </div>
  )
}

