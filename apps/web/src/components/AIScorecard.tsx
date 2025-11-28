import type { AIScorecard } from "../types";
import "./AIScorecard.css";

interface AIScorecardProps {
  scorecard: AIScorecard;
}

interface ScoreDimension {
  key: keyof AIScorecard;
  label: string;
  icon: string;
}

const dimensions: ScoreDimension[] = [
  {
    key: "communication_clarity",
    label: "Communication Clarity",
    icon: "💬",
  },
  {
    key: "technical_depth",
    label: "Technical Depth",
    icon: "🔧",
  },
  {
    key: "confidence_level",
    label: "Confidence Level",
    icon: "💪",
  },
  {
    key: "seniority_indicator",
    label: "Seniority Indicator",
    icon: "📊",
  },
  {
    key: "cultural_alignment",
    label: "Cultural Alignment",
    icon: "🤝",
  },
  {
    key: "soft_skills",
    label: "Soft Skills",
    icon: "✨",
  },
];

export default function AIScorecard({ scorecard }: AIScorecardProps) {
  const getScoreColor = (score: number): string => {
    if (score >= 80) return "score-excellent";
    if (score >= 60) return "score-good";
    if (score >= 40) return "score-fair";
    return "score-poor";
  };

  const getScoreLabel = (score: number): string => {
    if (score >= 80) return "Excellent";
    if (score >= 60) return "Good";
    if (score >= 40) return "Fair";
    return "Needs Improvement";
  };

  return (
    <div className="ai-scorecard">
      <div className="scorecard-header">
        <h2>🎯 AI Scorecard</h2>
        <p className="scorecard-subtitle">
          Estimated candidate assessment (0–100)
        </p>
      </div>

      <div className="scorecard-grid">
        {dimensions.map((dimension) => {
          const data = scorecard[dimension.key];
          const score = data.score;
          const colorClass = getScoreColor(score);

          return (
            <div key={dimension.key} className="scorecard-item">
              <div className="scorecard-item-header">
                <div className="scorecard-label">
                  <span className="scorecard-icon">{dimension.icon}</span>
                  <span className="scorecard-name">{dimension.label}</span>
                </div>
                <div className={`scorecard-score ${colorClass}`}>
                  <span className="score-value">{score}</span>
                  <span className="score-max">/100</span>
                </div>
              </div>

              <div className="scorecard-progress-bar">
                <div
                  className={`scorecard-progress-fill ${colorClass}`}
                  style={{ width: `${score}%` }}
                />
              </div>

              <div className="scorecard-explanation">{data.explanation}</div>

              <div className={`scorecard-badge ${colorClass}`}>
                {getScoreLabel(score)}
              </div>
            </div>
          );
        })}
      </div>

      <div className="scorecard-footer">
        <p className="scorecard-disclaimer">
          ℹ️ AI-generated assessment based on interview transcript. Scores are
          estimates and should be used as one data point among many in the
          evaluation process.
        </p>
      </div>
    </div>
  );
}

