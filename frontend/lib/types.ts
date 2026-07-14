export type RiskLevel = "safe" | "low" | "medium" | "high" | "critical";
export type ContentType = "email" | "chat" | "news" | "image";

export interface ThreatCategory {
  label: string;
  confidence: number;
}

export interface EmotionScore {
  emotion: string;
  score: number;
}

export interface ManipulationTactic {
  tactic: string;
  detected: boolean;
  evidence?: string;
}

export interface SignalWeights {
  phishing_probability: number;
  emotion_manipulation_index: number;
  source_credibility: number;
  deepfake_confidence?: number;
}

export interface ExplanationItem {
  severity: "high" | "medium" | "low";
  description: string;
}

export interface AnalysisResponse {
  scan_id: string;
  content_type: ContentType;
  risk_score: number;
  risk_level: RiskLevel;
  threat_categories: ThreatCategory[];
  emotions: EmotionScore[];
  manipulation_tactics: ManipulationTactic[];
  signal_weights: SignalWeights;
  explanations: ExplanationItem[];
  recommendations: string[];
  processing_time_ms: number;
}

export interface DeepfakeResponse {
  scan_id: string;
  verdict: "real" | "ai_generated";
  confidence: number;
  risk_score: number;
  risk_level: RiskLevel;
  artifacts_detected: string[];
  recommendations: string[];
}
