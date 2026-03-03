import { useState } from "react";
import { FileUpload } from "./components/FileUpload";
import { Loader } from "./components/Loader";
import { ResultCard } from "./components/ResultCard";
import type { DocumentResponse } from "./types/document";

export default function App() {
  const [result, setResult] = useState<DocumentResponse | null>(null);
  const [loading, setLoading] = useState(false);

  function handleUploadSuccess(data: DocumentResponse) {
    setResult(data);
    setLoading(false);
  }

  function handleReset() {
    setResult(null);
  }

  return (
    <div style={{
      minHeight: "100vh",
      display: "flex",
      flexDirection: "column",
      alignItems: "center",
      padding: "48px 16px",
    }}>

      {/* Title */}
      <div style={{ textAlign: "center", marginBottom: 40 }}>
        <h1 style={{ fontSize: 28, fontWeight: 700, letterSpacing: "-0.5px" }}>
          AI Document Processor
        </h1>
        <p style={{ color: "#6e6e73", marginTop: 8, fontSize: 15 }}>
          Upload a PDF, TXT or EML file and get instant AI-powered analysis
        </p>
      </div>

      {/* Card */}
      <div style={{
        width: "100%",
        maxWidth: 680,
        background: "#fff",
        borderRadius: 20,
        padding: 32,
        boxShadow: "0 2px 20px rgba(0,0,0,0.07)",
      }}>
        {loading && <Loader />}

        {!loading && !result && (
          <FileUpload onUploadSuccess={handleUploadSuccess} />
        )}

        {!loading && result && (
          <>
            <ResultCard result={result} />
            <button
              onClick={handleReset}
              style={{
                marginTop: 24,
                padding: "10px 20px",
                borderRadius: 10,
                border: "1px solid #d2d2d7",
                background: "#fff",
                fontSize: 14,
                fontWeight: 600,
                cursor: "pointer",
                color: "#0071e3",
              }}
            >
              ← Upload another
            </button>
          </>
        )}
      </div>

      <p style={{ marginTop: 32, fontSize: 12, color: "#aeaeb2" }}>
        Files are processed securely. Results are cached for 1 hour.
      </p>
    </div>
  );
}
