import { useEffect } from "react";
import "./ErrorNotification.css";

interface ErrorNotificationProps {
  message: string | null;
  onClose: () => void;
}

export default function ErrorNotification({
  message,
  onClose,
}: ErrorNotificationProps) {
  // Auto-dismiss after 5 seconds
  useEffect(() => {
    if (message) {
      const timer = setTimeout(() => {
        onClose();
      }, 5000);

      return () => clearTimeout(timer);
    }
  }, [message, onClose]);

  if (!message) return null;

  return (
    <div className="error-notification" role="alert">
      <div className="error-notification-content">
        <span className="error-icon">⚠️</span>
        <span className="error-message">{message}</span>
        <button
          className="error-close"
          onClick={onClose}
          aria-label="Close notification">
          ✕
        </button>
      </div>
    </div>
  );
}

