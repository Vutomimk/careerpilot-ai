import { useEffect, useState, type FormEvent, useCallback } from 'react'
import { BriefcaseBusiness, Target, Plus, Pencil, Trash2, RefreshCw, Search, Sparkles } from 'lucide-react'
import api from '../api/client'
import CareerCoachChat from './CareerCoachChat'
import { getCVs, type CVDocumentSummary } from '../api/cvs'

type Page = 'Find Jobs' | 'Job Matches' | 'Applications' | 'AI Career Coach'
type Job = {
  id: string; title: string; company: string; location: string | null
  employment_type: string | null; description: string; required_skills: string[]
  qualification_requirements: string | null; experience_requirements: string | null
  salary_min: number | null; salary_max: number | null; currency: string
  created_at: string; updated_at: string
}
type Match = {
  id: string; job_id: string; cv_document_id: string; match_score: number
  skills_score: number; qualification_score: number | null; experience_score: number | null
  matched_skills: string[]; missing_skills: string[]; analysis: Record<string, unknown>
  created_at: string
}
type Status = 'Saved' | 'Applied' | 'Interview' | 'Assessment' | 'Offer' | 'Rejected' | 'Withdrawn'
type Application = {
  id: string; job_id: string; status: Status; applied_at: string | null
  source: string | null; job_url: string | null; notes: string | null
  created_at: string; updated_at: string
}
type DiscoveredJob = {
  external_id: string
  title: string
  company: string
  location: string | null
  employment_type: string | null
  description: string
  source_name: string
  source_url: string | null
  apply_url: string | null
  published_at: string | null
  is_demo: boolean
}
type DiscoveryResponse = {
  provider: string
  results: DiscoveredJob[]
  page: number
  has_more: boolean
}
type CareerCoachResponse = {
  success: boolean
  cv_id: string
  cv_filename: string
  model: string
  evidence: {
    demonstrated_skills: string[]
    completed_achievements: string[]
    responsibilities: string[]
    contributions: string[]
    skills_in_progress: string[]
    not_evidenced_in_cv: string[]
  }
  coaching: {
    career_summary: string[]
    career_paths: string[]
    strengths: string[]
    skills_to_develop: string[]
    development_plan: string[]
    recommended_roles: string[]
    next_steps: string[]
  }
}
type JobForm = {
  title: string; company: string; location: string; employment_type: string
  description: string; required_skills: string; qualification_requirements: string
  experience_requirements: string; salary_min: string; salary_max: string
}
const emptyJob: JobForm = {
  title: '', company: '', location: '', employment_type: 'Full-time',
  description: '', required_skills: '', qualification_requirements: '',
  experience_requirements: '', salary_min: '', salary_max: '',
}
const statuses: Status[] = ['Saved', 'Applied', 'Interview', 'Assessment', 'Offer', 'Rejected', 'Withdrawn']
const fieldClass = 'w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm text-slate-800 outline-none focus:border-violet-400 focus:ring-2 focus:ring-violet-100'
const buttonClass = 'inline-flex items-center justify-center gap-2 rounded-xl bg-violet-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-violet-700 disabled:opacity-50'
const secondaryClass = 'inline-flex items-center justify-center gap-2 rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50'
const cardClass = 'rounded-2xl border border-slate-200 bg-white p-5 shadow-sm'

function messageFrom(error: unknown) {
  const e = error as { response?: { data?: { detail?: string } }; message?: string }
  return e.response?.data?.detail || e.message || 'Something went wrong. Please try again.'
}

