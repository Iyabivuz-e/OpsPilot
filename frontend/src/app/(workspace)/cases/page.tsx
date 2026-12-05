
"use client"

import { useMemo, useState } from "react"
import { useQuery } from "@tanstack/react-query"
import {
  BriefcaseBusiness,
  Search,
  RefreshCw,
  AlertCircle,
  Clock3,
  CheckCircle2,
  CircleDot,
  Eye,
  X,
} from "lucide-react"

import { getCases } from "@/lib/api/workspace"

import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"

import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from "@/components/ui/dialog"

import { Skeleton } from "@/components/ui/skeleton"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"

type CaseItem = Awaited<ReturnType<typeof getCases>>["items"][number]

function formatLabel(value: string) {
  return value
    .replaceAll("_", " ")
    .toLowerCase()
    .replace(/\b\w/g, (char) => char.toUpperCase())
}

function formatDate(value: string | null | undefined) {
  if (!value) return "—"

  return new Date(value).toLocaleDateString(undefined, {
    day: "numeric",
    month: "short",
    year: "numeric",
  })
}

function StatusBadge({ status }: { status: string }) {
  const styles: Record<string, string> = {
    NEW: "bg-blue-500/10 text-blue-600 border-blue-500/20",
    INVESTIGATING: "bg-amber-500/10 text-amber-600 border-amber-500/20",
    WAITING_APPROVAL: "bg-orange-500/10 text-orange-600 border-orange-500/20",
    RESOLVED: "bg-emerald-500/10 text-emerald-600 border-emerald-500/20",
    CLOSED: "bg-muted text-muted-foreground border-border",
  }

  return (
    <Badge
      variant="outline"
      className={`rounded-full font-medium ${styles[status] ?? ""}`}
    >
      {formatLabel(status)}
    </Badge>
  )
}

function PriorityBadge({ priority }: { priority: string }) {
  const styles: Record<string, string> = {
    LOW: "bg-muted text-muted-foreground",
    MEDIUM: "bg-blue-500/10 text-blue-600",
    HIGH: "bg-orange-500/10 text-orange-600",
    URGENT: "bg-red-500/10 text-red-600",
  }

  return (
    <Badge
      variant="outline"
      className={`rounded-full border-transparent font-medium ${styles[priority] ?? ""}`}
    >
      {formatLabel(priority)}
    </Badge>
  )
}

function MetricCard({
  title,
  value,
  icon: Icon,
}: {
  title: string
  value: number
  icon: React.ElementType
}) {
  return (
    <Card className="rounded-2xl border-border/70 shadow-none">
      <CardHeader className="flex flex-row items-center justify-between pb-2">
        <CardTitle className="text-sm font-medium text-muted-foreground">
          {title}
        </CardTitle>
        <Icon className="size-4 text-muted-foreground" />
      </CardHeader>

      <CardContent>
        <p className="text-3xl font-semibold tracking-tight tabular-nums">
          {value.toLocaleString()}
        </p>
      </CardContent>
    </Card>
  )
}

function CaseDetails({
  item,
}: {
  item: CaseItem | null
}) {
  if (!item) return null

  return (
    <>
      <DialogHeader>
        <div className="flex flex-wrap items-center gap-2">
          <Badge variant="outline" className="rounded-full">
            {item.case_number}
          </Badge>
          <StatusBadge status={item.status} />
          <PriorityBadge priority={item.priority} />
        </div>

        <DialogTitle className="pt-2 text-xl">
          {item.title}
        </DialogTitle>

        <DialogDescription>
          Case details and customer request information.
        </DialogDescription>
      </DialogHeader>

      <div className="space-y-6 py-3">
        <div className="grid grid-cols-2 gap-4">
          <div className="space-y-1">
            <p className="text-xs text-muted-foreground">Category</p>
            <p className="text-sm font-medium">
              {formatLabel(item.category)}
            </p>
          </div>

          <div className="space-y-1">
            <p className="text-xs text-muted-foreground">Created</p>
            <p className="text-sm font-medium">
              {formatDate(item.created_at)}
            </p>
          </div>

          <div className="space-y-1">
            <p className="text-xs text-muted-foreground">Customer ID</p>
            <p className="text-sm font-medium break-all">
              {item.customer_id ?? "Not linked"}
            </p>
          </div>

          <div className="space-y-1">
            <p className="text-xs text-muted-foreground">Order ID</p>
            <p className="text-sm font-medium break-all">
              {item.order_id ?? "Not linked"}
            </p>
          </div>
        </div>

        <div className="space-y-2">
          <h3 className="text-sm font-semibold">Customer message</h3>
          <div className="rounded-xl border bg-muted/30 p-4">
            <p className="whitespace-pre-wrap text-sm leading-relaxed">
              {item.description || "No customer message available."}
            </p>
          </div>
        </div>

        {item.summary && (
          <div className="space-y-2">
            <h3 className="text-sm font-semibold">Case summary</h3>
            <p className="whitespace-pre-wrap text-sm leading-relaxed text-muted-foreground">
              {item.summary}
            </p>
          </div>
        )}

        {item.resolution && (
          <div className="space-y-2">
            <h3 className="text-sm font-semibold">Resolution</h3>
            <p className="whitespace-pre-wrap text-sm leading-relaxed text-muted-foreground">
              {item.resolution}
            </p>
          </div>
        )}

        <div className="space-y-1 border-t pt-4">
          <p className="text-xs text-muted-foreground">Last updated</p>
          <p className="text-sm">
            {formatDate(item.updated_at)}
          </p>
        </div>
      </div>
    </>
  )
}

