import { lazy, Suspense, useEffect, useState } from 'react'
import {
  Activity,
  ArrowRight,
  Bell,
  BriefcaseBusiness,
  CalendarDays,
  CircleHelp,
  FileText,
  LayoutDashboard,
  LogOut,
  Menu,
  Moon,
  Sun,
  MessageSquareText,
  Search,
  Settings,
  Sparkles,
  Target,
  TrendingUp,
  Upload,
  X,
  Zap,
} from 'lucide-react'
const AuthScreen = lazy(() => import('./components/AuthScreen'))
const CVWorkspace = lazy(() => import('./components/CVWorkspace'))
const CareerWorkspaces = lazy(() => import('./components/CareerWorkspaces'))
import { getCurrentUser, logoutUser } from './api/auth'
import type { AuthUser } from './api/auth'
import { getDashboardData } from './api/dashboard'
import type { ApplicationRecord, ApplicationStatus, JobRecord, ApplicationSummary, MatchRecord } from './api/dashboard'

const navigation = [
  { label: 'Dashboard', icon: LayoutDashboard },
  { label: 'My CV', icon: FileText },
  { label: 'Find Jobs', icon: Search },
  { label: 'Job Matches', icon: Target },
  { label: 'Applications', icon: BriefcaseBusiness },
  { label: 'AI Career Coach', icon: Sparkles },
]

type Status = ApplicationStatus

