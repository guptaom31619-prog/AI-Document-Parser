import { useRef, useState } from "react";
import type { ChangeEvent } from "react";
import { uploadDocument } from "../api/documentApi";
import type { DocumentResponse } from "../types/document";
import { Loader } from "./Loader";

interface Props {
  onUploadSuccess: (result: DocumentResponse) => void;
}

export function FileUpload({ onUploadSuccess }: Props) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function handleFileChange(e: ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0] ?? null;
    setSelectedFile(file);
    setError(null);
  }

  async function handleUpload() {
    if (!selectedFile) return;

    setLoading(true);
    setError(null);

    try {
      const result = await uploadDocument(selectedFile);
      onUploadSuccess(result);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  }

  if (loading) return <Loader />;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {/* File input area */}
      <div
        onClick={() => inputRef.current?.click()}
        style={{
          border: "2px dashed #d2d2d7",
          borderRadius: 16,
          padding: "40px 32px",
          textAlign: "center",
          cursor: "pointer",
          background: "#fafafa",
          transition: "border-color 0.2s",
        }}
        onMouseEnter={e => (e.currentTarget.style.borderColor = "#0071e3")}
        onMouseLeave={e => (e.currentTarget.style.borderColor = "#d2d2d7")}
      >
        <div style={{ fontSize: 36, marginBottom: 10 }}>📄</div>
        <p style={{ fontWeight: 600, fontSize: 15, marginBottom: 4 }}>
          {selectedFile ? selectedFile.name : "Click to select a file"}
        </p>
        <p style={{ fontSize: 13, color: "#6e6e73" }}>
          {selectedFile
            ? `${(selectedFile.size / 1024).toFixed(1)} KB`
            : "PDF, TXT or EML files supported"}
        </p>
        <input
          ref={inputRef}
          type="file"
          accept=".pdf,.txt,.eml"
          onChange={handleFileChange}
          style={{ display: "none" }}
        />
      </div>

      {/* Error */}
      {error && (
        <p style={{ fontSize: 13, color: "#d32f2f", textAlign: "center" }}>
          {error}
        </p>
      )}

      {/* Upload button */}
      <button
        onClick={handleUpload}
        disabled={!selectedFile}
        style={{
          padding: "12px 0",
          borderRadius: 12,
          border: "none",
          background: selectedFile ? "#0071e3" : "#d2d2d7",
          color: "#fff",
          fontSize: 15,
          fontWeight: 600,
          cursor: selectedFile ? "pointer" : "not-allowed",
          transition: "background 0.2s",
        }}
      >
        Upload &amp; Analyse
      </button>
    </div>
  );
}
