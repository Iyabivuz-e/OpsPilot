"use client"

import { useQuery } from "@tanstack/react-query"
import {
  Activity,
  AlertTriangle,
  ArrowUpRight,
  Boxes,
  CheckCircle2,
  Clock3,
  RefreshCw,
  type LucideIcon,
} from "lucide-react"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"
import { Button } from "@/components/ui/button"
import { getAnalytics } from "@/lib/api/workspace"
import { calculateDashboardMetrics } from "@/lib/dashboard-metrics"

function MetricCard({
  label,
  value,
  description,
  icon: Icon,
  tone = "default",
}: {
  label: string
  value: number
  description: string
  icon: LucideIcon
  tone?: "default" | "warning" | "success"
}) {
  const iconTone = {
    default: "bg-muted text-muted-foreground",
    warning: "bg-amber-500/10 text-amber-600 dark:text-amber-400",
    success: "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400",
  }[tone]

  return (
    <Card className="rounded-2xl border-border/70 bg-card shadow-none transition-colors hover:border-border">
      <CardHeader className="flex items-start justify-between space-y-0 pb-3">
        <div className="space-y-1">
          <CardDescription className="text-[13px] font-medium">{label}</CardDescription>
          <CardTitle className="text-3xl font-semibold tracking-tight tabular-nums">
            {(value ?? 0).toLocaleString()}
          </CardTitle>
        </div>
        <div className={`rounded-xl p-2.5 ${iconTone}`}>
          <Icon className="size-[18px]" />
        </div>
      </CardHeader>
      <CardContent>
        <p className="text-xs leading-relaxed text-muted-foreground">{description}</p>
      </CardContent>
    </Card>
  )
}

export function SectionCards() {
  const { data, isPending, isError, refetch, isFetching } = useQuery({
    queryKey: ["analytics", "summary"],
    queryFn: getAnalytics,
    refetchInterval: 60_000,
  })

  const metrics = data ? calculateDashboardMetrics(data) : null

  if (isPending) {
    return (
      <div className="grid grid-cols-1 gap-4 px-4 sm:grid-cols-2 lg:px-6 2xl:grid-cols-4">
        {Array.from({ length: 4 }).map((_, index) => (
          <Card key={index} className="rounded-2xl shadow-none">
            <CardHeader className="space-y-3">
              <Skeleton className="h-4 w-28" />
              <Skeleton className="h-9 w-20" />
            </CardHeader>
            <CardContent><Skeleton className="h-3 w-36" /></CardContent>
          </Card>
        ))}
      </div>
    )
  }

  if (isError || !data) {
    return (
      <div className="mx-4 flex flex-col items-start gap-3 rounded-2xl border border-destructive/20 bg-destructive/5 p-5 lg:mx-6">
        <div className="flex items-center gap-2 text-sm font-medium">
          <AlertTriangle className="size-4 text-destructive" />
          Operational metrics couldn't be loaded
        </div>
        <p className="text-sm text-muted-foreground">
          Check that you're signed in and the OpsPilot API is available, then try again.
        </p>
        <Button size="sm" variant="outline" onClick={() => refetch()} disabled={isFetching}>
          <RefreshCw className={`mr-2 size-3.5 ${isFetching ? "animate-spin" : ""}`} />
          Try again
        </Button>
      </div>
    )
  }

  return (
    <section className="space-y-4 px-4 lg:px-6" aria-label="Operational health">
      <div className="flex flex-wrap items-end justify-between gap-2">
        {/* <div className="space-y-1">
          <h2 className="text-lg font-semibold tracking-tight">Operational health</h2>
          <p className="text-sm text-muted-foreground">A live view of activity across your operations.</p>
        </div> */}
        <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
          <span className="size-1.5 rounded-full bg-emerald-500" />
          Updates every minute
        </div>
      </div>

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 2xl:grid-cols-4">
        <MetricCard
          label="Active orders"
          value={metrics?.active_orders ?? 0}
          description="Orders not yet delivered, cancelled or returned"
          icon={Boxes}
        />
        <MetricCard
          label="Pending refunds"
          value={metrics?.pending_refunds ?? 0}
          description="Refund requests awaiting processing or completion"
          icon={Clock3}
          tone={metrics?.pending_refunds ?? 0 > 0 ? "warning" : "success"}
        />
        {/* <MetricCard
          label="Delivered today"
          value={metrics?.delivered_today}
          description="Orders marked as delivered since midnight UTC"
          icon={CheckCircle2}
          tone="success"
        />
        <MetricCard
          label="Agent actions today"
          value={data.agent_actions_today}
          description="Actions recorded by OpsPilot since midnight UTC"
          icon={Activity}
        /> */}
      </div>

      {(metrics?.failed_payments ?? 0) > 0 && (
        <div className="flex items-center gap-3 rounded-xl border border-amber-500/25 bg-amber-500/5 px-4 py-3">
          <div className="rounded-lg bg-amber-500/10 p-2 text-amber-600 dark:text-amber-400">
            <AlertTriangle className="size-4" />
          </div>
          <div className="min-w-0 flex-1">
            <p className="text-sm font-medium">Payment issues need attention</p>
            <p className="text-xs text-muted-foreground">
              {metrics?.failed_payments.toLocaleString()} failed payment records found.
            </p>
          </div>
          <ArrowUpRight className="size-4 shrink-0 text-muted-foreground" />
        </div>
      )}
      <p className="text-right text-[11px] text-muted-foreground">
        Last refreshed {new Date(data.as_of).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
      </p>
    </section>
  )
}
