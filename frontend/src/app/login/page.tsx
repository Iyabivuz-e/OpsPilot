
"use client"

import { useState, type FormEvent } from "react"
import { useRouter } from "next/navigation"
import Link from "next/link"
import axios from "axios"
import { ArrowRight, LoaderCircle, Sparkles } from "lucide-react"

import { api } from "@/lib/api/client"
import { Brand } from "@/components/brand"

type ApiError = {
  error?: {
    code?: string
    message?: string
  }
}

export default function LoginPage() {
  const [email, setEmail] = useState("")
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const router = useRouter()

  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault()

    setError(null)
    setIsLoading(true)

    try {
      const response = await api.post<{ access_token: string }>(
        "/api/v1/auth/login",
        { email }
      )

      if (!response.data.access_token) {
        throw new Error("No access token was returned.")
      }

      window.sessionStorage.setItem(
        "opspilot_access_token",
        response.data.access_token
      )

      router.replace("/dashboard")
    } catch (err) {
      if (axios.isAxiosError<ApiError>(err)) {
        setError(
          err.response?.data?.error?.message ??
          "Unable to sign in. Please try again."
        )
      } else {
        setError(
          err instanceof Error
            ? err.message
            : "Something went wrong. Please try again."
        )
      }
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <main className="relative flex min-h-screen items-center justify-center overflow-hidden bg-background px-5 py-12">

      {/* Background glow */}
      <div className="pointer-events-none absolute -top-40 left-1/2 h-[450px] w-[650px] -translate-x-1/2 rounded-full bg-primary/10 blur-[120px]" />

      <div className="relative z-10 w-full max-w-[420px]">

        {/* Brand */}
        <div className="mb-12 flex justify-center">
          <Brand />
        </div>

        {/* Login content */}
        <div className="rounded-2xl border border-border/80 bg-card p-7 shadow-xl shadow-foreground/5 sm:p-9">

          <div className="mb-8">
            <h1 className="text-2xl font-semibold tracking-tight text-card-foreground">
              Welcome back.
            </h1>
          </div>

          <form onSubmit={handleSubmit} className="space-y-5">

            <div className="space-y-2">

              <input
                id="email"
                name="email"
                type="email"
                autoComplete="email"
                autoFocus
                required
                placeholder="you@company.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                disabled={isLoading}
                className="h-12 w-full rounded-xl border border-input bg-background px-4 text-sm text-foreground outline-none transition-all placeholder:text-muted-foreground/60 focus:border-primary focus:ring-4 focus:ring-primary/10 disabled:cursor-not-allowed disabled:opacity-60"
              />
            </div>

            {error && (
              <div
                role="alert"
                className="rounded-lg border border-destructive/20 bg-destructive/5 px-4 py-3 text-sm text-destructive"
              >
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={isLoading || !email.trim()}
              className="group flex h-12 w-full items-center justify-center gap-2 rounded-xl bg-primary text-sm font-medium text-primary-foreground shadow-md shadow-primary/15 transition-all hover:-translate-y-0.5 hover:shadow-lg hover:shadow-primary/20 disabled:cursor-not-allowed disabled:opacity-60 disabled:hover:translate-y-0"
            >
              {isLoading ? (
                <>
                  <LoaderCircle size={17} className="animate-spin" />
                  Signing in...
                </>
              ) : (
                <>
                  Continue
                  <ArrowRight
                    size={17}
                    className="transition-transform group-hover:translate-x-1"
                  />
                </>
              )}
            </button>
          </form>

          <div className="mt-7 border-t border-border pt-6">
            <p className="text-center text-xs leading-5 text-muted-foreground">
              By continuing, you are accessing your
              company's OpsPilot workspace.
            </p>
          </div>
        </div>

        {/* Back to homepage */}
        <div className="mt-7 text-center">
          <Link
            href="/"
            className="text-sm text-muted-foreground transition-colors hover:text-primary"
          >
            ← Back to homepage
          </Link>
        </div>

        <p className="mt-10 text-center text-xs text-muted-foreground/70">
          © {new Date().getFullYear()} OpsPilot
        </p>
      </div>
    </main>
  )
}
