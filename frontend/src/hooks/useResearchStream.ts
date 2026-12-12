import { useCallback, useEffect, useRef, useState } from "react";
import type { CompanyDossier, CompanyIdentity } from "../types/dossier";
import type { RuntimeConfig } from "../types/runtimeConfig";

const API_BASE = (import.meta.env.VITE_API_BASE_URL as string | undefined)?.replace(/\/$/, "")
  ?? "http://127.0.0.1:8000";

export type StreamStatus = "idle" | "streaming" | "done" | "error";

export function useResearchStream() {
  const [status, setStatus] = useState<StreamStatus>("idle");
  const [completedNodes, setCompletedNodes] = useState<Record<string, number>>({});
  const [identity, setIdentity] = useState<CompanyIdentity | null>(null);
  const [dossier, setDossier] = useState<CompanyDossier | null>(null);
  const [cached, setCached] = useState(false);
  const [elapsedSec, setElapsedSec] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  const abortRef = useRef<AbortController | null>(null);

  const closeStream = useCallback(() => {
    if (abortRef.current) {
      abortRef.current.abort();
      abortRef.current = null;
    }
  }, []);

  useEffect(() => closeStream, [closeStream]);

  const startResearch = useCallback(
    async (company: string, refresh = false, runtimeConfig?: RuntimeConfig) => {
      closeStream();
      setStatus("streaming");
      setCompletedNodes({});
      setIdentity(null);
      setDossier(null);
      setCached(false);
      setElapsedSec(null);
      setError(null);

      const controller = new AbortController();
      abortRef.current = controller;

      try {
        const response = await fetch(`${API_BASE}/api/research/stream`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            company: company.trim(),
            refresh,
            config: runtimeConfig
              ? {
                  google_api_key: runtimeConfig.googleApiKey,
                  tavily_api_key: runtimeConfig.tavilyApiKey,
                  firecrawl_api_key: runtimeConfig.firecrawlApiKey,
                  aws_access_key_id: runtimeConfig.awsAccessKeyId,
                  aws_secret_access_key: runtimeConfig.awsSecretAccessKey,
                  aws_region: runtimeConfig.awsRegion,
                  worker_model: runtimeConfig.workerModel,
                  synthesizer_model: runtimeConfig.synthesizerModel,
                  max_worker_steps: runtimeConfig.maxWorkerSteps,
                }
              : {},
          }),
          signal: controller.signal,
        });

        if (!response.ok) {
          throw new Error(`Backend returned HTTP ${response.status}`);
        }
        if (!response.body) {
          throw new Error("The backend returned no response stream.");
        }

        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";

        const handleEvent = (eventName: string, payload: string) => {
          if (!payload) return;
          const data = JSON.parse(payload);
          if (eventName === "node_done") {
            setCompletedNodes((prev) => ({ ...prev, [data.node]: data.elapsed_sec }));
            if (data.identity) setIdentity(data.identity);
          } else if (eventName === "dossier") {
            setDossier(data.dossier);
            setIdentity(data.dossier.identity);
            setCached(Boolean(data.cached));
            setElapsedSec(data.elapsed_sec);
          } else if (eventName === "done") {
            setElapsedSec(data.elapsed_sec);
            setStatus("done");
            closeStream();
          } else if (eventName === "error") {
            setError(data.error || "Research failed.");
            setStatus("error");
            closeStream();
          }
        };

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          buffer += decoder.decode(value, { stream: true });

          let boundary = buffer.indexOf("\n\n");
          while (boundary !== -1) {
            const block = buffer.slice(0, boundary).trim();
            buffer = buffer.slice(boundary + 2);
            let eventName = "message";
            let payload = "";
            for (const line of block.split("\n")) {
              if (line.startsWith("event: ")) eventName = line.slice(7);
              if (line.startsWith("data: ")) payload += (payload ? "\n" : "") + line.slice(6);
            }
            handleEvent(eventName, payload);
            boundary = buffer.indexOf("\n\n");
          }
        }
      } catch (err) {
        if (err instanceof DOMException && err.name === "AbortError") return;
        setError(err instanceof Error ? err.message : "Connection to research backend lost.");
        setStatus("error");
      } finally {
        if (abortRef.current === controller) abortRef.current = null;
      }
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