function Dashboard({ user, onLogout }: { user: AuthUser; onLogout: () => void }) {
  const [activePage, setActivePage] = useState('Dashboard')
  const [dashboardLoading, setDashboardLoading] = useState(true)
  const [dashboardError, setDashboardError] = useState('')
  const [applicationSummary, setApplicationSummary] = useState<ApplicationSummary>({
    total: 0,
    by_status: {},
  })
  const [dashboardApplications, setDashboardApplications] = useState<ApplicationRecord[]>([])
  const [dashboardJobs, setDashboardJobs] = useState<JobRecord[]>([])
  const [dashboardMatches, setDashboardMatches] = useState<MatchRecord[]>([])
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [notificationsOpen, setNotificationsOpen] = useState(false)
  const [darkMode, setDarkMode] = useState(() => {
    return localStorage.getItem('careerpilot-theme') === 'dark'
  })

  function navigate(page: string) {
    setActivePage(page)
    setSidebarOpen(false)
  }
  useEffect(() => {
    let active = true

    async function loadDashboard() {
      try {
        setDashboardLoading(true)
        setDashboardError('')

        const data = await getDashboardData()

        if (!active) return

        setApplicationSummary(data.summary)
        setDashboardApplications(data.applications)
        setDashboardJobs(data.jobs)
        setDashboardMatches(data.matches)
      } catch (error) {
        if (!active) return

        console.error('Dashboard data loading failed:', error)
        setDashboardError(
          'We could not load your dashboard data. Please check your connection and try again.',
        )
      } finally {
        if (active) setDashboardLoading(false)
      }
    }

    loadDashboard()

    return () => {
      active = false
    }
  }, [])

  const metrics = [
    {
      title: 'Applications',
      value: String(applicationSummary.total),
      detail: 'Your recorded applications',
      icon: BriefcaseBusiness,
      colour: 'text-violet-700',
      background: 'bg-violet-50',
    },
    {
      title: 'Interviews',
      value: String(applicationSummary.by_status.Interview || 0),
      detail: 'Applications at interview stage',
      icon: CalendarDays,
      colour: 'text-teal-700',
      background: 'bg-teal-50',
    },
    {
      title: 'Job Matches',
      value: String(dashboardMatches.length),
      detail: 'Your analysed job matches',
      icon: Target,
      colour: 'text-emerald-700',
      background: 'bg-emerald-50',
    },
    {
      title: 'Profile Strength',
      value: '—',
      detail: 'Profile scoring not available yet',
      icon: TrendingUp,
      colour: 'text-orange-700',
      background: 'bg-orange-50',
    },
  ]

  const pipelineItems = [
    { label: 'Saved', colour: 'bg-slate-400' },
    { label: 'Applied', colour: 'bg-violet-400' },
    { label: 'Interview', colour: 'bg-sky-400' },
    { label: 'Assessment', colour: 'bg-amber-400' },
    { label: 'Offer', colour: 'bg-emerald-400' },
    { label: 'Rejected', colour: 'bg-rose-400' },
    { label: 'Withdrawn', colour: 'bg-slate-500' },
  ].map((item) => {
    const value = applicationSummary.by_status[item.label] || 0
    const percent = applicationSummary.total > 0
      ? (value / applicationSummary.total) * 100
      : 0

    return { ...item, value, percent }
  })

  function getJobForApplication(application: ApplicationRecord) {
    return dashboardJobs.find((job) => job.id === application.job_id)
  }

  function formatApplicationDate(application: ApplicationRecord) {
    const dateValue = application.applied_at || application.created_at
    const date = new Date(dateValue)

    if (Number.isNaN(date.getTime())) return 'Date unavailable'

    return new Intl.DateTimeFormat('en-ZA', {
      day: '2-digit',
      month: 'short',
      year: 'numeric',
    }).format(date)
  }

  return (
    <div className={`app-shell min-h-screen text-slate-800 ${darkMode ? "dark" : ""}`}>
      {sidebarOpen && (
        <button
          aria-label="Close navigation"
          onClick={() => setSidebarOpen(false)}
          className="fixed inset-0 z-40 bg-black/60 lg:hidden"
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-50 flex h-dvh max-h-screen w-[258px] flex-col overflow-hidden border-r border-white/10 bg-[#123B40] transition-transform duration-300 ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        }`}
      >
        <div className="flex h-[82px] items-center justify-between border-b border-slate-200 px-6">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-violet-500 to-purple-500 shadow-lg shadow-violet-900/30">
              <Sparkles size={21} className="text-white" />
            </div>
            <div>
              <h1 className="text-[17px] font-bold tracking-tight text-white">
                CareerPilot<span className="text-violet-600"> AI</span>
              </h1>
              <p className="text-[10px] tracking-[0.17em] text-slate-500">
                YOUR CAREER COMPANION
              </p>
            </div>
          </div>
          <button
            onClick={() => setSidebarOpen(false)}
            className="rounded-lg p-2 text-slate-500 hover:bg-violet-50 lg:hidden"
            aria-label="Close sidebar"
          >
            <X size={19} />
          </button>
        </div>

        <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain px-4 pt-7 pb-4">
          <p className="mb-3 px-3 text-[10px] font-bold tracking-[0.16em] text-slate-500">
            WORKSPACE
          </p>
          <nav className="space-y-1">
            {navigation.map((item) => {
              const Icon = item.icon
              const active = activePage === item.label

              return (
                <button
                  key={item.label}
                  onClick={() => navigate(item.label)}
                  className={`group flex w-full items-center gap-3 rounded-xl px-3 py-3 text-left text-[13px] font-medium transition ${
                    active
                      ? 'bg-teal-100 text-teal-900 shadow-sm'
                      : 'text-slate-300 hover:bg-white/10 hover:text-white'
                  }`}
                >
                  <Icon size={18} className={active ? 'text-violet-600' : 'text-slate-500 group-hover:text-slate-600'} />
                  {item.label}
                  {item.label === 'AI Career Coach' && (
                    <span className="ml-auto rounded-md bg-violet-100 px-2 py-0.5 text-[9px] font-bold text-violet-700">
                      AI
                    </span>
                  )}
                </button>
              )
            })}
          </nav>
        </div>

        <div className="max-h-[48%] shrink-0 overflow-y-auto overscroll-contain border-t border-white/10 px-4 pt-3 pb-4">
          <div className="mb-4 overflow-hidden rounded-2xl border border-violet-200 bg-gradient-to-br from-violet-600/15 to-indigo-600/5 p-4">
            <div className="mb-3 flex items-center gap-2">
              <div className="rounded-lg bg-violet-100 p-2 text-violet-700">
                <Zap size={16} />
              </div>
              <span className="text-xs font-semibold text-white">Career growth</span>
            </div>
            <p className="text-xs leading-5 text-slate-500">
              Keep your profile updated to improve your job matches.
            </p>
            <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-white/10">
              <div className="h-full w-[82%] rounded-full bg-gradient-to-r from-violet-500 to-teal-400" />
            </div>
            <p className="mt-2 text-[10px] text-slate-500">82% profile strength</p>
          </div>

          <button
            onClick={() => navigate('Settings')}
            className="flex w-full items-center gap-3 rounded-xl px-3 py-3 text-sm text-slate-300 hover:bg-white/10 hover:text-white"
          >
            <Settings size={18} /> Settings
          </button>
          <button
            onClick={() => navigate('Help & Support')}
            className="flex w-full items-center gap-3 rounded-xl px-3 py-3 text-sm text-slate-300 hover:bg-white/10 hover:text-white"
          >
            <CircleHelp size={18} /> Help & Support
          </button>

          <div className="mt-4 border-t border-white/10 pt-5">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-full bg-gradient-to-br from-violet-500 to-purple-500 text-sm font-bold text-white">
                VM
              </div>
              <div className="min-w-0 flex-1">
                <p className="truncate text-xs font-semibold text-white">{user.full_name || user.email}</p>
                <p className="truncate text-[10px] text-slate-400">{user.email}</p>
              </div>
            </div>

            <button
              type="button"
              onClick={onLogout}
              className="mt-4 flex w-full items-center justify-center gap-2 rounded-xl border border-white/15 px-4 py-3 text-sm font-semibold text-slate-200 transition hover:border-red-400/40 hover:bg-red-500/10 hover:text-red-300"
            >
              <LogOut size={17} />
              Sign out
            </button>
          </div>
        </div>
      </aside>

      <main className="min-h-screen lg:ml-[258px]">
        <header className="sticky top-0 z-30 flex h-[82px] items-center justify-between border-b border-slate-200 bg-white/95 px-5 backdrop-blur-xl sm:px-8">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setSidebarOpen(true)}
              className="rounded-lg p-2 text-slate-600 hover:bg-violet-50 lg:hidden"
              aria-label="Open navigation"
            >
              <Menu size={21} />
            </button>
            <div>
              <p className="text-[11px] text-slate-500">Workspace / {activePage}</p>
              <h2 className="mt-0.5 text-sm font-semibold text-white">{activePage}</h2>
            </div>
          </div>

          <div className="flex items-center gap-3 sm:gap-5">
            <div className="hidden items-center gap-2 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs text-slate-500 md:flex">
              <Search size={15} />
              <span>Search anything...</span>
              <span className="ml-5 rounded border border-slate-200 px-1.5 py-0.5 text-[9px]">Ctrl K</span>
            </div>

            <button
              type="button"
              onClick={() => setDarkMode((current) => {
                const next = !current
                localStorage.setItem('careerpilot-theme', next ? 'dark' : 'light')
                return next
              })}
              className="rounded-xl border border-slate-200 p-2.5 text-slate-600 transition hover:bg-teal-50 hover:text-teal-800"
              aria-label={darkMode ? 'Switch to light mode' : 'Switch to dark mode'}
              title={darkMode ? 'Switch to light mode' : 'Switch to dark mode'}
            >
              {darkMode ? <Sun size={18} /> : <Moon size={18} />}
            </button>

            <div className="relative">
              <button
                onClick={() => setNotificationsOpen(!notificationsOpen)}
                className="relative rounded-xl border border-slate-200 p-2.5 text-slate-300 hover:bg-white/10 hover:text-white"
                aria-label="Notifications"
              >
                <Bell size={18} />
                <span className="absolute right-2 top-2 h-1.5 w-1.5 rounded-full bg-violet-400 ring-2 ring-[#0b1020]" />
              </button>
              {notificationsOpen && (
                <div className="absolute right-0 top-14 w-64 rounded-xl border border-slate-200 bg-white p-4 shadow-2xl">
                  <p className="text-sm font-semibold text-white">Notifications</p>
                  <p className="mt-2 text-xs leading-5 text-slate-500">
                    Your notification centre will show application updates and career reminders here.
                  </p>
                </div>
              )}
            </div>

            <div className="hidden h-8 w-px bg-white/10 sm:block" />
            <div className="hidden text-right sm:block">
              <p className="text-xs font-semibold text-white">{user.full_name || user.email}</p>
              <p className="text-[10px] text-slate-500">Free workspace</p>
            </div>
            <div className="flex h-9 w-9 items-center justify-center rounded-full border border-violet-200 bg-violet-100 text-xs font-bold text-violet-700">
              VM
            </div>
          </div>
        </header>

        <div className="mx-auto max-w-[1500px] px-5 py-8 sm:px-8 lg:px-10">
          {activePage === 'Dashboard' ? (
            <>
              <div className="mb-8 flex flex-col justify-between gap-5 sm:flex-row sm:items-end">
                <div>
                  <div className="mb-3 inline-flex items-center gap-2 rounded-full border border-violet-200 bg-violet-50 px-3 py-1.5 text-[10px] font-semibold tracking-wide text-violet-700">
                    <Sparkles size={12} /> YOUR CAREER COMMAND CENTRE
                  </div>
                  <h2 className="text-2xl font-bold tracking-tight text-white sm:text-[30px]">
                    Welcome back<span className="text-violet-600">!</span>
                  </h2>
                  <p className="mt-2 text-sm text-slate-500">
                    Here's an overview of your career journey.
                  </p>
                </div>
                <button
                  onClick={() => navigate('AI Career Coach')}
                  className="inline-flex items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-teal-600 to-emerald-500 px-5 py-3 text-xs font-semibold text-white shadow-lg shadow-violet-950/30 transition hover:-translate-y-0.5 hover:shadow-violet-900/40"
                >
                  <Sparkles size={16} /> Explore AI Career Coach <ArrowRight size={15} />
                </button>
              </div>

                            {dashboardError && (
                <div role="alert" className="mb-5 flex items-center justify-between gap-3 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-[11px] text-rose-700">
                  <span>{dashboardError}</span>
                  <button
                    onClick={() => window.location.reload()}
                    className="shrink-0 font-semibold underline"
                  >
                    Retry
                  </button>
                </div>
              )}

              {dashboardLoading && (
                <p role="status" className="mb-5 text-xs text-slate-500">
                  Loading your career dashboard...
                </p>
              )}

              <section className="dashboard-grid gap-4">
                {metrics.map((metric) => {
                  const Icon = metric.icon
                  return (
                    <div
                      key={metric.title}
                      className="rounded-2xl border border-slate-200 bg-white p-5 transition hover:border-violet-200 hover:bg-violet-50"
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-medium text-slate-500">{metric.title}</span>
                        <div className={`rounded-xl p-2.5 ${metric.background} ${metric.colour}`}>
                          <Icon size={18} />
                        </div>
                      </div>
                      <div className="mt-5 flex items-end justify-between gap-2">
                        <span className="text-3xl font-bold tracking-tight text-slate-800">{metric.value}</span>
                                                <span className="mb-1 rounded-lg bg-teal-50 px-2 py-1 text-[10px] font-semibold text-teal-700">
                          Live data
                        </span>
                      </div>
                      <p className="mt-2 text-[10px] text-slate-500">{metric.detail}</p>
                    </div>
                  )
                })}
              </section>

                            <section className="mt-6 grid grid-cols-1 gap-5 xl:grid-cols-[1.65fr_1fr]">
                <div className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6">
                  <div className="flex items-center justify-between gap-3">
                    <div>
                      <h3 className="text-sm font-semibold text-slate-800">Application activity</h3>
                      <p className="mt-1 text-[11px] text-slate-500">Your current account activity</p>
                    </div>
                    <Activity size={18} className="text-teal-600" />
                  </div>

                  <div className="mt-7 flex min-h-[235px] flex-col items-center justify-center rounded-xl border border-dashed border-slate-200 bg-slate-50 px-5 text-center">
                    <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-teal-50 text-teal-700">
                      <BriefcaseBusiness size={22} />
                    </div>
                    <p className="mt-4 text-3xl font-bold text-slate-800">
                      {applicationSummary.total}
                    </p>
                    <p className="mt-1 text-xs font-medium text-slate-600">
                      Total recorded applications
                    </p>
                    <p className="mt-2 max-w-sm text-[11px] leading-5 text-slate-500">
                      Your application total updates from your account. Historical activity charts can be added when dated activity tracking is available.
                    </p>
                  </div>
                </div>

                <div className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="text-sm font-semibold text-slate-800">Career snapshot</h3>
                      <p className="mt-1 text-[11px] text-slate-500">Your application pipeline</p>
                    </div>
                    <Activity size={18} className="text-teal-600" />
                  </div>

                  <div className="mt-7 space-y-6">
                    {pipelineItems.map((item) => (
                      <div key={item.label}>
                        <div className="mb-2 flex items-center justify-between text-xs">
                          <span className="text-slate-600">{item.label}</span>
                          <span className="font-semibold text-slate-800">{item.value}</span>
                        </div>
                        <div className="h-2 overflow-hidden rounded-full bg-slate-100">
                          <div
                            className={`h-full rounded-full ${item.colour}`}
                            style={{ width: `${item.percent}%` }}
                          />
                        </div>
                      </div>
                    ))}
                    {applicationSummary.total === 0 && (
                      <p className="text-xs leading-5 text-slate-500">
                        Your application statuses will appear here when you add applications.
                      </p>
                    )}
                  </div>

                  <button
                    onClick={() => navigate('Applications')}
                    className="mt-8 flex w-full items-center justify-center gap-2 rounded-xl border border-slate-200 py-3 text-xs font-semibold text-slate-600 transition hover:border-teal-400 hover:bg-teal-50 hover:text-teal-800"
                  >
                    View applications <ArrowRight size={14} />
                  </button>
                </div>
              </section>
<section className="mt-6 grid grid-cols-1 gap-5 xl:grid-cols-[1.65fr_1fr]">
                <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white">
                  <div className="flex items-center justify-between border-b border-slate-200 px-5 py-5 sm:px-6">
                    <div>
                      <h3 className="text-sm font-semibold text-white">Recent applications</h3>
                      <p className="mt-1 text-[11px] text-slate-500">Keep track of your opportunities</p>
                    </div>
                    <button onClick={() => navigate('Applications')} className="inline-flex items-center gap-1 text-[11px] font-semibold text-violet-700 hover:text-violet-700">
                      View all <ArrowRight size={13} />
                    </button>
                  </div>

                  <div className="overflow-x-auto">
                    <table className="w-full min-w-[520px] text-left">
                      <thead>
                        <tr className="border-b border-slate-100 text-[10px] font-medium text-slate-500">
                          <th className="px-6 py-3">COMPANY / ROLE</th>
                          <th className="px-4 py-3">DATE</th>
                          <th className="px-6 py-3">STATUS</th>
                        </tr>
                      </thead>
                      <tbody>
                                                {dashboardApplications.slice(0, 5).map((application) => {
                          const job = getJobForApplication(application)
                          const company = job?.company || 'Job details unavailable'
                          const role = job?.title || 'Linked job'
                          const initials = company.slice(0, 1).toUpperCase()

                          return (
                            <tr key={application.id} className="border-b border-white/[0.04] last:border-0 hover:bg-white/[0.02]">
                              <td className="px-6 py-4">
                                <div className="flex items-center gap-3">
                                  <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-teal-50 text-xs font-bold text-teal-700">
                                    {initials}
                                  </div>
                                  <div>
                                    <p className="text-xs font-semibold text-slate-800">{company}</p>
                                    <p className="mt-1 text-[10px] text-slate-500">{role}</p>
                                  </div>
                                </div>
                              </td>
                              <td className="px-4 py-4 text-[10px] text-slate-500">
                                {formatApplicationDate(application)}
                              </td>
                              <td className="px-6 py-4">
                                <StatusBadge status={application.status} />
                              </td>
                            </tr>
                          )
                        })}
                      </tbody>
                    </table>
                  </div>

                  {!dashboardLoading && dashboardApplications.length === 0 && (
                    <p className="px-6 py-8 text-center text-xs text-slate-500">
                      No applications yet. Your saved and submitted applications will appear here.
                    </p>
                  )}
                </div>

                <div className="rounded-2xl border border-violet-200 bg-gradient-to-br from-[#f3edff] via-white to-[#effaf6] p-5 sm:p-6">
                  <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-violet-100 text-violet-700">
                    <Sparkles size={20} />
                  </div>
                  <p className="mt-5 text-[10px] font-bold tracking-[0.16em] text-violet-700">YOUR AI CAREER ASSISTANT</p>
                  <h3 className="mt-2 text-lg font-bold leading-7 text-white">Make your next career move with confidence.</h3>
                  <p className="mt-3 text-xs leading-6 text-slate-500">
                    Get help improving your CV, preparing for interviews and identifying your next opportunity.
                  </p>
                  <button
                    onClick={() => navigate('AI Career Coach')}
                    className="mt-6 inline-flex items-center gap-2 rounded-xl bg-teal-700 px-4 py-3 text-xs font-semibold text-white transition hover:bg-teal-600"
                  >
                    Meet your AI coach <ArrowRight size={14} />
                  </button>
                </div>
              </section>

              <section className="mt-6">
                <h3 className="mb-4 text-sm font-semibold text-white">Quick actions</h3>
                <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
                  <QuickAction icon={Upload} title="Upload your CV" description="Add or update your CV" onClick={() => navigate('My CV')} />
                  <QuickAction icon={Search} title="Explore jobs" description="Discover new opportunities" onClick={() => navigate('Find Jobs')} />
                  <QuickAction icon={MessageSquareText} title="Prepare for interviews" description="Practise with your AI coach" onClick={() => navigate('AI Career Coach')} />
                </div>
              </section>
            </>
          ) : activePage === 'My CV' ? (
            <Suspense fallback={<div className="p-8 text-center text-sm text-slate-500">Loading CV workspace...</div>}>
              <CVWorkspace />
            </Suspense>
          ) : activePage === 'Find Jobs' || activePage === 'Job Matches' || activePage === 'Applications' || activePage === 'AI Career Coach' ? (
            <Suspense fallback={<div className="p-8 text-center text-sm text-slate-500">Loading workspace...</div>}>
              <CareerWorkspaces activePage={activePage} />
            </Suspense>
          ) : (
            <section className="flex min-h-[65vh] flex-col items-center justify-center text-center">
              <div className="flex h-16 w-16 items-center justify-center rounded-2xl border border-violet-200 bg-violet-50 text-violet-700">
                {activePage === 'My CV' && <FileText size={28} />}
                {activePage === 'Find Jobs' && <Search size={28} />}
                {activePage === 'Job Matches' && <Target size={28} />}
                {activePage === 'Applications' && <BriefcaseBusiness size={28} />}
                {activePage === 'AI Career Coach' && <Sparkles size={28} />}
                {!navigation.some((item) => item.label === activePage) && <Settings size={28} />}
              </div>
              <p className="mt-6 text-[10px] font-bold tracking-[0.18em] text-violet-700">CAREERPILOT AI WORKSPACE</p>
              <h2 className="mt-3 text-2xl font-bold text-white">{activePage}</h2>
              <p className="mt-3 max-w-md text-sm leading-6 text-slate-500">
                This workspace is part of the CareerPilot AI frontend. We'll build and connect this feature to your backend in the upcoming implementation stages.
              </p>
              <button onClick={() => navigate('Dashboard')} className="mt-6 inline-flex items-center gap-2 rounded-xl bg-violet-600 px-5 py-3 text-xs font-semibold text-white hover:bg-violet-500">
                <LayoutDashboard size={15} /> Return to dashboard
              </button>
            </section>
          )}

          <footer className="mt-10 flex flex-col justify-between gap-2 border-t border-slate-200 py-6 text-[10px] text-slate-600 sm:flex-row">
            <p>© 2026 CareerPilot AI. Built to move your career forward.</p>
            <p className="flex items-center gap-1">Powered by <Sparkles size={11} className="text-violet-600" /> local AI technology</p>
          </footer>
        </div>
      </main>
    </div>
  )
}

function StatusBadge({ status }: { status: Status }) {
  const styles: Record<Status, string> = {
    Interview: 'bg-sky-400/10 text-teal-700 border-sky-400/15',
    Applied: 'bg-violet-400/10 text-violet-700 border-violet-200',
    Assessment: 'bg-amber-400/10 text-orange-700 border-amber-400/15',
    Saved: 'bg-slate-100 text-slate-600 border-slate-400/15',
    Offer: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    Rejected: 'bg-rose-50 text-rose-700 border-rose-200',
    Withdrawn: 'bg-slate-100 text-slate-500 border-slate-200',
  }

  return (
    <span className={`inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1.5 text-[10px] font-semibold ${styles[status]}`}>
      <span className="h-1.5 w-1.5 rounded-full bg-current" />
      {status}
    </span>
  )
}

function QuickAction({
  icon: Icon,
  title,
  description,
  onClick,
}: {
  icon: typeof Upload
  title: string
  description: string
  onClick: () => void
}) {
  return (
    <button
      onClick={onClick}
      className="group flex items-center gap-4 rounded-2xl border border-slate-200 bg-white p-4 text-left transition hover:-translate-y-0.5 hover:border-violet-400/25 hover:bg-[#151f35]"
    >
      <div className="rounded-xl bg-violet-50 p-3 text-violet-700 transition group-hover:bg-violet-100">
        <Icon size={19} />
      </div>
      <div className="min-w-0 flex-1">
        <p className="text-xs font-semibold text-white">{title}</p>
        <p className="mt-1 text-[10px] text-slate-500">{description}</p>
      </div>
      <ArrowRight size={15} className="text-slate-600 transition group-hover:translate-x-1 group-hover:text-violet-700" />
    </button>
  )
}

function App() {
  const [user, setUser] = useState<AuthUser | null>(null)
  const [checkingSession, setCheckingSession] = useState(true)

  useEffect(() => {
    let active = true

    async function restoreSession() {
      if (!localStorage.getItem('careerpilot_access_token')) {
        if (active) setCheckingSession(false)
        return
      }

      try {
        const currentUser = await getCurrentUser()
        if (active) setUser(currentUser)
      } catch {
        logoutUser()
      } finally {
        if (active) setCheckingSession(false)
      }
    }

    void restoreSession()
    return () => { active = false }
  }, [])

  function handleLogout() {
    logoutUser()
    setUser(null)
  }

  if (checkingSession) {
    return <div className="flex min-h-screen items-center justify-center bg-[#edf4f3] text-sm font-medium text-teal-800">Loading your CareerPilot workspace...</div>
  }

  if (!user) {
    return (
      <Suspense fallback={<div className="flex min-h-screen items-center justify-center bg-[#edf4f3] text-sm font-medium text-teal-800">Loading sign-in screen...</div>}>
        <AuthScreen onAuthenticated={setUser} />
      </Suspense>
    )
  }

  return <Dashboard user={user} onLogout={handleLogout} />
}

export default App
