
"use client"

import { useRouter } from "next/navigation"
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import {
  MessageSquare,
  Plus,
  ArrowUpRight,
  Sparkles,
  RefreshCw,
} from "lucide-react"

import { getConversations, createConversation } from "@/lib/api/workspace"

import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"

export default function AssistantPage() {
  const router = useRouter()
  const queryClient = useQueryClient()

  const conversations = useQuery({
    queryKey: ["workspace", "conversations"],
    queryFn: getConversations,
  })

  const createMutation = useMutation({
    mutationFn: createConversation,

    onSuccess: async (conversation) => {
      await queryClient.invalidateQueries({
        queryKey: ["workspace", "conversations"],
      })

      router.push(
        `/chat/${encodeURIComponent(conversation.id)}`
      )
    },
  })

  return (
    <main className="flex flex-1 flex-col py-7">
      <div className="mx-auto w-full max-w-[1100px] space-y-8 px-4 lg:px-6">

        <div className="flex flex-col justify-between gap-5 sm:flex-row sm:items-end">
          <div className="space-y-2">
            <p className="text-xs font-medium uppercase tracking-[0.16em] text-primary">
              AI Workspace
            </p>

            <h1 className="text-2xl font-semibold tracking-tight">
              Assistant
            </h1>

            <p className="text-sm text-muted-foreground">
              Your workspace for investigating and understanding operations.
            </p>
          </div>

          <Button
            onClick={() => createMutation.mutate()}
            disabled={createMutation.isPending}
            className="rounded-xl"
          >
            <Plus className="mr-2 size-4" />
            New conversation
          </Button>
        </div>

        <Card className="overflow-hidden rounded-2xl border-primary/10 bg-primary/[0.035] shadow-none">
          <CardContent className="flex flex-col gap-4 p-6 sm:flex-row sm:items-center">
            <div className="flex size-12 shrink-0 items-center justify-center rounded-2xl bg-primary/10 text-primary">
              <Sparkles className="size-6" />
            </div>

            <div className="flex-1 space-y-1">
              <h2 className="font-semibold tracking-tight">
                What would you like to investigate?
              </h2>

              <p className="text-sm text-muted-foreground">
                Ask about orders, payments, refunds or company procedures.
              </p>
            </div>

            <Button
              variant="outline"
              onClick={() => createMutation.mutate()}
              disabled={createMutation.isPending}
              className="rounded-xl bg-background"
            >
              Start asking
              <ArrowUpRight className="ml-2 size-4" />
            </Button>
          </CardContent>
        </Card>

        <section className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-base font-semibold">
                Recent conversations
              </h2>

              <p className="mt-1 text-sm text-muted-foreground">
                Pick up where you left off.
              </p>
            </div>

            {conversations.data && (
              <span className="text-xs text-muted-foreground">
                {conversations.data.length} conversations
              </span>
            )}
          </div>

          {conversations.isPending ? (
            <div className="space-y-3">
              {Array.from({ length: 3 }).map((_, index) => (
                <Skeleton
                  key={index}
                  className="h-[76px] rounded-xl"
                />
              ))}
            </div>
          ) : conversations.isError ? (
            <Card className="rounded-2xl shadow-none">
              <CardContent className="flex flex-col items-center gap-3 py-12 text-center">
                <p className="text-sm text-muted-foreground">
                  Couldn't load your conversations.
                </p>

                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => conversations.refetch()}
                >
                  <RefreshCw className="mr-2 size-4" />
                  Try again
                </Button>
              </CardContent>
            </Card>
          ) : conversations.data.length === 0 ? (
            <Card className="rounded-2xl border-dashed shadow-none">
              <CardContent className="flex flex-col items-center gap-3 py-14 text-center">
                <div className="flex size-12 items-center justify-center rounded-2xl bg-muted">
                  <MessageSquare className="size-5 text-muted-foreground" />
                </div>

                <h3 className="font-medium">
                  No conversations yet
                </h3>

                <p className="max-w-sm text-sm text-muted-foreground">
                  Start your first conversation with OpsPilot.
                </p>

                <Button
                  onClick={() => createMutation.mutate()}
                  disabled={createMutation.isPending}
                  className="mt-2 rounded-xl"
                >
                  <Plus className="mr-2 size-4" />
                  Start a conversation
                </Button>
              </CardContent>
            </Card>
          ) : (
            <div className="space-y-2">
              {conversations.data.map((conversation) => (
                <button
                  key={conversation.conversation_id}
                  onClick={() =>
                    router.push(
                      `/chat/${encodeURIComponent(conversation.conversation_id)}`
                    )
                  }
                  className="group flex w-full items-center gap-4 rounded-xl border border-border/70 bg-card p-4 text-left transition-all hover:border-primary/30 hover:bg-accent/40"
                >
                  <div className="flex size-10 shrink-0 items-center justify-center rounded-xl bg-muted text-muted-foreground transition-colors group-hover:bg-primary/10 group-hover:text-primary">
                    <MessageSquare className="size-4" />
                  </div>

                  <div className="min-w-0 flex-1">
                    <p className="truncate text-sm font-medium">
                      {conversation.title || "New conversation"}
                    </p>

                    <p className="mt-1 text-xs text-muted-foreground">
                      {new Date(
                        conversation.updated_at
                      ).toLocaleString()}
                    </p>
                  </div>

                  <ArrowUpRight className="size-4 shrink-0 text-muted-foreground transition-transform group-hover:-translate-y-0.5 group-hover:translate-x-0.5" />
                </button>
              ))}
            </div>
          )}
        </section>

        {createMutation.isError && (
          <p role="alert" className="text-sm text-destructive">
            Could not create a conversation. Please try again.
          </p>
        )}

      </div>
    </main>
  )
}
