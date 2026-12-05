
import { api } from "@/lib/api/client"

export type CaseRecord = {
  id: string
  assigned_user_id: string | null
  assigned_user_name: string | null
  assigned_user_email: string | null
}

export type CasesResponse = {
  total: number
  assigned: number
  unassigned: number
  items: CaseRecord[]
}

export type StatusCount = {
  status: string
  count: number
}

export type AnalyticsSummary = {
  totals: {
    orders: number
    payments: number
    refunds: number
  }
  orders_by_status: StatusCount[]
  payments_by_status: StatusCount[]
  refunds_by_status: StatusCount[]
  orders_by_day: {
    date: string
    orders: number
  }[]
  as_of: string
}

export type WorkspaceUser = {
  id: string
  name: string
  email: string
  role: string
}

export type Conversation = {
  conversation_id: string
  title: string
  created_at: string
  updated_at: string
}

export async function getCases() {
  const { data } = await api.get<CasesResponse>(
    "/api/v1/cases/"
  )
  return data
}

export async function getAnalytics() {
  const { data } = await api.get<AnalyticsSummary>(
    "/api/v1/analytics/summary"
  )
  return data
}

export async function getCurrentUser() {
  const { data } = await api.get<WorkspaceUser>(
    "/api/v1/profile/me"
  )
  return data
}

export async function getConversations() {
  const { data } = await api.get<Conversation[]>(
    "/api/v1/chat/chats"
  )
  return data
}

export async function createConversation() {
  const { data } = await api.post<{
    conversation: { id: string }
  }>("/api/v1/chat/")

  return data.conversation
}
