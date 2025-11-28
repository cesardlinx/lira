import { useEffect } from "react";
import "./DeleteRunModal.css";

interface DeleteRunModalProps {
  isOpen: boolean;
  onClose: () => void;
  onConfirm: () => void;
  filename?: string;
}

export default function DeleteRunModal({
  isOpen,
  onClose,
  onConfirm,
  filename,
}: DeleteRunModalProps) {
  // Handle ESC key to close modal
  useEffect(() => {
    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === "Escape" && isOpen) {
        onClose();
      }
    };

    document.addEventListener("keydown", handleEscape);
    return () => document.removeEventListener("keydown", handleEscape);
  }, [isOpen, onClose]);

  // Prevent body scroll when modal is open
  useEffect(() => {
    if (isOpen) {
      document.body.style.overflow = "hidden";
    } else {
      document.body.style.overflow = "unset";
    }

    return () => {
      document.body.style.overflow = "unset";
    };
  }, [isOpen]);

  if (!isOpen) return null;

  const handleBackdropClick = (e: React.MouseEvent<HTMLDivElement>) => {
    // Only close if clicking the backdrop itself, not the modal content
    if (e.target === e.currentTarget) {
      onClose();
    }
  };

  return (
    <div
      className="modal-backdrop"
      onClick={handleBackdropClick}
      role="dialog"
      aria-modal="true"
      aria-labelledby="modal-title"
      aria-describedby="modal-description">
      <div className="modal-panel">
        <div className="modal-header">
          <h3 id="modal-title" className="modal-title">
            Delete Run?
          </h3>
        </div>

        <div className="modal-body">
          <p id="modal-description" className="modal-description">
            {filename ? (
              <>
                Are you sure you want to delete <strong>"{filename}"</strong>?
                <br />
                This action cannot be undone.
              </>
            ) : (
              <>
                Are you sure you want to delete this run?
                <br />
                This action cannot be undone.
              </>
            )}
          </p>
        </div>

        <div className="modal-footer">
          <button
            className="modal-button modal-button-cancel"
            onClick={onClose}
            type="button">
            Cancel
          </button>
          <button
            className="modal-button modal-button-delete"
            onClick={() => {
              onConfirm();
              onClose();
            }}
            type="button">
            Delete
          </button>
        </div>
      </div>
    </div>
  );
}
