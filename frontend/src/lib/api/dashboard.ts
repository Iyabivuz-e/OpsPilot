import { api } from "@/lib/api/client"

export type DashboardSummary = {
  active_orders: number
  pending_refunds: number
  delivered_today: number
  agent_actions_today: number
  failed_payments: number
  as_of: string
}

export async function getDashboardSummary() {
  const response = await api.get<DashboardSummary>("/api/v1/dashboard/summary")
  return response.data
}
