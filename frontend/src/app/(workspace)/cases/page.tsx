
"use client"

import { useQuery } from "@tanstack/react-query"
import {
  BriefcaseBusiness,
  CircleUserRound,
  Users,
  RefreshCw,
  AlertCircle,
} from "lucide-react"

import { getCases } from "@/lib/api/workspace"

import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"

import { Skeleton } from "@/components/ui/skeleton"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"

function CaseMetric({
  title,
  value,
  icon: Icon,
}: {
  title: string
  value: number
  icon: React.ElementType
}) {
  return (
    <Card className="rounded-2xl shadow-none">
      <CardHeader className="flex flex-row items-center justify-between pb-2">
        <CardTitle className="text-sm font-medium text-muted-foreground">
          {title}
        </CardTitle>
        <Icon className="size-4 text-primary" />
      </CardHeader>

      <CardContent>
        <p className="text-3xl font-semibold tracking-tight tabular-nums">
          {(value ?? 0).toLocaleString()}
        </p>
      </CardContent>
    </Card>
  )
}

export default function CasesPage() {
  const { data, isPending, isError, refetch, isFetching } = useQuery({
    queryKey: ["cases"],
    queryFn: getCases,
  })

  return (
    <main className="flex flex-1 flex-col py-7">
      <div className="mx-auto w-full max-w-[1600px] space-y-8 px-4 lg:px-6">

        <div className="space-y-2">
          <p className="text-xs font-medium uppercase tracking-[0.16em] text-primary">
            Operations
          </p>

          <h1 className="text-2xl font-semibold tracking-tight">
            Cases
          </h1>

          <p className="text-sm text-muted-foreground">
            Review case records and see who they are assigned to.
          </p>
        </div>

        {isPending ? (
          <div className="grid gap-4 sm:grid-cols-3">
            {Array.from({ length: 3 }).map((_, i) => (
              <Card key={i} className="rounded-2xl shadow-none">
                <CardContent className="space-y-3 p-6">
                  <Skeleton className="h-4 w-28" />
                  <Skeleton className="h-9 w-16" />
                </CardContent>
              </Card>
            ))}
          </div>
        ) : isError || !data ? (
          <div className="space-y-3 rounded-2xl border border-destructive/20 bg-destructive/5 p-5">
            <div className="flex items-center gap-2 text-sm font-medium">
              <AlertCircle className="size-4 text-destructive" />
              Couldn't load cases
            </div>

            <p className="text-sm text-muted-foreground">
              Check your connection and try again.
            </p>

            <Button
              variant="outline"
              size="sm"
              onClick={() => refetch()}
              disabled={isFetching}
            >
              <RefreshCw className="mr-2 size-4" />
              Retry
            </Button>
          </div>
        ) : (
          <>
            <div className="grid gap-4 sm:grid-cols-3">
              <CaseMetric
                title="Total cases"
                value={data.total}
                icon={BriefcaseBusiness}
              />

              <CaseMetric
                title="Assigned"
                value={data.assigned}
                icon={CircleUserRound}
              />

              <CaseMetric
                title="Unassigned"
                value={data.unassigned}
                icon={Users}
              />
            </div>

            <Card className="rounded-2xl shadow-none">
              <CardHeader>
                <CardTitle className="text-base">
                  Case records
                </CardTitle>
                <p className="text-sm text-muted-foreground">
                  Records currently stored in your workspace.
                </p>
              </CardHeader>

              <CardContent>
                {data.items.length === 0 ? (
                  <div className="flex flex-col items-center justify-center py-16 text-center">
                    <div className="mb-4 flex size-12 items-center justify-center rounded-2xl bg-muted">
                      <BriefcaseBusiness className="size-5 text-muted-foreground" />
                    </div>

                    <h3 className="font-medium">No cases yet</h3>

                    <p className="mt-1 max-w-sm text-sm text-muted-foreground">
                      Cases created in OpsPilot will appear here.
                    </p>
                  </div>
                ) : (
                  <div className="divide-y divide-border">
                    {data.items.map((item) => (
                      <div
                        key={item.id}
                        className="flex flex-col gap-3 py-4 sm:flex-row sm:items-center sm:justify-between"
                      >
                        <div className="flex min-w-0 items-center gap-3">
                          <div className="flex size-10 shrink-0 items-center justify-center rounded-xl bg-primary/10 text-primary">
                            <BriefcaseBusiness className="size-4" />
                          </div>

                          <div className="min-w-0">
                            <p className="truncate text-sm font-medium">
                              Case #{item.id.slice(0, 8).toUpperCase()}
                            </p>

                            <p className="text-xs text-muted-foreground">
                              {item.assigned_user_name
                                ? item.assigned_user_email
                                : "No employee assigned"}
                            </p>
                          </div>
                        </div>

                        <Badge
                          variant="outline"
                          className="w-fit rounded-full font-normal"
                        >
                          {item.assigned_user_name
                            ? `Assigned to ${item.assigned_user_name}`
                            : "Unassigned"}
                        </Badge>
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          </>
        )}

      </div>
    </main>
  )
}
