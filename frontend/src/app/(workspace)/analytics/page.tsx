
"use client"

import { useQuery } from "@tanstack/react-query"
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  CartesianGrid,
  XAxis,
  YAxis,
  Tooltip,
  BarChart,
  Bar,
} from "recharts"

import { getAnalytics } from "@/lib/api/workspace"

import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"

import { Skeleton } from "@/components/ui/skeleton"

function TotalCard({
  title,
  value,
}: {
  title: string
  value: number
}) {
  return (
    <Card className="rounded-2xl shadow-none">
      <CardContent className="p-5">
        <p className="text-sm text-muted-foreground">{title}</p>

        <p className="mt-2 text-3xl font-semibold tracking-tight tabular-nums">
          {value.toLocaleString()}
        </p>
      </CardContent>
    </Card>
  )
}

function StatusBreakdown({
  title,
  items,
}: {
  title: string
  items: { status: string; count: number }[]
}) {
  return (
    <Card className="rounded-2xl shadow-none">
      <CardHeader>
        <CardTitle className="text-base">{title}</CardTitle>
      </CardHeader>

      <CardContent className="space-y-4">
        {items.length === 0 ? (
          <p className="text-sm text-muted-foreground">
            No records available.
          </p>
        ) : (
          items.map((item) => (
            <div
              key={item.status}
              className="flex items-center justify-between gap-3"
            >
              <span className="text-sm text-muted-foreground">
                {item.status.replaceAll("_", " ")}
              </span>

              <span className="text-sm font-semibold tabular-nums">
                {item.count.toLocaleString()}
              </span>
            </div>
          ))
        )}
      </CardContent>
    </Card>
  )
}

export default function AnalyticsPage() {
  const { data, isPending, isError, refetch } = useQuery({
    queryKey: ["analytics", "summary"],
    queryFn: getAnalytics,
    refetchInterval: 60_000,
  })

  return (
    <main className="flex flex-1 flex-col py-7">
      <div className="mx-auto w-full max-w-[1600px] space-y-8 px-4 lg:px-6">

        <div className="space-y-2">
          <p className="text-xs font-medium uppercase tracking-[0.16em] text-primary">
            Insights
          </p>

          <h1 className="text-2xl font-semibold tracking-tight">
            Analytics
          </h1>

          <p className="text-sm text-muted-foreground">
            Understand activity across orders, payments and refunds.
          </p>
        </div>

        {isPending ? (
          <div className="grid gap-4 sm:grid-cols-3">
            {Array.from({ length: 3 }).map((_, i) => (
              <Skeleton key={i} className="h-28 rounded-2xl" />
            ))}
          </div>
        ) : isError || !data ? (
          <Card className="rounded-2xl shadow-none">
            <CardContent className="flex flex-col items-start gap-3 p-6">
              <p className="text-sm text-destructive">
                Analytics could not be loaded.
              </p>

              <button
                onClick={() => refetch()}
                className="text-sm font-medium text-primary hover:underline"
              >
                Try again
              </button>
            </CardContent>
          </Card>
        ) : (
          <>
            <section className="grid gap-4 sm:grid-cols-3">
              <TotalCard
                title="Total orders"
                value={data.totals.orders}
              />

              <TotalCard
                title="Total payments"
                value={data.totals.payments}
              />

              <TotalCard
                title="Total refunds"
                value={data.totals.refunds}
              />
            </section>

            <Card className="rounded-2xl shadow-none">
              <CardHeader>
                <CardTitle className="text-base">
                  Order activity
                </CardTitle>

                <p className="text-sm text-muted-foreground">
                  Orders created over the last seven days.
                </p>
              </CardHeader>

              <CardContent>
                <div className="h-[280px] w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={data.orders_by_day}>
                      <defs>
                        <linearGradient
                          id="orderFill"
                          x1="0"
                          y1="0"
                          x2="0"
                          y2="1"
                        >
                          <stop
                            offset="0%"
                            stopColor="var(--primary)"
                            stopOpacity={0.25}
                          />
                          <stop
                            offset="95%"
                            stopColor="var(--primary)"
                            stopOpacity={0}
                          />
                        </linearGradient>
                      </defs>

                      <CartesianGrid
                        strokeDasharray="3 3"
                        vertical={false}
                        stroke="var(--border)"
                      />

                      <XAxis
                        dataKey="date"
                        tickFormatter={(value) =>
                          new Date(value + "T00:00:00").toLocaleDateString(
                            undefined,
                            { weekday: "short" }
                          )
                        }
                        tickLine={false}
                        axisLine={false}
                        tick={{ fill: "var(--muted-foreground)", fontSize: 12 }}
                      />

                      <YAxis
                        allowDecimals={false}
                        tickLine={false}
                        axisLine={false}
                        tick={{ fill: "var(--muted-foreground)", fontSize: 12 }}
                      />

                      <Tooltip
                        contentStyle={{
                          background: "var(--card)",
                          border: "1px solid var(--border)",
                          borderRadius: 12,
                          color: "var(--foreground)",
                        }}
                      />

                      <Area
                        type="monotone"
                        dataKey="orders"
                        stroke="var(--primary)"
                        strokeWidth={2}
                        fill="url(#orderFill)"
                      />
                    </AreaChart>
                  </ResponsiveContainer>
                </div>
              </CardContent>
            </Card>

            <section className="grid gap-4 lg:grid-cols-3">
              <StatusBreakdown
                title="Orders by status"
                items={data.orders_by_status}
              />

              <StatusBreakdown
                title="Payments by status"
                items={data.payments_by_status}
              />

              <StatusBreakdown
                title="Refunds by status"
                items={data.refunds_by_status}
              />
            </section>

            <p className="text-right text-xs text-muted-foreground">
              Last updated{" "}
              {new Date(data.as_of).toLocaleTimeString([], {
                hour: "2-digit",
                minute: "2-digit",
              })}
            </p>
          </>
        )}

      </div>
    </main>
  )
}
