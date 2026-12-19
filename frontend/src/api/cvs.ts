import api from './client'

export interface CVAnalysis {
  contact: {
    email: string | null
    phone: string | null
  }
  skills: string[]
  education: string
  experience: string
  word_count: number
}

export interface CVDocumentSummary {
  id: string
  original_filename: string
  file_type: string
  file_size: number
  analysis: CVAnalysis
  created_at: string
}

export interface CVDocumentDetail extends CVDocumentSummary {
  extracted_text: string
}

export interface CVImprovementResult {
  success: boolean
  cv_id: string
  model: string
  analysis: {
    strengths: string[]
    weaknesses: string[]
    improvement_suggestions: string[]
  }
}

export async function getCVs() {
  const response = await api.get<CVDocumentSummary[]>('/api/v1/cvs')
  return response.data
}

export async function getCV(id: string) {
  const response = await api.get<CVDocumentDetail>(`/api/v1/cvs/${id}`)
  return response.data
}

export async function uploadCV(file: File) {
  const formData = new FormData()
  formData.append('file', file)

  const response = await api.post<CVDocumentDetail>(
    '/api/v1/cvs',
    formData,
    {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    },
  )

  return response.data
}

export async function getCVImprovements(cvId: string) {
  const response = await api.post<CVImprovementResult>(
    '/api/v1/ai/cv-improvements',
    { cv_id: cvId },
  )

  return response.data
}
