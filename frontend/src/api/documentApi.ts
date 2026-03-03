import type { DocumentResponse } from "../types/document";

const API_BASE = import.meta.env.VITE_API_URL ?? "";

export async function uploadDocument(file: File): Promise<DocumentResponse> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_BASE}/api/v1/documents/upload`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    throw new Error("Failed to process document");
  }

  return response.json();
}
