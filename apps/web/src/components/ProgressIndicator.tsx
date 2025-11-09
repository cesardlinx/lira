import type { JobStatus } from '../types'

interface ProgressIndicatorProps {
  status?: JobStatus
  progress?: string
  error?: string
}

export default function ProgressIndicator({ status, progress, error }: ProgressIndicatorProps) {
  const isActive = (requiredStatuses: JobStatus[]) => {
    return status && requiredStatuses.includes(status)
  }

  return (
    <div className="progress-section">
      <h2>Processing Status</h2>
      <div className="progress-bar">
        <div
          className={`progress-step ${isActive(['uploading', 'transcribing', 'analyzing', 'complete']) ? 'active' : ''}`}
        >
          Upload
        </div>
        <div
          className={`progress-step ${isActive(['transcribing', 'analyzing', 'complete']) ? 'active' : ''}`}
        >
          Transcribe
        </div>
        <div
          className={`progress-step ${isActive(['analyzing', 'complete']) ? 'active' : ''}`}
        >
          Analyze
        </div>
        <div
          className={`progress-step ${isActive(['complete']) ? 'active' : ''}`}
        >
          Complete
        </div>
      </div>
      <p className="progress-message">{progress || 'Loading...'}</p>
      {status === 'error' && (
        <div className="error-message">
          <strong>Error:</strong> {error}
        </div>
      )}
    </div>
  )
}

