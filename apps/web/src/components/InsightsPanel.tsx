import type { Insights } from '../types'
import SummarySection from './insights/SummarySection'
import ChaptersSection from './insights/ChaptersSection'
import TechnologiesSection from './insights/TechnologiesSection'
import KeyMomentsSection from './insights/KeyMomentsSection'
import RecruiterSignalsSection from './insights/RecruiterSignalsSection'
import QuestionsSection from './insights/QuestionsSection'

interface InsightsPanelProps {
  insights: Insights
  onSeek: (seconds: number) => void
}

export default function InsightsPanel({ insights, onSeek }: InsightsPanelProps) {
  return (
    <div className="insights">
      <h2>Insights</h2>
      <SummarySection summary={insights.summary} />
      <ChaptersSection chapters={insights.chapters} onSeek={onSeek} />
      <TechnologiesSection technologies={insights.technologies} onSeek={onSeek} />
      <KeyMomentsSection moments={insights.key_moments} onSeek={onSeek} />
      <RecruiterSignalsSection signals={insights.recruiter_signals} onSeek={onSeek} />
      <QuestionsSection questions={insights.questions} onSeek={onSeek} />
    </div>
  )
}

