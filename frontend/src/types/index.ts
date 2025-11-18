export interface User {
  id: string
  email: string
  full_name?: string
  subscription_tier: string
  created_at: string
}

export interface Channel {
  id: string
  platform: string
  platform_channel_id: string
  channel_name?: string
  channel_url?: string
  subscriber_count?: number
  total_views?: number
  last_synced_at?: string
  created_at: string
}

export interface Persona {
  id: string
  channel_id: string
  persona_name?: string
  persona_avatar_url?: string
  persona_description?: string
  age_range?: string
  primary_gender?: string
  primary_locations?: string[]
  primary_devices?: string[]
  interests?: string[]
  pain_points?: string[]
  goals?: string[]
  content_preferences?: string[]
  preferred_video_length?: string
  preferred_posting_times?: { day: string; time: string }[]
  engagement_style?: string
  cluster_size_percentage?: number
  confidence_score?: number
  is_active: boolean
  created_at: string
}

export interface Recommendation {
  id: string
  channel_id: string
  persona_id?: string
  recommendation_type?: string
  title?: string
  description?: string
  suggested_topics?: string[]
  suggested_format?: string
  suggested_length_minutes?: number
  suggested_posting_time?: { day: string; time: string }
  reasoning?: string
  expected_performance?: {
    estimated_views: number
    engagement_rate: number
  }
  content_gap_score?: number
  demand_score?: number
  competition_score?: number
  status: string
  priority_score?: number
  created_at: string
}

export interface CalendarItem {
  id: string
  channel_id: string
  recommendation_id?: string
  title?: string
  description?: string
  content_type?: string
  target_personas?: string[]
  scheduled_date?: string
  scheduled_time?: string
  platform?: string
  status: string
  created_at: string
}

export interface Competitor {
  id: string
  channel_id: string
  competitor_platform?: string
  competitor_channel_id?: string
  competitor_name?: string
  competitor_url?: string
  subscriber_count?: number
  avg_views_per_video?: number
  engagement_rate?: number
  primary_topics?: string[]
  is_active: boolean
  created_at: string
}

export interface AnalyticsOverview {
  total_views: number
  total_watch_time_hours: number
  total_subscribers: number
  subscriber_change: number
  avg_view_duration_seconds: number
  engagement_rate: number
  top_traffic_source: string
  views_trend: { date: string; value: number }[]
  subscribers_trend: { date: string; value: number }[]
  views_change_percent: number
  watch_time_change_percent: number
  engagement_change_percent: number
}

export interface Demographics {
  age_breakdown: Record<string, number>
  gender_breakdown: Record<string, number>
  geography_breakdown: Record<string, number>
  device_breakdown: Record<string, number>
  primary_age_group: string
  primary_gender: string
  top_countries: string[]
  primary_device: string
}

export interface ContentGap {
  topic: string
  gap_type: string
  your_coverage: number
  competitor_coverage?: number
  opportunity_score: number
}
