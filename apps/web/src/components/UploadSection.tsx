interface UploadSectionProps {
  file: File | null;
  uploading: boolean;
  onFileChange: (e: React.ChangeEvent<HTMLInputElement>) => void;
  onUpload: () => void;
}

export default function UploadSection({
  file,
  uploading,
  onFileChange,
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
            <button onClick={onUpload} disabled={uploading}>
              {uploading ? "Uploading..." : "Process Audio"}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
