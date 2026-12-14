import { useState } from "react";
import {
  AlertTriangle,
  Building2,
  CheckCircle2,
  ExternalLink,
  Loader2,
  RefreshCw,
  Search,
  Settings,
} from "lucide-react";
import { useResearchStream } from "./hooks/useResearchStream";
import type { CompanyDossier, PillarResult } from "./types/dossier";
import { DEFAULT_RUNTIME_CONFIG, type RuntimeConfig } from "./types/runtimeConfig";

const WORKER_STEPS = [
  { id: "resolve_entity", label: "Entity Resolution" },
  { id: "history_worker", label: "History & Details" },
  { id: "products_worker", label: "Products & Services" },
  { id: "jobs_worker", label: "Open Jobs" },
  { id: "salaries_worker", label: "Salaries" },
  { id: "reviews_worker", label: "Reviews" },
];

type PillarKey = keyof Pick<
  CompanyDossier,
  "history_and_details" | "products_and_services" | "jobs" | "salaries" | "reviews"
>;

const TABS: { key: PillarKey; label: string }[] = [
  { key: "history_and_details", label: "History & Details" },
  { key: "products_and_services", label: "Products & Services" },
  { key: "jobs", label: "Open Jobs" },
  { key: "salaries", label: "Salaries" },
  { key: "reviews", label: "Reviews" },
];

