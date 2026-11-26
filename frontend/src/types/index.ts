export type VerdictType =
  | 'Verified'
  | 'Partially True'
  | 'Misleading'
  | 'Factually False'
  | 'Outdated'
  | 'Unsupported'
  | 'Insufficient Evidence'
  | 'Satirical or Opinion-Based';

export type SpanStatusType =
  | 'verified'
  | 'inaccurate'
  | 'misleading'
  | 'outdated'
  | 'unsupported'
  | 'context_missing'
  | 'opinion';

export interface User {
  id: string;
  name: string;
  email: string;
  role: string;
  preferred_ai_provider: 'auto' | 'gemini' | 'openai' | 'heuristic';
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  expires_at: string;
  user: User;
}

export interface ClaimSpan {
  id: string;
  span_text: string;
  start_char: number;
  end_char: number;
  status: SpanStatusType;
  issue_type: string;
  explanation: string;
  linked_evidence_ids: string[];
  linked_math_ids: string[];
  verification_note?: string | null;
}

export interface MathCheck {
  id: string;
  check_type: string;
  title: string;
  is_accurate: boolean | null;
  claimed_summary: string;
  computed_summary: string;
  formula: string;
  step_by_step: string[];
  severity: string;
}

export interface ManipulationFlag {
  pattern_id: string;
  title: string;
  category: string;
  severity: 'high' | 'medium' | 'low';
  what_is_suspicious: string;
  why_suspicious: string;
  evidence_supporting_concern: string;
  missing_information: string;
  what_to_verify: string;
}

export interface CredibilityBreakdown {
  authority: number;
  transparency: number;
  freshness: number;
  primary_vs_secondary: number;
  domain_expertise: number;
  evidence_quality: number;
}

export interface EvidenceItem {
  id: string;
  claim_id: string;
  source_title: string;
  source_url: string;
  publisher: string;
  publication_date: string;
  evidence_type: 'supporting' | 'contradicting' | 'contextual';
  stance_summary: string;
  extracted_snippet: string;
  relevance: number;
  credibility_score: number;
  credibility_tier: string;
  is_primary_source: boolean;
  is_outdated: boolean;
  credibility_breakdown: CredibilityBreakdown;
}

export interface ExtractedEntities {
  numbers: string[];
  percentages: string[];
  currencies: string[];
  dates: string[];
  organizations: string[];
}

export interface ClaimDetail {
  id: string;
  order_index: number;
  claim_text: string;
  category: string;
  verdict: VerdictType;
  confidence_score: number;
  explanation: string;
  what_is_accurate?: string | null;
  what_is_inaccurate?: string | null;
  missing_context?: string | null;
  entities: ExtractedEntities;
  spans: ClaimSpan[];
  math_checks: MathCheck[];
  manipulation_flags: ManipulationFlag[];
  evidence: EvidenceItem[];
}

export interface InvestigationSummary {
  id: string;
  title: string;
  input_type: string;
  overall_verdict: VerdictType;
  confidence_score: number;
  confidence_label: string;
  analysis_mode: string;
  is_demo: boolean;
  is_saved: boolean;
  claim_count: number;
  primary_category: string;
  created_at: string;
}

export interface InvestigationDetail {
  id: string;
  user_id: string;
  title: string;
  input_type: string;
  original_content: string;
  extracted_text: string;
  source_url?: string | null;
  source_filename?: string | null;
  status: string;
  overall_verdict: VerdictType;
  confidence_score: number;
  confidence_label: string;
  analysis_mode: string;
  is_demo: boolean;
  is_saved: boolean;
  is_shared: boolean;
  share_token?: string | null;
  limitations: string[];
  disclaimer: string;
  extraction_metadata: Record<string, unknown>;
  claims: ClaimDetail[];
  report_id?: string | null;
  created_at: string;
}

export interface ReportSection {
  section_number: number;
  title: string;
  summary: string;
  details: unknown;
  fact_vs_ai_label: string;
}

export interface InvestigationReport {
  id: string;
  investigation_id: string;
  title: string;
  overall_verdict: VerdictType;
  confidence_score: number;
  confidence_label: string;
  analysis_mode: string;
  is_saved: boolean;
  is_demo: boolean;
  is_shared: boolean;
  share_token?: string | null;
  sections: ReportSection[];
  markdown_content: string;
  disclaimer: string;
  created_at: string;
}

export interface DashboardStats {
  is_demo_fallback: boolean;
  demo_notice: string;
  total_claims_analyzed: number;
  total_investigations: number;
  verified_claims: number;
  misleading_claims: number;
  false_claims: number;
  unsupported_or_insufficient_claims: number;
  outdated_or_partial_claims: number;
  average_confidence: number;
  verdict_distribution: Array<{ verdict: string; count: number }>;
  category_distribution: Array<{ category: string; count: number }>;
  source_reliability_distribution: Array<{ tier: string; count: number }>;
  activity_timeline: Array<{ date: string; total: number; misleading_or_false: number; verified: number }>;
  recent_investigations: Array<{
    id: string;
    title: string;
    input_type: string;
    overall_verdict: VerdictType;
    confidence_score: number;
    primary_category: string;
    is_demo: boolean;
    created_at: string;
  }>;
  system_capabilities: Record<string, unknown>;
}

export interface SystemCapabilities {
  app_name: string;
  environment: string;
  resolved_ai_provider: string;
  is_external_llm_active: boolean;
  configuration_message?: string | null;
  supported_inputs: Record<string, unknown>;
  search_provider: string;
  live_search_configured: boolean;
  database_dialect: string;
  max_upload_size_mb: number;
}

export interface KnowledgeSource {
  id: string;
  title: string;
  publisher: string;
  source_url: string;
  publication_date: string;
  jurisdiction: string;
  category: string;
  credibility_tier: string;
  credibility_score: number;
  is_primary_source: boolean;
  content: string;
  key_facts: string[];
}
