import { useEffect, useRef, useState } from 'react'
import {
  AlertCircle,
  CheckCircle2,
  FileText,
  LoaderCircle,
  RefreshCw,
  Sparkles,
  Upload,
} from 'lucide-react'
import {
  getCV,
  getCVImprovements,
  getCVs,
  uploadCV,
} from '../api/cvs'
import type {
  CVDocumentDetail,
  CVDocumentSummary,
  CVImprovementResult,
} from '../api/cvs'

function formatFileSize(bytes: number) {
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`
}

function formatDate(value: string) {
  return new Date(value).toLocaleDateString('en-ZA', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  })
}

function ErrorMessage({ message }: { message: string }) {
  return (
    <div className="flex items-start gap-3 rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">
      <AlertCircle size={18} className="mt-0.5 shrink-0" />
      <p>{message}</p>
    </div>
  )
}

export default function CVWorkspace() {
  const fileInput = useRef<HTMLInputElement>(null)

  const [cvs, setCvs] = useState<CVDocumentSummary[]>([])
  const [selectedCV, setSelectedCV] = useState<CVDocumentDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [uploading, setUploading] = useState(false)
  const [analysing, setAnalysing] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [improvements, setImprovements] =
    useState<CVImprovementResult | null>(null)

  async function loadCVs() {
    setLoading(true)
    setError('')

    try {
      const documents = await getCVs()
      setCvs(documents)

      if (selectedCV) {
        const updated = documents.find((cv) => cv.id === selectedCV.id)
        if (updated) {
          setSelectedCV(await getCV(updated.id))
        } else {
          setSelectedCV(null)
        }
      } else if (documents.length > 0) {
        setSelectedCV(await getCV(documents[0].id))
      }
    } catch (err) {
      console.error('CV loading failed:', err)
      setError('Could not load your CVs. Please check that the backend is running.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void Promise.resolve().then(() => loadCVs())
    // Load the user's CV collection when the workspace opens.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  async function handleUpload(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0]
    if (!file) return

    setError('')
    setSuccess('')
    setImprovements(null)

    const extension = file.name.split('.').pop()?.toLowerCase()

    if (!['pdf', 'docx'].includes(extension || '')) {
      setError('Please choose a PDF or DOCX file.')
      event.target.value = ''
      return
    }

    if (file.size > 5 * 1024 * 1024) {
      setError('Your CV must not exceed 5 MB.')
      event.target.value = ''
      return
    }

    if (file.size === 0) {
      setError('The selected file is empty.')
      event.target.value = ''
      return
    }

    setUploading(true)

    try {
      const uploaded = await uploadCV(file)
      setSelectedCV(uploaded)
      setCvs((previous) => [
        uploaded,
        ...previous.filter((cv) => cv.id !== uploaded.id),
      ])
      setSuccess('Your CV was uploaded and analysed successfully.')
    } catch (err) {
      console.error('CV upload failed:', err)
      setError(
        'CV upload failed. Check that the file is a readable, unprotected PDF or DOCX.',
      )
    } finally {
      setUploading(false)
      event.target.value = ''
    }
  }

  async function selectCV(id: string) {
    setError('')
    setSuccess('')
    setImprovements(null)
    setLoading(true)

    try {
      setSelectedCV(await getCV(id))
    } catch (err) {
      console.error('CV details loading failed:', err)
      setError('Could not open this CV. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  async function requestImprovements() {
    if (!selectedCV) return

    setAnalysing(true)
    setError('')
    setSuccess('')
    setImprovements(null)

    try {
      const result = await getCVImprovements(selectedCV.id)
      setImprovements(result)
    } catch (err) {
      console.error('AI CV improvement failed:', err)
      setError(
        'The AI coach could not generate suggestions. Check that Ollama is running and its configured model is available.',
      )
    } finally {
      setAnalysing(false)
    }
  }

  const analysis = selectedCV?.analysis

  return (
    <div className="space-y-6">
      <section className="rounded-2xl border border-teal-100 bg-gradient-to-br from-teal-50 via-white to-violet-50 p-6 sm:p-8">
        <div className="flex flex-col justify-between gap-5 sm:flex-row sm:items-center">
          <div>
            <p className="text-[10px] font-bold tracking-[0.18em] text-teal-700">
              YOUR CAREER PROFILE
            </p>
            <h2 className="mt-2 text-2xl font-bold text-slate-800">
              My CV workspace
            </h2>
            <p className="mt-2 max-w-xl text-sm leading-6 text-slate-600">
              Upload your CV, review the information extracted from it and
              get practical improvement suggestions from your local AI coach.
            </p>
          </div>

          <button
            onClick={() => fileInput.current?.click()}
            disabled={uploading}
            className="inline-flex shrink-0 items-center justify-center gap-2 rounded-xl bg-teal-700 px-5 py-3 text-sm font-semibold text-white transition hover:bg-teal-600 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {uploading
              ? <LoaderCircle size={17} className="animate-spin" />
              : <Upload size={17} />}
            {uploading ? 'Uploading CV...' : 'Upload a CV'}
          </button>

          <input
            ref={fileInput}
            type="file"
            accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            className="hidden"
            onChange={handleUpload}
          />
        </div>

        <p className="mt-5 text-xs text-slate-500">
          Supported formats: PDF and DOCX. Maximum file size: 5 MB.
        </p>
      </section>

      {error && <ErrorMessage message={error} />}

      {success && (
        <div className="flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-700">
          <CheckCircle2 size={18} />
          {success}
        </div>
      )}

      <div className="grid grid-cols-1 items-start gap-6 xl:grid-cols-[300px_minmax(0,1fr)]">
        <section className="rounded-2xl border border-slate-200 bg-white p-5">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h3 className="font-bold text-slate-800">Saved CVs</h3>
              <p className="mt-1 text-xs text-slate-500">
                {cvs.length} {cvs.length === 1 ? 'document' : 'documents'}
              </p>
            </div>
            <button
              onClick={() => void loadCVs()}
              disabled={loading}
              title="Refresh CV list"
              className="rounded-lg p-2 text-slate-500 hover:bg-teal-50 hover:text-teal-700"
            >
              <RefreshCw size={16} className={loading ? 'animate-spin' : ''} />
            </button>
          </div>

          {loading && cvs.length === 0 ? (
            <div className="flex items-center gap-2 py-8 text-sm text-slate-500">
              <LoaderCircle size={17} className="animate-spin" />
              Loading your CVs...
            </div>
          ) : cvs.length === 0 ? (
            <div className="rounded-xl bg-slate-50 px-4 py-8 text-center">
              <FileText size={28} className="mx-auto text-slate-400" />
              <p className="mt-3 text-sm font-semibold text-slate-700">
                No CV uploaded yet
              </p>
              <p className="mt-1 text-xs leading-5 text-slate-500">
                Upload your first CV to begin.
              </p>
            </div>
          ) : (
            <div className="space-y-2">
              {cvs.map((cv) => (
                <button
                  key={cv.id}
                  onClick={() => void selectCV(cv.id)}
                  className={`flex w-full items-start gap-3 rounded-xl border p-3 text-left transition ${
                    selectedCV?.id === cv.id
                      ? 'border-teal-300 bg-teal-50'
                      : 'border-slate-100 bg-white hover:border-teal-200 hover:bg-slate-50'
                  }`}
                >
                  <span className="rounded-lg bg-teal-100 p-2 text-teal-700">
                    <FileText size={18} />
                  </span>
                  <span className="min-w-0 flex-1">
                    <span className="block truncate text-sm font-semibold text-slate-800">
                      {cv.original_filename}
                    </span>
                    <span className="mt-1 block text-xs text-slate-500">
                      {cv.file_type.toUpperCase()} · {formatFileSize(cv.file_size)}
                    </span>
                    <span className="mt-1 block text-[11px] text-slate-400">
                      {formatDate(cv.created_at)}
                    </span>
                  </span>
                </button>
              ))}
            </div>
          )}
        </section>

        <div className="min-w-0 space-y-6">
          {!selectedCV ? (
            <section className="rounded-2xl border border-slate-200 bg-white p-8 text-center">
              <FileText size={34} className="mx-auto text-teal-600" />
              <h3 className="mt-4 font-bold text-slate-800">
                Your CV analysis will appear here
              </h3>
              <p className="mt-2 text-sm text-slate-500">
                Upload a CV or select an existing document to review its details.
              </p>
            </section>
          ) : (
            <>
              <section className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6">
                <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
                  <div className="min-w-0">
                    <p className="text-[10px] font-bold tracking-[0.16em] text-teal-700">
                      AUTOMATIC DOCUMENT ANALYSIS
                    </p>
                    <h3 className="mt-2 break-words text-lg font-bold text-slate-800">
                      {selectedCV.original_filename}
                    </h3>
                    <p className="mt-1 text-xs text-slate-500">
                      Uploaded {formatDate(selectedCV.created_at)}
                    </p>
                  </div>
                  <button
                    onClick={() => void requestImprovements()}
                    disabled={analysing}
                    className="inline-flex shrink-0 items-center justify-center gap-2 rounded-xl bg-violet-600 px-4 py-3 text-xs font-semibold text-white transition hover:bg-violet-500 disabled:opacity-60"
                  >
                    {analysing
                      ? <LoaderCircle size={16} className="animate-spin" />
                      : <Sparkles size={16} />}
                    {analysing ? 'AI is reviewing...' : 'Get AI suggestions'}
                  </button>
                </div>

                <div className="mt-6 grid grid-cols-2 gap-3 sm:grid-cols-3">
                  <div className="rounded-xl bg-teal-50 p-4">
                    <p className="text-xs text-slate-500">Detected skills</p>
                    <p className="mt-2 text-2xl font-bold text-teal-800">
                      {analysis?.skills?.length ?? 0}
                    </p>
                  </div>
                  <div className="rounded-xl bg-violet-50 p-4">
                    <p className="text-xs text-slate-500">Word count</p>
                    <p className="mt-2 text-2xl font-bold text-violet-800">
                      {analysis?.word_count ?? 0}
                    </p>
                  </div>
                  <div className="col-span-2 rounded-xl bg-slate-50 p-4 sm:col-span-1">
                    <p className="text-xs text-slate-500">Document size</p>
                    <p className="mt-2 text-2xl font-bold text-slate-800">
                      {formatFileSize(selectedCV.file_size)}
                    </p>
                  </div>
                </div>

                <div className="mt-6">
                  <h4 className="text-sm font-bold text-slate-800">
                    Contact information
                  </h4>
                  <div className="mt-3 grid gap-3 sm:grid-cols-2">
                    <div className="rounded-xl bg-slate-50 p-3">
                      <p className="text-xs text-slate-500">Email</p>
                      <p className="mt-1 break-all text-sm text-slate-800">
                        {analysis?.contact?.email || 'Not detected'}
                      </p>
                    </div>
                    <div className="rounded-xl bg-slate-50 p-3">
                      <p className="text-xs text-slate-500">Phone</p>
                      <p className="mt-1 text-sm text-slate-800">
                        {analysis?.contact?.phone || 'Not detected'}
                      </p>
                    </div>
                  </div>
                </div>

                <div className="mt-6">
                  <h4 className="text-sm font-bold text-slate-800">
                    Detected skills
                  </h4>
                  {analysis?.skills?.length ? (
                    <div className="mt-3 flex flex-wrap gap-2">
                      {analysis.skills.map((skill) => (
                        <span
                          key={skill}
                          className="rounded-full border border-teal-100 bg-teal-50 px-3 py-1.5 text-xs font-medium text-teal-800"
                        >
                          {skill}
                        </span>
                      ))}
                    </div>
                  ) : (
                    <p className="mt-2 text-sm text-slate-500">
                      No recognised skills were detected in this CV.
                    </p>
                  )}
                </div>

                <div className="mt-6 grid gap-5 md:grid-cols-2">
                  <div>
                    <h4 className="text-sm font-bold text-slate-800">
                      Education
                    </h4>
                    <p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-slate-600">
                      {analysis?.education || 'No education section detected.'}
                    </p>
                  </div>
                  <div>
                    <h4 className="text-sm font-bold text-slate-800">
                      Work experience
                    </h4>
                    <p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-slate-600">
                      {analysis?.experience || 'No experience section detected.'}
                    </p>
                  </div>
                </div>
              </section>

              {improvements && (
                <section className="rounded-2xl border border-violet-200 bg-white p-5 sm:p-6">
                  <div className="flex items-center gap-3">
                    <span className="rounded-xl bg-violet-100 p-2 text-violet-700">
                      <Sparkles size={20} />
                    </span>
                    <div>
                      <h3 className="font-bold text-slate-800">
                        AI CV improvement report
                      </h3>
                      <p className="text-xs text-slate-500">
                        Generated using {improvements.model}
                      </p>
                    </div>
                  </div>

                  {[
                    {
                      title: 'Strengths',
                      items: improvements.analysis.strengths,
                      colour: 'text-emerald-700',
                      background: 'bg-emerald-50',
                    },
                    {
                      title: 'Areas to improve',
                      items: improvements.analysis.weaknesses,
                      colour: 'text-amber-700',
                      background: 'bg-amber-50',
                    },
                    {
                      title: 'Improvement suggestions',
                      items: improvements.analysis.improvement_suggestions,
                      colour: 'text-violet-700',
                      background: 'bg-violet-50',
                    },
                  ].map((group) => (
                    <div key={group.title} className={`mt-5 rounded-xl p-4 ${group.background}`}>
                      <h4 className={`text-sm font-bold ${group.colour}`}>
                        {group.title}
                      </h4>
                      {group.items.length > 0 ? (
                        <ul className="mt-3 space-y-2">
                          {group.items.map((item, index) => (
                            <li key={`${group.title}-${index}`} className="flex gap-2 text-sm leading-6 text-slate-700">
                              <span className="font-bold">•</span>
                              <span>{item}</span>
                            </li>
                          ))}
                        </ul>
                      ) : (
                        <p className="mt-2 text-sm text-slate-600">
                          No items returned.
                        </p>
                      )}
                    </div>
                  ))}
                </section>
              )}

              <section className="rounded-2xl border border-slate-200 bg-white p-5">
                <h4 className="text-sm font-bold text-slate-800">
                  Extracted CV text
                </h4>
                <details className="mt-3">
                  <summary className="cursor-pointer text-xs font-semibold text-teal-700 hover:text-teal-600">
                    Show or hide extracted text
                  </summary>
                  <pre className="mt-4 max-h-96 overflow-auto whitespace-pre-wrap break-words rounded-xl bg-slate-50 p-4 text-xs leading-6 text-slate-600">
                    {selectedCV.extracted_text}
                  </pre>
                </details>
              </section>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
