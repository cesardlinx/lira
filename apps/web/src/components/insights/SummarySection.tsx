import type { Summary } from '../../types'

interface SummarySectionProps {
  summary: Summary
}

export default function SummarySection({ summary }: SummarySectionProps) {
  return (
    <section className="insight-section">
      <h3>Summary</h3>
      <ul className="bullet-list">
        {summary.bullets.map((bullet, i) => (
          <li key={i}>{bullet}</li>
        ))}
      </ul>
      <p className="summary-paragraph">{summary.paragraph}</p>
    </section>
  )
}

