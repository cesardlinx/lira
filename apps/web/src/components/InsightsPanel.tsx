import type { Insights } from "../types";
import AIScorecard from "./AIScorecard";
import ChaptersSection from "./insights/ChaptersSection";
import KeyMomentsSection from "./insights/KeyMomentsSection";
import QuestionsSection from "./insights/QuestionsSection";
import RecruiterSignalsSection from "./insights/RecruiterSignalsSection";
import SummarySection from "./insights/SummarySection";
import TechnologiesSection from "./insights/TechnologiesSection";

interface InsightsPanelProps {
  insights: Insights;
  onSeek: (seconds: number) => void;
}

export default function InsightsPanel({
  insights,
  onSeek,
}: InsightsPanelProps) {
  return (
    <div className="insights">
      <h2>Insights</h2>

      {/* AI Scorecard - shown at the top if available */}
      {insights.ai_scorecard && (
        <AIScorecard scorecard={insights.ai_scorecard} />
      )}

      <SummarySection summary={insights.summary} />
      <ChaptersSection chapters={insights.chapters} onSeek={onSeek} />
      <TechnologiesSection
        technologies={insights.technologies}
        onSeek={onSeek}
      />
      <KeyMomentsSection moments={insights.key_moments} onSeek={onSeek} />
      <RecruiterSignalsSection
        signals={insights.recruiter_signals}
        onSeek={onSeek}
      />
      <QuestionsSection questions={insights.questions} onSeek={onSeek} />
    </div>
  );
}
