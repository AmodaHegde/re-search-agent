export interface RuntimeConfig {
  googleApiKey: string;
  tavilyApiKey: string;
  firecrawlApiKey: string;
  awsAccessKeyId: string;
  awsSecretAccessKey: string;
  awsRegion: string;
  workerModel: string;
  synthesizerModel: string;
  maxWorkerSteps: number;
}

export const DEFAULT_RUNTIME_CONFIG: RuntimeConfig = {
  googleApiKey: "",
  tavilyApiKey: "",
  firecrawlApiKey: "",
  awsAccessKeyId: "",
  awsSecretAccessKey: "",
  awsRegion: "us-east-1",
  workerModel: "zai.glm-4.7-flash",
  synthesizerModel: "zai.glm-4.7-flash",
  maxWorkerSteps: 4,
};
