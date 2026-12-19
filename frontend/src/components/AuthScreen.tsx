import { useState, type FormEvent } from 'react'
import { ArrowRight, BriefcaseBusiness, Eye, EyeOff, Sparkles } from 'lucide-react'
import { getCurrentUser, loginUser, logoutUser, registerUser } from '../api/auth'
import type { AuthUser } from '../api/auth'

interface Props {
  onAuthenticated: (user: AuthUser) => void
}

export default function AuthScreen({ onAuthenticated }: Props) {
  const [registering, setRegistering] = useState(false)
  const [showPassword, setShowPassword] = useState(false)
  const [fullName, setFullName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')
    setBusy(true)

    let registrationCompleted = false

    try {
      if (registering) {
        await registerUser(fullName, email, password)
        registrationCompleted = true
      }

      await loginUser(email, password)
      const user = await getCurrentUser()
      onAuthenticated(user)
    } catch (err: unknown) {
      logoutUser()

      const apiError = err as {
        code?: string
        response?: {
          status?: number
          data?: { detail?: unknown }
        }
      }

      const status = apiError.response?.status
      const detail = apiError.response?.data?.detail

      let message = 'Something went wrong. Please try again.'

      if (!apiError.response) {
        if (apiError.code === 'ECONNABORTED') {
          message = 'The request timed out. Please check your connection and try again.'
        } else {
          message = 'CareerPilot AI could not connect to the server. Please check that the service is available and try again.'
        }
      } else if (status === 401) {
        message = 'The email address or password is incorrect. Please check your details and try again.'
      } else if (status === 409) {
        message = 'An account with this email address already exists. Please sign in instead.'
        setRegistering(false)
      } else if (status === 422) {
        if (typeof detail === 'string') {
          message = detail
        } else if (Array.isArray(detail)) {
          message = detail
            .map((item: unknown) => {
              const entry = item as { msg?: string }
              return entry.msg || 'Please check the information entered.'
            })
            .join(' ')
        } else {
          message = 'Some of the information entered is invalid. Please check the form and try again.'
        }
      } else if (status && status >= 500) {
        message = 'CareerPilot AI encountered a server problem. Please try again shortly.'
      } else if (registrationCompleted) {
        message = 'Your account was created successfully, but automatic sign-in could not be completed. Please sign in using your new account.'
        setRegistering(false)
      } else if (typeof detail === 'string') {
        message = detail
      }

      setError(message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-[#edf4f3] px-5 py-10">
      <div className="grid w-full max-w-5xl overflow-hidden rounded-3xl bg-white shadow-xl shadow-teal-950/10 lg:grid-cols-2">
        <section className="flex flex-col justify-between bg-[#123b40] p-8 text-white sm:p-12">
          <div>
            <div className="flex items-center gap-3">
              <div className="rounded-xl bg-teal-400/20 p-3">
                <BriefcaseBusiness size={25} />
              </div>
              <span className="text-xl font-bold">CareerPilot AI</span>
            </div>
            <div className="mt-20">
              <span className="inline-flex items-center gap-2 rounded-full bg-white/10 px-4 py-2 text-xs font-semibold text-teal-100">
                <Sparkles size={15} /> Your career journey starts here
              </span>
              <h1 className="mt-7 text-4xl font-bold leading-tight sm:text-5xl">
                Make your next career move with confidence.
              </h1>
              <p className="mt-6 max-w-md text-sm leading-7 text-teal-100/80">
                Organise your CV, discover opportunities, understand your skills gaps and prepare for your next interview.
              </p>
            </div>
          </div>
          <p className="mt-16 text-xs text-teal-100/60">
            CareerPilot AI · Your personal career workspace
          </p>
        </section>

        <section className="p-8 sm:p-12">
          <div className="mx-auto max-w-md">
            <p className="text-xs font-bold tracking-widest text-teal-700">
              CAREERPILOT AI WORKSPACE
            </p>
            <h2 className="mt-4 text-3xl font-bold text-slate-800">
              {registering ? 'Create your account' : 'Welcome back'}
            </h2>
            <p className="mt-3 text-sm text-slate-500">
              {registering ? 'Create an account to get started.' : 'Sign in to continue your career journey.'}
            </p>

            <form onSubmit={handleSubmit} className="mt-8 space-y-5">
              {registering && (
                <div>
                  <label htmlFor="fullName" className="mb-2 block text-sm font-semibold text-slate-700">Full name</label>
                  <input
                    id="fullName"
                    value={fullName}
                    onChange={(event) => setFullName(event.target.value)}
                    required
                    maxLength={150}
                    autoComplete="name"
                    placeholder="Your full name"
                    className="w-full rounded-xl border border-slate-200 px-4 py-3 text-sm text-slate-800 outline-none focus:border-teal-600 focus:ring-4 focus:ring-teal-100"
                  />
                </div>
              )}

              <div>
                <label htmlFor="email" className="mb-2 block text-sm font-semibold text-slate-700">Email address</label>
                <input
                  id="email"
                  type="email"
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                  required
                  autoComplete="email"
                  placeholder="you@example.com"
                  className="w-full rounded-xl border border-slate-200 px-4 py-3 text-sm text-slate-800 outline-none focus:border-teal-600 focus:ring-4 focus:ring-teal-100"
                />
              </div>

              <div>
                <label htmlFor="password" className="mb-2 block text-sm font-semibold text-slate-700">Password</label>
                <div className="relative">
                  <input
                    id="password"
                    type={showPassword ? 'text' : 'password'}
                    value={password}
                    onChange={(event) => setPassword(event.target.value)}
                    required
                    minLength={8}
                    maxLength={128}
                    autoComplete={registering ? 'new-password' : 'current-password'}
                    placeholder="At least 8 characters"
                    className="w-full rounded-xl border border-slate-200 px-4 py-3 pr-12 text-sm text-slate-800 outline-none focus:border-teal-600 focus:ring-4 focus:ring-teal-100"
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    aria-label={showPassword ? 'Hide password' : 'Show password'}
                    className="absolute right-4 top-1/2 -translate-y-1/2 text-slate-500"
                  >
                    {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                  </button>
                </div>
              </div>

              {error && (
                <div role="alert" className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
                  {error}
                </div>
              )}

              <button
                type="submit"
                disabled={busy}
                className="flex w-full items-center justify-center gap-2 rounded-xl bg-teal-700 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-teal-800 disabled:opacity-60"
              >
                {busy ? 'Please wait...' : registering ? 'Create account' : 'Sign in'}
                {!busy && <ArrowRight size={17} />}
              </button>
            </form>

            <p className="mt-7 text-center text-sm text-slate-500">
              {registering ? 'Already have an account?' : "Don't have an account?"}{' '}
              <button
                type="button"
                onClick={() => {
                  setRegistering(!registering)
                  setError('')
                }}
                className="font-semibold text-teal-700 hover:text-teal-900"
              >
                {registering ? 'Sign in' : 'Create account'}
              </button>
            </p>
          </div>
        </section>
      </div>
    </div>
  )
}