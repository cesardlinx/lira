import type { JobStatus } from '../types'
import './ProgressIndicator.css'

interface ProgressIndicatorProps {
  status?: JobStatus
  progress?: string
  error?: string
}

type StepState = 'completed' | 'current' | 'pending'

interface Step {
  label: string
  requiredStatuses: JobStatus[]
}

const steps: Step[] = [
  { label: 'Upload', requiredStatuses: ['uploading', 'transcribing', 'analyzing', 'complete'] },
  { label: 'Transcribe', requiredStatuses: ['transcribing', 'analyzing', 'complete'] },
  { label: 'Analyze', requiredStatuses: ['analyzing', 'complete'] },
  { label: 'Complete', requiredStatuses: ['complete'] }
]

interface StepCircleProps {
  state: StepState
  label: string
}

function StepCircle({ state, label }: StepCircleProps) {
  return (
    <div className="step-container">
      {/* Circle */}
      <div className="step-circle-wrapper">
        <div className={`step-circle step-circle-${state}`}>
          {state === 'completed' && (
            <svg 
              className="step-checkmark"
              fill="none" 
              strokeLinecap="round" 
              strokeLinejoin="round" 
              strokeWidth="3" 
              viewBox="0 0 24 24" 
              stroke="currentColor"
            >
              <path d="M5 13l4 4L19 7" />
            </svg>
          )}
          {state === 'current' && (
            <div className="step-dot-current" />
          )}
        </div>
      </div>
      
      {/* Label */}
      <div className={`step-label step-label-${state}`}>
        {label}
      </div>
    </div>
  )
}

interface LineSegmentProps {
  isCompleted: boolean
}

function LineSegment({ isCompleted }: LineSegmentProps) {
  return (
    <div className={`connector-segment ${isCompleted ? 'connector-completed' : 'connector-pending'}`} />
  )
}

export default function ProgressIndicator({ status, progress, error }: ProgressIndicatorProps) {
  const getStepState = (stepRequiredStatuses: JobStatus[]): StepState => {
    if (!status) return 'pending'
    
    // If current status is in required statuses, this step is active
    if (stepRequiredStatuses.includes(status)) {
      // Check if it's the current active step or completed
      const stepIndex = steps.findIndex(s => s.requiredStatuses === stepRequiredStatuses)
      const currentStepIndex = steps.findIndex(s => s.requiredStatuses.includes(status))
      
      if (stepIndex < currentStepIndex) {
        return 'completed'
      }
      return 'current'
    }
    
    return 'pending'
  }

  // Determine if a line segment should be completed (purple)
  const isLineCompleted = (afterStepIndex: number): boolean => {
    if (!status) return false
    
    const stepState = getStepState(steps[afterStepIndex].requiredStatuses)
    return stepState === 'completed'
  }

  return (
    <div className="progress-section">
      <h2 className="progress-title">Processing Status</h2>
      
      {/* Step Indicator with Line Segments */}
      <div className="progress-stepper">
        {steps.map((step, index) => (
          <div key={step.label} className="stepper-row">
            {/* Step Circle */}
            <StepCircle
              state={getStepState(step.requiredStatuses)}
              label={step.label}
            />
            
            {/* Line Segment (after each step except the last) */}
            {index < steps.length - 1 && (
              <LineSegment isCompleted={isLineCompleted(index)} />
            )}
          </div>
        ))}
      </div>
      
      {/* Progress Message */}
      <p className="progress-message">{progress || 'Loading...'}</p>
      
      {/* Error Message */}
      {status === 'error' && error && (
        <div className="error-message">
          <strong>Error:</strong> {error}
        </div>
      )}
    </div>
  )
}