export default function CasesPage() {
  const [search, setSearch] = useState("")
  const [statusFilter, setStatusFilter] = useState("ALL")
  const [priorityFilter, setPriorityFilter] = useState("ALL")
  const [selectedCase, setSelectedCase] = useState<CaseItem | null>(null)

  const { data, isPending, isError, refetch, isFetching } = useQuery({
    queryKey: ["cases"],
    queryFn: getCases,
  })

  const items = data?.items ?? []

  const metrics = useMemo(() => ({
    total: items.length,
    new: items.filter((item) => item.status === "NEW").length,
    investigating: items.filter(
      (item) => item.status === "INVESTIGATING"
    ).length,
    waiting: items.filter(
      (item) => item.status === "WAITING_APPROVAL"
    ).length,
  }), [items])

  const filteredCases = useMemo(() => {
    const term = search.trim().toLowerCase()

    return items.filter((item) => {
      const matchesSearch =
        !term ||
        item.case_number.toLowerCase().includes(term) ||
        item.title.toLowerCase().includes(term) ||
        (item.description ?? "").toLowerCase().includes(term)

      const matchesStatus =
        statusFilter === "ALL" || item.status === statusFilter

      const matchesPriority =
        priorityFilter === "ALL" || item.priority === priorityFilter

      return matchesSearch && matchesStatus && matchesPriority
    })
  }, [items, search, statusFilter, priorityFilter])

  return (
    <main className="flex flex-1 flex-col py-7">
      <div className="mx-auto w-full max-w-[1600px] space-y-7 px-4 lg:px-6">

        {/* Page heading */}
        <div className="space-y-2">
          <h1 className="text-2xl font-semibold tracking-tight">
            My Cases
          </h1>

          <p className="text-sm text-muted-foreground">
            Manage and track the cases assigned to you.
          </p>
        </div>

        {isPending ? (
          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            {Array.from({ length: 4 }).map((_, index) => (
              <Card key={index} className="rounded-2xl shadow-none">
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
              Couldn't load your cases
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
            {/* Metric cards */}
            <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
              <MetricCard
                title="Total cases"
                value={metrics.total}
                icon={BriefcaseBusiness}
              />

              <MetricCard
                title="New"
                value={metrics.new}
                icon={CircleDot}
              />

              <MetricCard
                title="In progress"
                value={metrics.investigating}
                icon={Clock3}
              />

              <MetricCard
                title="Waiting approval"
                value={metrics.waiting}
                icon={CheckCircle2}
              />
            </section>

            {/* Cases table */}
            <Card className="rounded-2xl border-border/70 shadow-none">
              <CardHeader className="space-y-4">

                {/* Search and filters */}
                <div className="flex flex-col gap-3 lg:flex-row">
                  <div className="relative flex-1">
                    <Search className="absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
                    <Input
                      value={search}
                      onChange={(event) => setSearch(event.target.value)}
                      placeholder="Search case number, subject or message..."
                      className="pl-9"
                    />
                  </div>

                  <select
                    value={statusFilter}
                    onChange={(event) => setStatusFilter(event.target.value)}
                    className="h-10 rounded-md border border-input bg-background px-3 text-sm"
                  >
                    <option value="ALL">All statuses</option>
                    <option value="NEW">New</option>
                    <option value="INVESTIGATING">Investigating</option>
                    <option value="WAITING_APPROVAL">Waiting approval</option>
                    <option value="RESOLVED">Resolved</option>
                    <option value="CLOSED">Closed</option>
                  </select>

                  <select
                    value={priorityFilter}
                    onChange={(event) => setPriorityFilter(event.target.value)}
                    className="h-10 rounded-md border border-input bg-background px-3 text-sm"
                  >
                    <option value="ALL">All priorities</option>
                    <option value="LOW">Low</option>
                    <option value="MEDIUM">Medium</option>
                    <option value="HIGH">High</option>
                    <option value="URGENT">Urgent</option>
                  </select>
                </div>
              </CardHeader>

              <CardContent className="p-0">
                {filteredCases.length === 0 ? (
                  <div className="flex flex-col items-center justify-center py-16 text-center">
                    <div className="mb-4 flex size-12 items-center justify-center rounded-2xl bg-muted">
                      <BriefcaseBusiness className="size-5 text-muted-foreground" />
                    </div>

                    <h3 className="font-medium">
                      {items.length === 0
                        ? "No cases assigned"
                        : "No matching cases"}
                    </h3>

                    <p className="mt-1 max-w-sm text-sm text-muted-foreground">
                      {items.length === 0
                        ? "Cases assigned to you will appear here."
                        : "Try changing your search or filters."}
                    </p>

                    {(search || statusFilter !== "ALL" || priorityFilter !== "ALL") && (
                      <Button
                        variant="ghost"
                        size="sm"
                        className="mt-3"
                        onClick={() => {
                          setSearch("")
                          setStatusFilter("ALL")
                          setPriorityFilter("ALL")
                        }}
                      >
                        Clear filters
                      </Button>
                    )}
                  </div>
                ) : (
                  <div className="overflow-x-auto">
                    <table className="w-full text-sm">
                      <thead>
                        <tr className="border-y bg-muted/30 text-left text-xs text-muted-foreground">
                          <th className="px-5 py-3 font-medium">Case</th>
                          <th className="px-5 py-3 font-medium">Category</th>
                          <th className="px-5 py-3 font-medium">Priority</th>
                          <th className="px-5 py-3 font-medium">Status</th>
                          <th className="px-5 py-3 font-medium">Created</th>
                          <th className="px-5 py-3 text-right font-medium">Details</th>
                        </tr>
                      </thead>

                      <tbody className="divide-y divide-border">
                        {filteredCases.map((item) => (
                          <tr
                            key={item.id}
                            onClick={() => setSelectedCase(item)}
                            className="cursor-pointer transition-colors hover:bg-muted/40"
                          >
                            <td className="px-5 py-4">
                              <div className="min-w-[180px]">
                                <p className="font-medium">
                                  {item.case_number}
                                </p>
                                <p className="mt-1 max-w-[280px] truncate text-xs text-muted-foreground">
                                  {item.title}
                                </p>
                              </div>
                            </td>

                            <td className="px-5 py-4 text-muted-foreground">
                              {formatLabel(item.category)}
                            </td>

                            <td className="px-5 py-4">
                              <PriorityBadge priority={item.priority} />
                            </td>

                            <td className="px-5 py-4">
                              <StatusBadge status={item.status} />
                            </td>

                            <td className="whitespace-nowrap px-5 py-4 text-muted-foreground">
                              {formatDate(item.created_at)}
                            </td>

                            <td className="px-5 py-4 text-right">
                              <Button
                                variant="ghost"
                                size="icon"
                                aria-label={`View ${item.case_number}`}
                                onClick={(event) => {
                                  event.stopPropagation()
                                  setSelectedCase(item)
                                }}
                              >
                                <Eye className="size-4" />
                              </Button>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}

                {filteredCases.length > 0 && (
                  <div className="border-t px-5 py-3 text-xs text-muted-foreground">
                    Showing {filteredCases.length} of {items.length} assigned cases
                  </div>
                )}
              </CardContent>
            </Card>
          </>
        )}
      </div>

      {/* Case details overlay */}
      <Dialog
        open={selectedCase !== null}
        onOpenChange={(open) => {
          if (!open) setSelectedCase(null)
        }}
      >
        <DialogContent className="max-h-[90vh] overflow-y-auto sm:max-w-2xl">
          <CaseDetails item={selectedCase} />
        </DialogContent>
      </Dialog>
    </main>
  )
}
