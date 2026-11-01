export type UserRole = 'ADMIN' | 'PLANT_MANAGER' | 'ENGINEER' | 'MAINTENANCE' | 'VIEWER';
export type UrgencyLevel = 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW' | 'UNKNOWN';
export type LifecycleStatus = 'ACTIVE' | 'UNKNOWN' | 'END_OF_SALE' | 'END_OF_SUPPORT' | 'END_OF_SERVICE' | 'OBSOLETE';

export interface User {
  id: string;
  organization_id: string;
  name: string;
  email: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Plant {
  id: string;
  organization_id: string;
  name: string;
  code: string;
  location?: string;
  country?: string;
  industry?: string;
  description?: string;
  created_at: string;
  equipment_count: number;
  research_coverage: number;
  critical_risks: number;
  high_risks: number;
}

export interface LifecycleInfo {
  id: string;
  product_status: LifecycleStatus;
  announcement_date?: string;
  sale_start_date?: string;
  end_of_sale_date?: string;
  end_of_support_date?: string;
  end_of_service_date?: string;
  urgency: UrgencyLevel;
  replacement_status?: string;
  replacement_notes?: string;
  confidence: number;
  last_researched_at?: string;
  next_research_at?: string;
}

export interface ResearchSource {
  id: string;
  url: string;
  title: string;
  domain?: string;
  source_type: string;
  published_at?: string;
  retrieved_at: string;
  evidence_text?: string;
  confidence: number;
}

export interface Alternative {
  id: string;
  manufacturer: string;
  product_name: string;
  model: string;
  part_number?: string;
  compatibility_status: string;
  compatibility_score: number;
  reason?: string;
  technical_notes?: string;
  confidence: number;
  created_at: string;
}

export interface Equipment {
  id: string;
  organization_id: string;
  plant_id?: string;
  manufacturer_id?: string;
  plant_name?: string;
  manufacturer_name?: string;
  asset_id: string;
  model: string;
  part_number?: string;
  serial_number?: string;
  category?: string;
  subcategory?: string;
  quantity: number;
  location?: string;
  installation_date?: string;
  status: string;
  lifecycle?: LifecycleInfo;
  created_at: string;
  updated_at: string;
}

export interface EquipmentDetail extends Equipment {
  alternatives: Alternative[];
  sources: ResearchSource[];
  open_alerts_count: number;
}

export interface DashboardSummary {
  plants: number;
  equipment: number;
  critical: number;
  high: number;
  medium: number;
  low: number;
  unknown: number;
  critical_plus_high: number;
  research_coverage: number;
  researched_count: number;
  open_alerts: number;
  status_banner: {
    type: 'CRITICAL' | 'WARNING' | 'SUCCESS';
    message: string;
  };
}

export interface TimelineItem {
  year: number;
  date: string;
  event_type: string;
  equipment_id: string;
  model: string;
  manufacturer: string;
  plant_name: string;
  urgency: UrgencyLevel;
}

export interface ActionItem {
  equipment_id: string;
  asset_id: string;
  model: string;
  manufacturer: string;
  category: string;
  plant_name: string;
  urgency: UrgencyLevel;
  lifecycle_status: string;
  end_of_support_date?: string;
  end_of_sale_date?: string;
  alternative_available: boolean;
  research_status: string;
}

export interface UrgencyBreakdown {
  name: string;
  value: number;
  color: string;
}

export interface OemUrgency {
  manufacturer: string;
  critical: number;
  high: number;
  medium: number;
  low: number;
  unknown: number;
  total: number;
}

export interface Alert {
  id: string;
  organization_id: string;
  equipment_id?: string;
  type: string;
  severity: 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW' | 'INFO';
  title: string;
  message: string;
  status: 'OPEN' | 'ACKNOWLEDGED' | 'RESOLVED' | 'DISMISSED';
  trigger_date: string;
  due_date?: string;
  equipment_model?: string;
  equipment_asset_id?: string;
  plant_name?: string;
  created_at: string;
}

export interface AgentCard {
  name: string;
  title: string;
  role: string;
  status: 'ONLINE' | 'BUSY' | 'IDLE' | 'ERROR' | 'OFFLINE';
  actions_today: number;
  success_rate: number;
  last_activity?: string;
  current_task?: string;
  agent_group?: 'COMPANY_INGESTION' | 'DATA_INTELLIGENCE' | 'LIFECYCLE_INTELLIGENCE' | 'OPERATIONS';
}

export interface AgentRun {
  id: string;
  agent_name: string;
  job_type: string;
  status: string;
  input_data?: Record<string, any>;
  output_data?: Record<string, any>;
  started_at: string;
  completed_at?: string;
  error?: string;
}

export interface ResearchJob {
  id: string;
  organization_id: string;
  equipment_id: string;
  job_type: string;
  status: string;
  agent_name: string;
  started_at?: string;
  completed_at?: string;
  error_message?: string;
  equipment_model?: string;
  equipment_asset_id?: string;
  created_at: string;
}

export interface ImportUploadResponse {
  import_id: string;
  filename: string;
  file_type: string;
  headers: string[];
  suggested_mapping: Record<string, string>;
  sample_rows: Record<string, any>[];
  total_rows: number;
}

export interface ImportPreviewResponse {
  import_id: string;
  total_rows: number;
  valid_rows: number;
  invalid_rows: number;
  duplicate_rows: number;
  sample_valid: Record<string, any>[];
  sample_errors: { row: number; errors: string[]; raw: Record<string, any> }[];
}
