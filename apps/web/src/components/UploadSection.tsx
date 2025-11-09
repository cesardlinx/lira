import type { Language } from "../types";

interface UploadSectionProps {
  file: File | null;
  uploading: boolean;
  language: Language;
  onFileChange: (e: React.ChangeEvent<HTMLInputElement>) => void;
  onLanguageChange: (language: Language) => void;
  onUpload: () => void;
}

export default function UploadSection({
  file,
  uploading,
  language,
  onFileChange,
  onLanguageChange,
  onUpload,
}: UploadSectionProps) {
  return (
    <div className="upload-section">
      <h2>Upload Interview Audio</h2>
      <div className="upload-container">
        <input
          type="file"
          accept="audio/*"
          onChange={onFileChange}
          disabled={uploading}
        />
        {file && (
          <div className="file-info">
            <p>Selected: {file.name}</p>
            <div className="language-selector">
              <label htmlFor="language">Language:</label>
              <select
                id="language"
                value={language}
                onChange={(e) => onLanguageChange(e.target.value as Language)}
                disabled={uploading}>
                <option value="en">English</option>
                <option value="es">Español</option>
              </select>
            </div>
            <button onClick={onUpload} disabled={uploading}>
              {uploading ? "Uploading..." : "Process Audio"}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
