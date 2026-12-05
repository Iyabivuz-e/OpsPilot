
import Link from "next/link"
import {
  ArrowRight,
  Sparkles,
  BookOpen,
  ShieldCheck,
  Workflow,
} from "lucide-react"
import { Brand } from "@/components/brand"

export default function Home() {
  return (
    <main className="relative min-h-screen overflow-hidden bg-background">
      {/* Background atmosphere */}
      <div className="pointer-events-none absolute -top-40 left-1/2 h-[500px] w-[700px] -translate-x-1/2 rounded-full bg-primary/10 blur-[120px]" />

      {/* Navigation */}
      <nav className="relative z-10 mx-auto flex h-20 max-w-7xl items-center justify-between px-6 lg:px-10">
        <Brand />

        <Link
          href="/login"
          className="group inline-flex items-center gap-2 rounded-full bg-foreground px-5 py-2.5 text-sm font-medium text-background transition-all hover:opacity-80"
        >
          Log in
          <ArrowRight
            size={15}
            className="transition-transform group-hover:translate-x-0.5"
          />
        </Link>
      </nav>

      {/* Hero */}
      <section className="relative z-10 mx-auto flex min-h-[calc(100vh-80px)] max-w-7xl flex-col items-center justify-center px-6 pb-24 pt-16 text-center">


        <h1 className="max-w-4xl text-5xl font-semibold leading-[1.08] tracking-[-0.055em] sm:text-6xl lg:text-7xl">
          Your operations,
          <br />
          <span className="text-primary">
            under control.
          </span>
        </h1>

        <p className="mt-7 max-w-xl text-base leading-7 text-muted-foreground sm:text-lg">
          One intelligent workspace for your business operations.
          Find answers, understand processes, and bring your
          everyday work together.
        </p>

        <div className="mt-10 flex flex-col items-center gap-4 sm:flex-row">
          <Link
            href="/login"
            className="group inline-flex h-12 items-center justify-center gap-2 rounded-full bg-primary px-7 text-sm font-medium text-primary-foreground shadow-lg shadow-primary/20 transition-all hover:-translate-y-0.5 hover:shadow-xl"
          >
            Get started
            <ArrowRight
              size={17}
              className="transition-transform group-hover:translate-x-1"
            />
          </Link>

          <span className="text-sm text-muted-foreground">
            Your operations, one workspace.
          </span>
        </div>

        {/* Product preview */}
        <div className="mt-20 w-full max-w-3xl">
          <div className="rounded-2xl border border-border/80 bg-card p-3 text-left shadow-2xl shadow-foreground/5 sm:p-5">

            <div className="flex items-center justify-between border-b border-border/70 pb-4">
              <div className="flex items-center gap-2.5">
                {/* <div className="flex size-9 items-center justify-center rounded-xl bg-primary/10 text-primary">
                  <Sparkles size={17} />
                </div> */}

                <div>
                  <p className="text-sm font-semibold text-card-foreground">
                    OpsPilot Assistant
                  </p>
                  <p className="text-xs text-muted-foreground">
                    Your operations workspace
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-1.5 rounded-full bg-emerald-500/10 px-3 py-1.5 text-xs font-medium text-emerald-600 dark:text-emerald-400">
                <span className="size-1.5 rounded-full bg-emerald-500" />
                Ready to help
              </div>
            </div>

            <div className="px-2 py-9 sm:px-5 sm:py-12">
              <p className="text-center text-xs font-medium uppercase tracking-[0.18em] text-muted-foreground">
                A simpler way to work
              </p>

              <p className="mx-auto mt-4 max-w-md text-center text-xl font-medium leading-relaxed tracking-tight text-card-foreground sm:text-2xl">
                How can I help with your operations today?
              </p>

              <div className="mx-auto mt-8 flex max-w-lg items-center gap-3 rounded-xl border border-border bg-muted/40 px-4 py-3.5">
                {/* <Sparkles size={17} className="shrink-0 text-primary" /> */}

                <span className="flex-1 text-sm text-muted-foreground">
                  Ask anything about your operations...
                </span>

                <ArrowRight size={17} className="text-muted-foreground" />
              </div>
            </div>

            <div className="grid grid-cols-1 gap-2 border-t border-border/70 pt-4 sm:grid-cols-3">
              {[
                { icon: BookOpen, label: "Company knowledge" },
                { icon: Workflow, label: "Business operations" },
                { icon: ShieldCheck, label: "Controlled workflows" },
              ].map(({ icon: Icon, label }) => (
                <div
                  key={label}
                  className="flex items-center gap-2.5 rounded-lg bg-muted/50 p-3"
                >
                  <Icon size={17} className="shrink-0 text-primary" />
                  <span className="text-xs font-medium text-muted-foreground">
                    {label}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Footer */}
        <footer className="absolute bottom-7 left-0 right-0 text-center">
          <p className="text-xs text-muted-foreground">
            © {new Date().getFullYear()} OpsPilot. Built for better operations.
          </p>
        </footer>
      </section>
    </main>
  )
}
