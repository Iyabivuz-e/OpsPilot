type StatusCount = {
  status: string
  count: number
}

type AnalyticsData = {
  orders_by_status: StatusCount[]
  payments_by_status: StatusCount[]
  refunds_by_status: StatusCount[]
}

function getStatusCount(items: StatusCount[], status: string) {
  return items.find(
    (item) => item.status.toUpperCase() === status
  )?.count ?? 0
}

export function calculateDashboardMetrics(data: AnalyticsData) {
  const activeOrders =
    getStatusCount(data.orders_by_status, "PENDING") +
    getStatusCount(data.orders_by_status, "PROCESSING") +
    getStatusCount(data.orders_by_status, "SHIPPED")

  const pendingRefunds =
    getStatusCount(data.refunds_by_status, "REQUESTED") +
    getStatusCount(data.refunds_by_status, "PROCESSING")

  const failedPayments =
    getStatusCount(data.payments_by_status, "FAILED")

  return {
    active_orders: activeOrders,
    pending_refunds: pendingRefunds,
    failed_payments: failedPayments,
  }
}