export default function CareerWorkspaces({ activePage }: { activePage: Page }) {
  const [jobs, setJobs] = useState<Job[]>([])
  const [matches, setMatches] = useState<Match[]>([])
  const [applications, setApplications] = useState<Application[]>([])
  const [cvs, setCvs] = useState<CVDocumentSummary[]>([])
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [recalculating, setRecalculating] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [form, setForm] = useState<JobForm>(emptyJob)
  const [editingId, setEditingId] = useState<string | null>(null)
  const [selectedJob, setSelectedJob] = useState('')
  const [selectedCv, setSelectedCv] = useState('')
  const [applicationJob, setApplicationJob] = useState('')
  const [applicationStatus, setApplicationStatus] = useState<Status>('Saved')
  const [applicationNotes, setApplicationNotes] = useState('')
  const [discoveryQuery, setDiscoveryQuery] = useState('')
  const [discoveryLocation, setDiscoveryLocation] = useState('South Africa')
  const [discoveryResults, setDiscoveryResults] = useState<DiscoveredJob[]>([])
  const [discoveryPage, setDiscoveryPage] = useState(1)
  const [discoveryHasMore, setDiscoveryHasMore] = useState(false)
  const [discoveryLoading, setDiscoveryLoading] = useState(false)
  const [discoveryError, setDiscoveryError] = useState('')
  const [discoverySearched, setDiscoverySearched] = useState(false)
  const [savingDiscoveryId, setSavingDiscoveryId] = useState<string | null>(null)
  const [coachLoading, setCoachLoading] = useState(false)
  const [coachResult, setCoachResult] = useState<CareerCoachResponse | null>(null)

  const loadData = useCallback(async () => {
    try {
      const [jobResponse, matchResponse, applicationResponse, cvResponse] = await Promise.all([
        api.get<Job[]>('/api/v1/jobs'),
        api.get<Match[]>('/api/v1/matches'),
        api.get<Application[]>('/api/v1/applications'),
        getCVs(),
      ])
      setError('')
      setJobs(jobResponse.data)
      setMatches(matchResponse.data)
      setApplications(applicationResponse.data)
      setCvs(cvResponse)
      if (jobResponse.data.length) setSelectedJob(current => current || jobResponse.data[0].id)
      if (jobResponse.data.length) setApplicationJob(current => current || jobResponse.data[0].id)
      if (cvResponse.length) setSelectedCv(current => current || cvResponse[0].id)
    } catch (e) {
      setError(messageFrom(e))
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    let cancelled = false

    void Promise.resolve().then(() => {
      if (!cancelled) void loadData()
    })

    return () => {
      cancelled = true
    }
  }, [loadData])

  function updateForm(key: keyof JobForm, value: string) {
    setForm(current => ({ ...current, [key]: value }))
  }

  async function saveJob(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')
    setNotice('')
    if (form.description.trim().length < 30) {
      setError('Please enter a job description of at least 30 characters.')
      return
    }
    const payload = {
      title: form.title.trim(), company: form.company.trim(),
      location: form.location.trim() || null,
      employment_type: form.employment_type || null,
      description: form.description.trim(),
      required_skills: form.required_skills.split(',').map(s => s.trim()).filter(Boolean),
      qualification_requirements: form.qualification_requirements.trim() || null,
      experience_requirements: form.experience_requirements.trim() || null,
      salary_min: form.salary_min ? Number(form.salary_min) : null,
      salary_max: form.salary_max ? Number(form.salary_max) : null,
      currency: 'ZAR',
    }
    if (payload.salary_min !== null && payload.salary_max !== null && payload.salary_max < payload.salary_min) {
      setError('Maximum salary cannot be lower than minimum salary.')
      return
    }
    setSaving(true)
    try {
      if (editingId) await api.patch(`/api/v1/jobs/${editingId}`, payload)
      else await api.post('/api/v1/jobs', payload)
      setForm(emptyJob)
      setEditingId(null)
      setNotice(editingId ? 'Job updated successfully.' : 'Job saved successfully.')
      await loadData()
    } catch (e) { setError(messageFrom(e)) }
    finally { setSaving(false) }
  }

  function startEdit(job: Job) {
    setEditingId(job.id)
    setForm({
      title: job.title, company: job.company, location: job.location || '',
      employment_type: job.employment_type || 'Full-time', description: job.description,
      required_skills: job.required_skills.join(', '),
      qualification_requirements: job.qualification_requirements || '',
      experience_requirements: job.experience_requirements || '',
      salary_min: job.salary_min?.toString() || '', salary_max: job.salary_max?.toString() || '',
    })
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  async function deleteJob(job: Job) {
    if (!window.confirm(`Delete "${job.title}" at ${job.company}? Its saved matches will also be deleted.`)) return
    setError('')
    try {
      await api.delete(`/api/v1/jobs/${job.id}`)
      setNotice('Job deleted.')
      if (editingId === job.id) { setEditingId(null); setForm(emptyJob) }
      await loadData()
    } catch (e) { setError(messageFrom(e)) }
  }

  async function generateCareerPlan(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')
    setNotice('')
    setCoachResult(null)

    if (!selectedCv) {
      setError('Upload a CV before generating your career plan.')
      return
    }

    setCoachLoading(true)
    try {
      const response = await api.post<CareerCoachResponse>(
        '/api/v1/ai/career-coach',
        { cv_id: selectedCv },
      )
      setCoachResult(response.data)
      setNotice('Your career plan has been generated.')
    } catch (e) {
      setError(messageFrom(e))
    } finally {
      setCoachLoading(false)
    }
  }
  async function calculateMatch(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')
    setNotice('')
    if (!selectedJob || !selectedCv) { setError('Select both a job and a CV first.'); return }
    setSaving(true)
    try {
      await api.post('/api/v1/matches', { job_id: selectedJob, cv_document_id: selectedCv })
      setNotice('Your CV and job match has been calculated.')
      await loadData()
    } catch (e) { setError(messageFrom(e)) }
    finally { setSaving(false) }
  }

  async function createApplication(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')
    setNotice('')
    if (!applicationJob) { setError('Create a job description first.'); return }
    setSaving(true)
    try {
      await api.post('/api/v1/applications', {
        job_id: applicationJob, status: applicationStatus,
        notes: applicationNotes.trim() || null,
        applied_at: applicationStatus === 'Saved' ? null : new Date().toISOString(),
      })
      setApplicationNotes('')
      setApplicationStatus('Saved')
      setNotice('Application added to your tracker.')
      await loadData()
    } catch (e) { setError(messageFrom(e)) }
    finally { setSaving(false) }
  }

  async function saveDiscoveredJob(job: DiscoveredJob) {
    setError('')
    setNotice('')
    setSavingDiscoveryId(job.external_id)

    try {
      const response = await api.post<Job>(
        `/api/v1/job-discovery/${encodeURIComponent(job.external_id)}/save`
      )
      await loadData()
      setNotice(`"${response.data.title}" saved to My Jobs and added to your application tracker.`)
    } catch (e) {
      setError(messageFrom(e))
    } finally {
      setSavingDiscoveryId(null)
    }
  }
  async function searchDiscoveredJobs(
    event?: FormEvent<HTMLFormElement>,
    page = 1
  ) {
    event?.preventDefault()
    if (discoveryQuery.trim().length < 2) {
      setDiscoveryError('Enter at least two characters for the job search.')
      return
    }

    setDiscoveryLoading(true)
    setDiscoveryError('')
    setDiscoverySearched(true)

    try {
      const response = await api.post<DiscoveryResponse>(
        '/api/v1/job-discovery/search',
        {
          query: discoveryQuery.trim(),
          location: discoveryLocation.trim() || null,
          page,
        }
      )
      setDiscoveryResults(response.data.results)
      setDiscoveryPage(response.data.page)
      setDiscoveryHasMore(response.data.has_more)
    } catch (e) {
      const failure = e as {
        response?: { status?: number }
        message?: string
      }
      setDiscoveryResults([])
      setDiscoveryHasMore(false)
      setDiscoveryError(
        failure.response?.status === 503
          ? 'Job discovery is not configured yet. A vacancy provider with public-service usage rights must be connected first.'
          : messageFrom(e)
      )
    } finally {
      setDiscoveryLoading(false)
    }
  }

  async function changeStatus(id: string, status: Status) {
    setError('')
    try {
      await api.patch(`/api/v1/applications/${id}`, { status })
      setApplications(current => current.map(a => a.id === id ? { ...a, status } : a))
      setNotice('Application status updated.')
    } catch (e) { setError(messageFrom(e)) }
  }

  async function deleteApplication(id: string) {
    if (!window.confirm('Delete this application record?')) return
    setError('')
    try {
      await api.delete(`/api/v1/applications/${id}`)
      setApplications(current => current.filter(a => a.id !== id))
      setNotice('Application removed.')
    } catch (e) { setError(messageFrom(e)) }
  }


  async function recalculateMatches() {
    if (!matches.length || recalculating || saving) return

    const confirmed = window.confirm(
      `Recalculate all ${matches.length} saved matches using the latest matching rules?`
    )
    if (!confirmed) return

    setError('')
    setNotice('')
    setRecalculating(true)

    try {
      const response = await api.post<{
        total: number
        updated: number
        skipped: number
      }>('/api/v1/matches/recalculate')

      await loadData()

      const { updated, skipped } = response.data
      setNotice(
        `${updated} saved match${updated === 1 ? '' : 'es'} recalculated.` +
        (skipped ? ` ${skipped} could not be recalculated.` : '')
      )
    } catch (e) {
      setError(messageFrom(e))
    } finally {
      setRecalculating(false)
    }
  }

  const jobFor = (id: string) => jobs.find(j => j.id === id)
  const title = activePage === 'Find Jobs'
    ? 'Your saved jobs'
    : activePage === 'Job Matches'
      ? 'CV-to-job matching'
      : activePage === 'Applications'
        ? 'Your application tracker'
        : 'Your AI career coach'
  const subtitle = activePage === 'Find Jobs'
    ? 'Save job descriptions and keep the opportunities you want to pursue in one place.'
    : activePage === 'Job Matches'
      ? 'Compare one of your saved CVs with a job description and identify skills gaps.'
      : activePage === 'Applications'
        ? 'Track each opportunity from saving it through interviews and final outcomes.'
        : 'Explore career directions and build a practical development plan from your CV.'

  return (
    <div className="space-y-6">
      <header className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="text-xs font-bold uppercase tracking-[0.18em] text-violet-600">CareerPilot AI workspace</p>
          <h1 className="mt-2 text-2xl font-bold text-slate-900">{title}</h1>
          <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-500">{subtitle}</p>
        </div>
        <button className={secondaryClass} onClick={() => void loadData()} disabled={loading}>
          <RefreshCw size={15} /> Refresh
        </button>
      </header>

      {error && <div role="alert" className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">{error}</div>}
      {notice && <div role="status" className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-700">{notice}</div>}
      {loading ? <div className={cardClass}><p className="text-sm text-slate-500">Loading your workspace...</p></div> : (
        <>
          {activePage === 'Find Jobs' && <>
            <section className={`${cardClass} space-y-4`}>
              <div>
                <div className="flex items-center gap-2">
                  <Search size={19} className="text-violet-600" />
                  <h2 className="font-semibold text-slate-900">Discover job opportunities</h2>
                </div>
                <p className="mt-2 text-sm leading-6 text-slate-500">
                  Search for vacancies by job title, skills or keywords. Search results will appear here when a licensed vacancy provider is connected.
                </p>
              </div>

              <form onSubmit={searchDiscoveredJobs} className="grid gap-3 sm:grid-cols-[1fr_1fr_auto]">
                <input
                  className={fieldClass}
                  placeholder="Job title or keywords"
                  value={discoveryQuery}
                  onChange={e => setDiscoveryQuery(e.target.value)}
                  minLength={2}
                  maxLength={120}
                  required
                />
                <input
                  className={fieldClass}
                  placeholder="Location"
                  value={discoveryLocation}
                  onChange={e => setDiscoveryLocation(e.target.value)}
                  maxLength={120}
                />
                <button className={buttonClass} disabled={discoveryLoading}>
                  <Search size={16} />
                  {discoveryLoading ? 'Searching...' : 'Search vacancies'}
                </button>
              </form>

              {discoveryError && (
                <div role="status" className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800">
                  {discoveryError}
                </div>
              )}

              {discoverySearched && !discoveryLoading && !discoveryError && discoveryResults.length === 0 && (
                <p className="text-sm text-slate-500">No vacancies were returned for this search.</p>
              )}

              {discoveryResults.length > 0 && (
                <div className="space-y-3">
                  <p className="text-xs font-medium text-slate-500">
                    {discoveryResults.length} vacancies returned | Page {discoveryPage}
                  </p>
                  {discoveryResults.map(job => (
                    <article key={`${job.source_name}-${job.external_id}`} className="rounded-xl border border-violet-100 bg-violet-50/30 p-4">
                      {job.is_demo && (
                        <p className="mb-2 inline-flex rounded-full bg-amber-100 px-3 py-1 text-xs font-semibold text-amber-800">
                          <p className="mb-2 inline-flex rounded-full bg-amber-100 px-3 py-1 text-xs font-semibold text-amber-800">Sample vacancy - not a live job advert</p>
                        </p>
                      )}
                      <h3 className="font-semibold text-slate-900">{job.title}</h3>
                      <p className="mt-1 text-sm font-medium text-violet-700">{job.company}</p>
                      <p className="mt-1 text-xs text-slate-500">
                        {[job.location, job.employment_type].filter(Boolean).join(' | ')}
                      </p>
                      {job.published_at && (
                        <p className="mt-2 text-xs text-slate-500">
                          Published: {new Date(job.published_at).toLocaleDateString()}
                        </p>
                      )}
                      <p className="mt-3 whitespace-pre-line text-sm leading-6 text-slate-600 line-clamp-4">
                        {job.description}
                      </p>
                                            <div className="mt-3 flex flex-wrap items-center gap-3 text-sm">
                        {job.source_url && (
                          <a className="font-medium text-violet-700 underline" href={job.source_url} target="_blank" rel="noreferrer">
                            View at {job.source_name}
                          </a>
                        )}
                        {job.apply_url && (
                          <a className="font-medium text-violet-700 underline" href={job.apply_url} target="_blank" rel="noreferrer">
                            Apply for vacancy
                          </a>
                        )}
                        {!job.source_url && !job.apply_url && (
                          <span className="text-xs text-slate-500">No external application link for this sample.</span>
                        )}
                        <button
                          type="button"
                          className={buttonClass}
                          disabled={savingDiscoveryId !== null}
                          onClick={() => void saveDiscoveredJob(job)}
                        >
                          <Plus size={16} />
                          {savingDiscoveryId === job.external_id ? 'Saving...' : 'Save to My Jobs'}
                        </button>
                      </div>
                    </article>
                  ))}
                  {discoveryHasMore && (
                    <button
                      type="button"
                      className={secondaryClass}
                      disabled={discoveryLoading}
                      onClick={() => void searchDiscoveredJobs(undefined, discoveryPage + 1)}
                    >
                      Load more vacancies
                    </button>
                  )}
                </div>
              )}
            </section>

            <form onSubmit={saveJob} className={`${cardClass} space-y-4`}>
              <div className="flex items-center justify-between gap-3">
                <h2 className="font-semibold text-slate-900">{editingId ? 'Edit job description' : 'Add a job opportunity'}</h2>
                {editingId && <button type="button" className={secondaryClass} onClick={() => { setEditingId(null); setForm(emptyJob) }}>Cancel edit</button>}
              </div>
              <div className="grid gap-3 sm:grid-cols-2">
                <input className={fieldClass} placeholder="Job title *" required minLength={2} value={form.title} onChange={e => updateForm('title', e.target.value)} />
                <input className={fieldClass} placeholder="Company *" required minLength={2} value={form.company} onChange={e => updateForm('company', e.target.value)} />
                <input className={fieldClass} placeholder="Location" value={form.location} onChange={e => updateForm('location', e.target.value)} />
                <select className={fieldClass} value={form.employment_type} onChange={e => updateForm('employment_type', e.target.value)}>
                  {['Full-time', 'Part-time', 'Contract', 'Temporary', 'Internship', 'Remote', 'Other'].map(v => <option key={v}>{v}</option>)}
                </select>
              </div>
              <textarea className={fieldClass} rows={5} placeholder="Full job description (at least 30 characters) *" required minLength={30} value={form.description} onChange={e => updateForm('description', e.target.value)} />
              <input className={fieldClass} placeholder="Required skills, separated by commas" value={form.required_skills} onChange={e => updateForm('required_skills', e.target.value)} />
              <div className="grid gap-3 sm:grid-cols-2">
                <textarea className={fieldClass} rows={2} placeholder="Qualification requirements (optional)" value={form.qualification_requirements} onChange={e => updateForm('qualification_requirements', e.target.value)} />
                <textarea className={fieldClass} rows={2} placeholder="Experience requirements (optional)" value={form.experience_requirements} onChange={e => updateForm('experience_requirements', e.target.value)} />
              </div>
              <div className="grid gap-3 sm:grid-cols-2">
                <input className={fieldClass} type="number" min="0" placeholder="Minimum salary (ZAR)" value={form.salary_min} onChange={e => updateForm('salary_min', e.target.value)} />
                <input className={fieldClass} type="number" min="0" placeholder="Maximum salary (ZAR)" value={form.salary_max} onChange={e => updateForm('salary_max', e.target.value)} />
              </div>
              <button className={buttonClass} disabled={saving}><Plus size={16} /> {saving ? 'Saving...' : editingId ? 'Update job' : 'Save job'}</button>
            </form>
            <section className="space-y-3">
              <div className="flex items-center justify-between"><h2 className="font-semibold text-slate-900">Saved opportunities</h2><span className="text-xs text-slate-500">{jobs.length} jobs</span></div>
              {jobs.length === 0 ? <div className={cardClass}><p className="text-sm text-slate-500">No jobs saved yet. Add your first job description above.</p></div> : jobs.map(job => (
                <article key={job.id} className={cardClass}>
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div><h3 className="font-semibold text-slate-900">{job.title}</h3><p className="mt-1 text-sm text-violet-700">{job.company}</p><p className="mt-1 text-xs text-slate-500">{[job.location, job.employment_type].filter(Boolean).join(' | ')}</p></div>
                    <div className="flex gap-2"><button className={secondaryClass} onClick={() => startEdit(job)}><Pencil size={14} /> Edit</button><button className={secondaryClass} onClick={() => void deleteJob(job)}><Trash2 size={14} /> Delete</button></div>
                  </div>
                  {job.required_skills.length > 0 && <div className="mt-3 flex flex-wrap gap-2">{job.required_skills.map(skill => <span key={skill} className="rounded-full bg-violet-50 px-3 py-1 text-xs text-violet-700">{skill}</span>)}</div>}
                  <p className="mt-3 whitespace-pre-line text-sm leading-6 text-slate-600">{job.description}</p>
                  {(job.salary_min !== null || job.salary_max !== null) && <p className="mt-3 text-xs font-medium text-slate-600">Salary: {job.currency === 'ZAR' ? 'R' : ''}{job.salary_min?.toLocaleString('en-ZA') || 'Not specified'} - {job.currency === 'ZAR' ? 'R' : ''}{job.salary_max?.toLocaleString('en-ZA') || 'Not specified'} {job.currency}</p>}
                </article>
              ))}
            </section>
          </>}

          {activePage === 'Job Matches' && <>
            <form onSubmit={calculateMatch} className={`${cardClass} space-y-4`}>
              <h2 className="font-semibold text-slate-900">Calculate a match</h2>
              <div className="grid gap-3 sm:grid-cols-2">
                <label className="space-y-2 text-xs font-semibold text-slate-600">Choose a saved job
                  <select className={fieldClass} value={selectedJob} onChange={e => setSelectedJob(e.target.value)} required>
                    <option value="">Select a job</option>{jobs.map(j => <option key={j.id} value={j.id}>{j.title} | {j.company}</option>)}
                  </select>
                </label>
                <label className="space-y-2 text-xs font-semibold text-slate-600">Choose a saved CV
                  <select className={fieldClass} value={selectedCv} onChange={e => setSelectedCv(e.target.value)} required>
                    <option value="">Select a CV</option>{cvs.map(cv => <option key={cv.id} value={cv.id}>{cv.original_filename}</option>)}
                  </select>
                </label>
              </div>
              <button className={buttonClass} disabled={saving || !jobs.length || !cvs.length}><Target size={16} /> {saving ? 'Analysing...' : 'Calculate job match'}</button>
              {!jobs.length && <p className="text-xs text-amber-700">Add a job description in Find Jobs first.</p>}
              {!cvs.length && <p className="text-xs text-amber-700">Upload a CV in My CV first.</p>}
            </form>
            <section className="space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <h2 className="font-semibold text-slate-900">Your match results</h2>
                {matches.length > 0 && (
                  <button
                    type="button"
                    className={secondaryClass}
                    onClick={() => void recalculateMatches()}
                    disabled={recalculating || saving || loading}
                  >
                    <RefreshCw size={15} className={recalculating ? "animate-spin" : ""} />
                    {recalculating ? "Recalculating..." : "Recalculate saved matches"}
                  </button>
                )}
              </div>
              {matches.length === 0 ? <div className={cardClass}><p className="text-sm text-slate-500">No matches yet. Select a job and CV above to calculate your first match.</p></div> : matches.map(match => {
                const job = jobFor(match.job_id)
                const cv = cvs.find(c => c.id === match.cv_document_id)
                const analysis = match.analysis as {
                  explanation?: string[]
                  qualification_evidence?: { matched_terms?: string[]; missing_terms?: string[] }
                  experience_evidence?: { matched_terms?: string[]; missing_terms?: string[] }
                }
                const matchStrength = match.match_score >= 80
                  ? 'Strong keyword alignment'
                  : match.match_score >= 60
                    ? 'Moderate keyword alignment'
                    : 'More development needed'

                return <article key={match.id} className={cardClass}>
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <div>
                      <h3 className="font-semibold text-slate-900">{job?.title || 'Saved job'}</h3>
                      <p className="text-sm text-slate-500">{job?.company || 'Company details unavailable'} ? {cv?.original_filename || 'CV'}</p>
                      <p className="mt-1 text-xs font-medium text-violet-700">{matchStrength}</p>
                    </div>
                    <div className="rounded-2xl bg-violet-50 px-4 py-3 text-center">
                      <p className="text-2xl font-bold text-violet-700">{match.match_score}%</p>
                      <p className="text-[10px] font-semibold uppercase tracking-wide text-violet-600">Match score</p>
                    </div>
                  </div>

                  <div className="mt-4 h-2 overflow-hidden rounded-full bg-slate-100">
                    <div className="h-full rounded-full bg-violet-500" style={{ width: `${Math.max(0, Math.min(100, match.match_score))}%` }} />
                  </div>

                  <div className="mt-4 grid gap-3 sm:grid-cols-3">
                    <div className="rounded-xl bg-slate-50 p-3">
                      <p className="text-xs text-slate-500">Skills</p>
                      <p className="text-lg font-semibold text-slate-800">{match.skills_score}%</p>
                    </div>
                    <div className="rounded-xl bg-slate-50 p-3">
                      <p className="text-xs text-slate-500">Qualification keywords</p>
                      <p className="text-lg font-semibold text-slate-800">{match.qualification_score === null ? 'Not assessed' : `${match.qualification_score}%`}</p>
                    </div>
                    <div className="rounded-xl bg-slate-50 p-3">
                      <p className="text-xs text-slate-500">Experience keywords</p>
                      <p className="text-lg font-semibold text-slate-800">{match.experience_score === null ? 'Not assessed' : `${match.experience_score}%`}</p>
                    </div>
                  </div>

                  <div className="mt-4 grid gap-4 sm:grid-cols-2">
                    <div>
                      <p className="mb-2 text-xs font-semibold text-emerald-700">Matched skills</p>
                      <div className="flex flex-wrap gap-2">
                        {match.matched_skills.length ? match.matched_skills.map(s => <span key={s} className="rounded-full bg-emerald-50 px-3 py-1 text-xs text-emerald-700">{s}</span>) : <span className="text-xs text-slate-400">No matched skills listed.</span>}
                      </div>
                    </div>
                    <div>
                      <p className="mb-2 text-xs font-semibold text-amber-700">Skills to develop</p>
                      <div className="flex flex-wrap gap-2">
                        {match.missing_skills.length ? match.missing_skills.map(s => <span key={s} className="rounded-full bg-amber-50 px-3 py-1 text-xs text-amber-700">{s}</span>) : <span className="text-xs text-slate-400">No missing skills listed.</span>}
                      </div>
                      <p className="mt-2 text-xs text-slate-500">These are potential development areas, not automatic reasons for rejection.</p>
                    </div>
                  </div>

                  {(analysis.qualification_evidence || analysis.experience_evidence) && (
                    <div className="mt-4 rounded-xl border border-slate-100 p-3">
                      <h4 className="text-sm font-semibold text-slate-800">Comparison evidence</h4>
                      {analysis.qualification_evidence && (
                        <div className="mt-3">
                          <p className="text-xs font-semibold text-slate-600">Qualification keywords found in your CV</p>
                          <p className="mt-1 text-xs text-slate-500">{analysis.qualification_evidence.matched_terms?.join(', ') || 'No matching keywords found.'}</p>
                          {!!analysis.qualification_evidence.missing_terms?.length && <p className="mt-1 text-xs text-amber-700">Not found: {analysis.qualification_evidence.missing_terms.join(', ')}</p>}
                        </div>
                      )}
                      {analysis.experience_evidence && (
                        <div className="mt-3">
                          <p className="text-xs font-semibold text-slate-600">Experience keywords found in your CV</p>
                          <p className="mt-1 text-xs text-slate-500">{analysis.experience_evidence.matched_terms?.join(', ') || 'No matching keywords found.'}</p>
                          {!!analysis.experience_evidence.missing_terms?.length && <p className="mt-1 text-xs text-amber-700">Not found: {analysis.experience_evidence.missing_terms.join(', ')}</p>}
                        </div>
                      )}
                    </div>
                  )}

                  {!!analysis.explanation?.length && (
                    <div className="mt-4 rounded-xl bg-violet-50/70 p-3">
                      <h4 className="text-sm font-semibold text-slate-800">How this score was calculated</h4>
                      <ul className="mt-2 list-disc space-y-1 pl-5 text-xs text-slate-600">
                        {analysis.explanation.map((item, index) => <li key={index}>{item}</li>)}
                      </ul>
                    </div>
                  )}

                  <p className="mt-4 text-xs text-slate-500">This score is a keyword-based comparison to help guide your job search. It is not a hiring decision or a guarantee of an interview. Qualifications and work history are not independently verified.</p>
                </article>
              })}
            </section>
          </>}

          {activePage === 'AI Career Coach' && <>
            <section className={`${cardClass} space-y-4`}>
              <div className="flex items-center gap-2">
                <Sparkles size={20} className="text-violet-600" />
                <h2 className="font-semibold text-slate-900">Build your career plan</h2>
              </div>
              <p className="text-sm leading-6 text-slate-600">
                The local AI coach reviews your selected CV to identify career directions,
                strengths and practical skills-development steps. It does not guarantee employment.
              </p>
              <form onSubmit={generateCareerPlan} className="space-y-4">
                <label className="block space-y-2 text-xs font-semibold text-slate-600">
                  Choose the CV to analyse
                  <select
                    className={fieldClass}
                    value={selectedCv}
                    onChange={e => {
                      setSelectedCv(e.target.value)
                      setCoachResult(null)
                    }}
                    required
                  >
                    <option value="">Select a saved CV</option>
                    {cvs.map(cv => (
                      <option key={cv.id} value={cv.id}>{cv.original_filename}</option>
                    ))}
                  </select>
                </label>
                <button className={buttonClass} disabled={coachLoading || !cvs.length || !selectedCv}>
                  <Sparkles size={16} />
                  {coachLoading ? 'Generating your career plan...' : 'Generate career plan'}
                </button>
                {!cvs.length && (
                  <p className="text-xs text-amber-700">Upload a CV in My CV before using the Career Coach.</p>
                )}
              </form>
            </section>

            {coachResult && (
              <section className="space-y-4">
                <div className={`${cardClass} space-y-2`}>
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <h2 className="font-semibold text-slate-900">Your career overview</h2>
                    <span className="rounded-full bg-violet-50 px-3 py-1 text-xs font-medium text-violet-700">
                      {coachResult.model}
                    </span>
                  </div>
                  <p className="text-xs text-slate-500">Based on: {coachResult.cv_filename}</p>
                  <ul className="list-disc space-y-2 pl-5 text-sm leading-6 text-slate-700">
                    {coachResult.coaching.career_summary.map((item, index) => <li key={index}>{item}</li>)}
                  </ul>
                </div>

                <article className={`${cardClass} space-y-4`}>
                  <div>
                    <h3 className="font-semibold text-slate-900">What your CV demonstrates</h3>
                    <p className="mt-1 text-xs text-slate-500">
                      Evidence extracted from the selected CV, separately from AI recommendations.
                    </p>
                  </div>
                  {([
                    ['Demonstrated skills', coachResult.evidence.demonstrated_skills],
                    ['Completed achievements found', coachResult.evidence.completed_achievements],
                    ['Responsibilities and duties', coachResult.evidence.responsibilities],
                    ['Team contributions', coachResult.evidence.contributions],
                    ['Explicit learning or training in progress', coachResult.evidence.skills_in_progress],
                    ['Not evidenced in this CV', coachResult.evidence.not_evidenced_in_cv],
                  ] as [string, string[]][]).map(([heading, items]) => (
                    <div key={heading}>
                      <h4 className="text-sm font-medium text-slate-800">{heading}</h4>
                      {items.length ? (
                        <ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-slate-700">
                          {items.map((item, index) => <li key={index}>{item}</li>)}
                        </ul>
                      ) : (
                        <p className="mt-1 text-xs text-slate-500">
                          No clear evidence identified in this CV.
                        </p>
                      )}
                    </div>
                  ))}
                  <p className="text-xs leading-5 text-slate-500">
                    ?Not evidenced? means the CV did not clearly mention the capability.
                    It does not mean you do not have it.
                  </p>
                </article>

                {([
                  ['Career paths to explore', coachResult.coaching.career_paths],
                  ['Your demonstrated strengths', coachResult.coaching.strengths],
                  ['Skills to develop', coachResult.coaching.skills_to_develop],
                  ['Your development plan', coachResult.coaching.development_plan],
                  ['Recommended roles', coachResult.coaching.recommended_roles],
                  ['Practical next steps', coachResult.coaching.next_steps],
                ] as [string, string[]][]).map(([heading, items]) => (
                  <article key={heading} className={`${cardClass} space-y-3`}>
                    <h3 className="font-semibold text-slate-900">{heading}</h3>
                    <ul className="list-disc space-y-2 pl-5 text-sm leading-6 text-slate-700">
                      {items.map((item, index) => <li key={index}>{item}</li>)}
                    </ul>
                  </article>
                ))}

                <p className="text-xs leading-5 text-slate-500">
                  AI-generated guidance is based on the information in your CV. Check suggestions
                  for accuracy and relevance. Skills suggested for development are not claims that
                  you already have those skills.
                </p>
              </section>
            )}
            <CareerCoachChat cvs={cvs} selectedCv={selectedCv} />
          </>}
          {activePage === 'Applications' && <>
            <form onSubmit={createApplication} className={`${cardClass} space-y-4`}>
              <h2 className="font-semibold text-slate-900">Track a job application</h2>
              <div className="grid gap-3 sm:grid-cols-2">
                <label className="space-y-2 text-xs font-semibold text-slate-600">Saved job
                  <select className={fieldClass} value={applicationJob} onChange={e => setApplicationJob(e.target.value)} required>
                    <option value="">Select a job</option>{jobs.map(j => <option key={j.id} value={j.id}>{j.title} | {j.company}</option>)}
                  </select>
                </label>
                <label className="space-y-2 text-xs font-semibold text-slate-600">Application status
                  <select className={fieldClass} value={applicationStatus} onChange={e => setApplicationStatus(e.target.value as Status)}>{statuses.map(s => <option key={s}>{s}</option>)}</select>
                </label>
              </div>
              <textarea className={fieldClass} rows={3} placeholder="Notes (optional)" value={applicationNotes} onChange={e => setApplicationNotes(e.target.value)} />
              <button className={buttonClass} disabled={saving || !jobs.length}><Plus size={16} /> {saving ? 'Saving...' : 'Add to applications'}</button>
              {!jobs.length && <p className="text-xs text-amber-700">Add a job in Find Jobs before tracking an application.</p>}
            </form>
            <section className="space-y-3">
              <div className="flex items-center justify-between"><h2 className="font-semibold text-slate-900">Application history</h2><span className="text-xs text-slate-500">{applications.length} records</span></div>
              {applications.length === 0 ? <div className={cardClass}><p className="text-sm text-slate-500">No applications tracked yet.</p></div> : applications.map(app => {
                const job = jobFor(app.job_id)
                return <article key={app.id} className={`${cardClass} flex flex-wrap items-center justify-between gap-4`}>
                  <div className="min-w-0 flex-1"><h3 className="font-semibold text-slate-900">{job?.title || 'Saved job'}</h3><p className="mt-1 text-sm text-slate-500">{job?.company || 'Company details unavailable'}</p><p className="mt-1 text-xs text-slate-400">Updated {new Date(app.updated_at).toLocaleDateString()}</p>{app.notes && <p className="mt-2 text-sm text-slate-600">{app.notes}</p>}</div>
                  <div className="flex items-center gap-2"><select aria-label={`Status for ${job?.title || 'application'}`} className={`${fieldClass} min-w-32`} value={app.status} onChange={e => void changeStatus(app.id, e.target.value as Status)}>{statuses.map(s => <option key={s}>{s}</option>)}</select><button aria-label="Delete application" className={secondaryClass} onClick={() => void deleteApplication(app.id)}><Trash2 size={15} /></button></div>
                </article>
              })}
            </section>
          </>}
        </>
      )}
      <div className="flex items-center gap-2 text-xs text-slate-400"><BriefcaseBusiness size={14} /> Your saved records are private to your account.</div>
    </div>
  )
}
