import { useCallback, useEffect, useRef, useState } from "react";
import type { CompanyDossier, CompanyIdentity } from "../types/dossier";

const API_BASE = "http://127.0.0.1:8000";

export type StreamStatus = "idle" | "streaming" | "done" | "error";

export function useResearchStream() {
  const [status, setStatus] = useState<StreamStatus>("idle");
  const [completedNodes, setCompletedNodes] = useState<Record<string, number>>({});
  const [identity, setIdentity] = useState<CompanyIdentity | null>(null);
  const [dossier, setDossier] = useState<CompanyDossier | null>(null);
  const [cached, setCached] = useState(false);
  const [elapsedSec, setElapsedSec] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  const sourceRef = useRef<EventSource | null>(null);

  const closeStream = useCallback(() => {
    if (sourceRef.current) {
      sourceRef.current.close();
      sourceRef.current = null;
    }
  }, []);

  useEffect(() => closeStream, [closeStream]);

  const startResearch = useCallback(
    (company: string, refresh = false) => {
      closeStream();
      setStatus("streaming");
      setCompletedNodes({});
      setIdentity(null);
      setDossier(null);
      setCached(false);
      setElapsedSec(null);
      setError(null);

      const params = new URLSearchParams({
        company: company.trim(),
        refresh: String(refresh),
      });
      const es = new EventSource(`${API_BASE}/api/research/stream?${params}`);
      sourceRef.current = es;

      es.addEventListener("node_done", (e: MessageEvent) => {
        const data = JSON.parse(e.data);
        setCompletedNodes((prev) => ({ ...prev, [data.node]: data.elapsed_sec }));
        if (data.identity) {
          setIdentity(data.identity);
        }
      });

      es.addEventListener("dossier", (e: MessageEvent) => {
        const data = JSON.parse(e.data);
        setDossier(data.dossier);
        setIdentity(data.dossier.identity);
        setCached(Boolean(data.cached));
        setElapsedSec(data.elapsed_sec);
      });

      es.addEventListener("done", (e: MessageEvent) => {
        const data = JSON.parse(e.data);
        setElapsedSec(data.elapsed_sec);
        setStatus("done");
        closeStream();
      });

      es.addEventListener("error", (e: MessageEvent) => {
        if (e.data) {
          const data = JSON.parse(e.data);
          setError(data.error || "Research failed.");
        } else {
          setError("Connection to research backend lost.");
        }
        setStatus("error");
        closeStream();
      });
    },
    [closeStream]
  );

  return {
    status,
    completedNodes,
    identity,
    dossier,
    cached,
    elapsedSec,
    error,
    startResearch,
  };
}