import type { DocumentResponse } from "../types/document";

interface Props {
  result: DocumentResponse;
}

export function ResultCard({ result }: Props) {
  const { filename, llm_analysis, cached } = result;
  const { summary, document_type, key_points, important_entities } = llm_analysis;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>

      {/* Filename + badges */}
      <div style={{ display: "flex", alignItems: "flex-start", justifyContent: "space-between", flexWrap: "wrap", gap: 10 }}>
        <p style={{ fontWeight: 700, fontSize: 16, color: "#1d1d1f" }}>{filename}</p>
        <div style={{ display: "flex", gap: 8 }}>
          <Badge label={document_type} background="#f0f4ff" color="#3451b2" />
          {cached
            ? <Badge label="Cached" background="#e8f5e9" color="#2e7d32" />
            : <Badge label="Live"   background="#f5f5f7" color="#6e6e73" />
          }
        </div>
      </div>

      <Divider />

      {/* Summary */}
      <Section title="Summary">
        <p style={{ fontSize: 14, lineHeight: 1.75, color: "#3a3a3c" }}>{summary}</p>
      </Section>

      {/* Key Points */}
      <Section title="Key Points">
        <ul style={{ margin: 0, paddingLeft: 20, display: "flex", flexDirection: "column", gap: 6 }}>
          {key_points.map((point, i) => (
            <li key={i} style={{ fontSize: 14, lineHeight: 1.6, color: "#3a3a3c" }}>{point}</li>
          ))}
        </ul>
      </Section>

      {/* Important Entities */}
      <Section title="Important Entities">
        <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
          {important_entities.map((entity, i) => (
            <span key={i} style={{
              padding: "4px 12px",
              borderRadius: 20,
              background: "#f5f5f7",
              border: "1px solid #e5e5ea",
              fontSize: 13,
              color: "#1d1d1f",
            }}>
              {entity}
            </span>
          ))}
        </div>
      </Section>
    </div>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
      <p style={{
        fontSize: 11,
        fontWeight: 700,
        letterSpacing: "0.08em",
        textTransform: "uppercase",
        color: "#6e6e73",
      }}>
        {title}
      </p>
      {children}
    </div>
  );
}

function Badge({ label, background, color }: { label: string; background: string; color: string }) {
  return (
    <span style={{
      padding: "3px 12px",
      borderRadius: 20,
      fontSize: 12,
      fontWeight: 600,
      textTransform: "capitalize",
      background,
      color,
    }}>
      {label}
    </span>
  );
}

function Divider() {
  return <hr style={{ border: "none", borderTop: "1px solid #e5e5ea", margin: 0 }} />;
}
