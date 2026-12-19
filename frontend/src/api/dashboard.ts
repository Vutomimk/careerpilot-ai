import api from './client'

export type ApplicationStatus =
  | 'Saved'
  | 'Applied'
  | 'Interview'
  | 'Assessment'
  | 'Offer'
  | 'Rejected'
  | 'Withdrawn'

export interface ApplicationRecord {
  id: string
  user_id: string
  job_id: string
  status: ApplicationStatus
  applied_at: string | null
  source: string | null
  job_url: string | null
  notes: string | null
  created_at: string
  updated_at: string
}

export interface JobRecord {
  id: string
  title: string
  company: string
  location: string | null
  employment_type: string | null
  created_at: string
  updated_at: string
}

export interface MatchRecord {
  id: string
  job_id: string
  cv_document_id: string
  match_score: number
  created_at: string
}

export interface ApplicationSummary {
  total: number
  by_status: Record<string, number>
}

export async function getDashboardData() {
  const [summary, applications, jobs, matches] = await Promise.all([
    api.get<ApplicationSummary>('/api/v1/applications/summary'),
    api.get<ApplicationRecord[]>('/api/v1/applications'),
    api.get<JobRecord[]>('/api/v1/jobs'),
    api.get<MatchRecord[]>('/api/v1/matches'),
  ])

  return {
    summary: summary.data,
    applications: applications.data,
    jobs: jobs.data,
    matches: matches.data,
  }
}