export default function App() {
  const [query, setQuery] = useState("");
  const [refresh, setRefresh] = useState(false);
  const [activeTab, setActiveTab] = useState<PillarKey>("history_and_details");
  const [showSettings, setShowSettings] = useState(false);
  const [runtimeConfig, setRuntimeConfig] = useState<RuntimeConfig>(() => {
    try {
      const saved = sessionStorage.getItem("re-search-runtime-config");
      return saved ? { ...DEFAULT_RUNTIME_CONFIG, ...JSON.parse(saved) } : DEFAULT_RUNTIME_CONFIG;
    } catch {
      return DEFAULT_RUNTIME_CONFIG;
    }
  });

  const {
    status,
    completedNodes,
    identity,
    dossier,
    cached,
    elapsedSec,
    error,
    startResearch,
  } = useResearchStream();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim() || status === "streaming") return;
    startResearch(query, refresh, runtimeConfig);
  };

  const updateConfig = (key: keyof RuntimeConfig, value: string | number) => {
    setRuntimeConfig((previous) => ({ ...previous, [key]: value }));
  };

  const saveSettings = () => {
    sessionStorage.setItem("re-search-runtime-config", JSON.stringify(runtimeConfig));
    setShowSettings(false);
  };

  const clearSettings = () => {
    sessionStorage.removeItem("re-search-runtime-config");
    setRuntimeConfig(DEFAULT_RUNTIME_CONFIG);
  };

  const activePillar: PillarResult | null = dossier ? dossier[activeTab] : null;

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <div className="mx-auto max-w-5xl px-4 py-10">
        {/* Header */}
        <header className="mb-8">
          <div className="flex items-start justify-between gap-4">
            <div>
              <h1 className="text-3xl font-bold tracking-tight text-white">
                Company Profile Research Agent
              </h1>
            </div>
            <button
              type="button"
              onClick={() => setShowSettings((visible) => !visible)}
              className="inline-flex items-center gap-2 rounded-xl border border-slate-800 bg-slate-900 px-3.5 py-2.5 text-sm text-slate-300 hover:border-indigo-500"
            >
              <Settings className="h-4 w-4" />
              API Settings
            </button>
          </div>
        </header>

        {showSettings && (
          <section className="mb-8 rounded-2xl border border-slate-800 bg-slate-900 p-5">
            <div className="mb-4">
              <h2 className="font-semibold text-white">Runtime environment</h2>   
            </div>

            <div className="grid gap-4 md:grid-cols-2">
              {[
                ["googleApiKey", "Google API Key", "password"],
                ["tavilyApiKey", "Tavily API Key", "password"],
                ["firecrawlApiKey", "Firecrawl API Key", "password"],
                ["awsAccessKeyId", "AWS Access Key ID", "password"],
                ["awsSecretAccessKey", "AWS Secret Access Key", "password"],
                ["awsRegion", "AWS Region", "text"],
                ["workerModel", "Worker Model", "text"],
                ["synthesizerModel", "Synthesizer Model", "text"],
              ].map(([key, label, type]) => (
                <label key={key} className="text-xs font-medium text-slate-400">
                  {label}
                  <input
                    type={type}
                    value={runtimeConfig[key as keyof RuntimeConfig]}
                    onChange={(event) => updateConfig(key as keyof RuntimeConfig, event.target.value)}
                    className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2.5 text-sm text-slate-100 outline-none focus:border-indigo-500"
                  />
                </label>
              ))}
              <label className="text-xs font-medium text-slate-400">
                Maximum Worker Steps
                <input
                  type="number"
                  min={1}
                  max={20}
                  value={runtimeConfig.maxWorkerSteps}
                  onChange={(event) => updateConfig("maxWorkerSteps", Number(event.target.value))}
                  className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2.5 text-sm text-slate-100 outline-none focus:border-indigo-500"
                />
              </label>
            </div>

            <div className="mt-5 flex justify-end gap-2">
              <button
                type="button"
                onClick={clearSettings}
                className="rounded-lg px-4 py-2 text-sm text-slate-400 hover:text-white"
              >
                Clear
              </button>
              <button
                type="button"
                onClick={saveSettings}
                className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-500"
              >
                Save for this tab
              </button>
            </div>
          </section>
        )}

        {/* Search Form */}
        <form onSubmit={handleSubmit} className="mb-8 flex flex-col gap-3 sm:flex-row">
          <div className="relative flex-1">
            <Search className="pointer-events-none absolute left-3.5 top-3.5 h-5 w-5 text-slate-400" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Enter a company name (e.g., Razorpay, Stripe, Cummins)..."
              className="w-full rounded-xl border border-slate-800 bg-slate-900 py-3 pl-11 pr-4 text-slate-100 placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
            />
          </div>

          <label className="flex cursor-pointer items-center gap-2 rounded-xl border border-slate-800 bg-slate-900 px-4 py-3 text-sm text-slate-300">
            <input
              type="checkbox"
              checked={refresh}
              onChange={(e) => setRefresh(e.target.checked)}
              className="accent-indigo-500"
            />
            <RefreshCw className="h-4 w-4 text-slate-400" />
            Force refresh
          </label>

          <button
            type="submit"
            disabled={status === "streaming" || !query.trim()}
            className="rounded-xl bg-indigo-600 px-6 py-3 font-medium text-white transition hover:bg-indigo-500 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {status === "streaming" ? "Researching..." : "Research"}
          </button>
        </form>

        {/* Error Banner */}
        {error && (
          <div className="mb-6 flex items-center gap-3 rounded-xl border border-red-500/40 bg-red-950/40 p-4 text-sm text-red-200">
            <AlertTriangle className="h-5 w-5 shrink-0 text-red-400" />
            <span>{error}</span>
          </div>
        )}

        {/* Live Progress Stepper */}
        {status === "streaming" && (
          <section className="mb-8 rounded-2xl border border-slate-800 bg-slate-900/70 p-5">
            <div className="mb-4 flex items-center justify-between">
              <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-400">
                Live Agent Pipeline
              </h2>
              {identity && (
                <span className="text-xs text-indigo-400">
                  Resolved: {identity.canonical_name} ({identity.domain})
                </span>
              )}
            </div>

            <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
              {WORKER_STEPS.map((step) => {
                const doneTime = completedNodes[step.id];
                const isDone = doneTime !== undefined;
                return (
                  <div
                    key={step.id}
                    className={`flex items-center justify-between rounded-xl border px-3.5 py-2.5 text-sm ${
                      isDone
                        ? "border-emerald-500/40 bg-emerald-950/30 text-emerald-200"
                        : "border-slate-800 bg-slate-900 text-slate-400"
                    }`}
                  >
                    <span className="flex items-center gap-2">
                      {isDone ? (
                        <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                      ) : (
                        <Loader2 className="h-4 w-4 animate-spin text-indigo-400" />
                      )}
                      {step.label}
                    </span>
                    {isDone && <span className="text-xs opacity-75">{doneTime}s</span>}
                  </div>
                );
              })}
            </div>
          </section>
        )}

        {/* Dossier Output */}
        {dossier && (
          <div className="space-y-6">
            {/* Identity Header Card */}
            <section className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
              <div className="flex flex-wrap items-start justify-between gap-4">
                <div>
                  <div className="flex items-center gap-2.5">
                    <Building2 className="h-6 w-6 text-indigo-400" />
                    <h2 className="text-2xl font-bold text-white">
                      {dossier.identity.canonical_name}
                    </h2>
                    {dossier.identity.ticker && (
                      <span className="rounded-md bg-slate-800 px-2 py-0.5 text-xs font-mono text-indigo-300">
                        {dossier.identity.ticker}
                      </span>
                    )}
                  </div>
                  <p className="mt-1.5 text-sm text-slate-400">
                    {dossier.identity.industry} &middot; {dossier.identity.headquarters}
                    {dossier.identity.parent_company
                      ? ` · Parent: ${dossier.identity.parent_company}`
                      : ""}
                  </p>
                </div>

                <div className="flex items-center gap-3 text-xs">
                  <a
                    href={`https://${dossier.identity.domain}`}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-slate-200 hover:border-indigo-500"
                  >
                    {dossier.identity.domain}
                    <ExternalLink className="h-3.5 w-3.5" />
                  </a>
                  <span className="rounded-lg bg-slate-800 px-3 py-1.5 text-slate-400">
                    {cached ? "Cached" : "Fresh"} &middot; {elapsedSec}s
                  </span>
                </div>
              </div>
            </section>

            {/* Pillar Tabs */}
            <div className="flex flex-wrap gap-2 border-b border-slate-800 pb-3">
              {TABS.map((tab) => (
                <button
                  key={tab.key}
                  onClick={() => setActiveTab(tab.key)}
                  className={`rounded-lg px-4 py-2 text-sm font-medium transition ${
                    activeTab === tab.key
                      ? "bg-indigo-600 text-white"
                      : "bg-slate-900 text-slate-400 hover:bg-slate-800 hover:text-slate-200"
                  }`}
                >
                  {tab.label}
                </button>
              ))}
            </div>

            {/* Active Pillar Content */}
            {activePillar && (
              <section className="space-y-6 rounded-2xl border border-slate-800 bg-slate-900 p-6">
                <p className="leading-relaxed text-slate-200">{activePillar.summary}</p>

                {/* Metrics Grid */}
                {Object.keys(activePillar.metrics).length > 0 && (
                  <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
                    {Object.entries(activePillar.metrics).map(([k, v]) => (
                      <div
                        key={k}
                        className="rounded-xl border border-slate-800 bg-slate-950/60 p-3.5"
                      >
                        <div className="text-xs uppercase tracking-wider text-slate-500">
                          {k.replace(/_/g, " ")}
                        </div>
                        <div className="mt-1 text-sm font-medium text-slate-100">{v}</div>
                      </div>
                    ))}
                  </div>
                )}

                {/* Key Points */}
                {activePillar.key_points.length > 0 && (
                  <div>
                    <h3 className="mb-2.5 text-xs font-semibold uppercase tracking-wider text-slate-400">
                      Key Findings
                    </h3>
                    <ul className="space-y-2 text-sm text-slate-300">
                      {activePillar.key_points.map((pt, idx) => (
                        <li key={idx} className="flex gap-2.5">
                          <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-indigo-400" />
                          <span>{pt}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* Sources */}
                {activePillar.sources.length > 0 && (
                  <div>
                    <h3 className="mb-2.5 text-xs font-semibold uppercase tracking-wider text-slate-400">
                      Sources
                    </h3>
                    <div className="flex flex-wrap gap-2">
                      {activePillar.sources.map((url, idx) => (
                        <a
                          key={idx}
                          href={url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex max-w-xs items-center gap-1.5 truncate rounded-lg border border-slate-800 bg-slate-950 px-3 py-1 text-xs text-indigo-300 hover:border-indigo-500"
                        >
                          <ExternalLink className="h-3 w-3 shrink-0" />
                          <span className="truncate">{url.replace(/^https?:\/\//, "")}</span>
                        </a>
                      ))}
                    </div>
                  </div>
                )}

                {/* Data Gaps */}
                {activePillar.data_gaps.length > 0 && (
                  <div className="rounded-xl border border-amber-500/30 bg-amber-950/20 p-4">
                    <h3 className="mb-1.5 flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-amber-400">
                      <AlertTriangle className="h-4 w-4" />
                      Data Gaps
                    </h3>
                    <ul className="list-disc space-y-1 pl-5 text-xs text-amber-200/90">
                      {activePillar.data_gaps.map((gap, idx) => (
                        <li key={idx}>{gap}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </section>
            )}
          </div>
        )}
      </div>
    </div>
  );
}