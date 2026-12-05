
"use client"

import * as React from "react"
import Link from "next/link"
import { usePathname } from "next/navigation"
import { useQuery } from "@tanstack/react-query"

import {
  Activity,
  BriefcaseBusiness,
  ChartNoAxesCombined,
  LayoutDashboard,
  MessageSquare,
  Workflow,
} from "lucide-react"

import { NavDocuments } from "@/components/nav-documents"
import { NavMain } from "@/components/nav-main"
import { NavUser } from "@/components/nav-user"

import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  useSidebar,
} from "@/components/ui/sidebar"

import {
  getConversations,
  getCurrentUser,
} from "@/lib/api/workspace"
import { Brand } from "./brand"

const navigation = [
  {
    title: "Overview",
    url: "/dashboard",
    icon: <LayoutDashboard />,
  },
  {
    title: "Cases",
    url: "/cases",
    icon: <BriefcaseBusiness />,
  },
  {
    title: "Analytics",
    url: "/analytics",
    icon: <ChartNoAxesCombined />,
  },
  {
    title: "Assistant",
    url: "/chat",
    icon: <MessageSquare />,
  },
]

export function AppSidebar(
  props: React.ComponentProps<typeof Sidebar>
) {
  const pathname = usePathname()
  const { setOpenMobile } = useSidebar()

  const userQuery = useQuery({
    queryKey: ["profile", "me"],
    queryFn: getCurrentUser,
  })

  const conversationsQuery = useQuery({
    queryKey: ["workspace", "conversations"],
    queryFn: getConversations,
  })

  React.useEffect(() => {
    setOpenMobile(false)
  }, [pathname, setOpenMobile])

  const user = userQuery.data

  const chats = (conversationsQuery.data ?? []).map((chat) => ({
    id: chat.conversation_id,
    name: chat.title || "New conversation",
  }))

  return (
    <Sidebar collapsible="offcanvas" {...props}>
      <SidebarHeader className="px-3 py-4">
        <SidebarMenu>
          <SidebarMenuItem>
            <SidebarMenuButton
              render={<Link href="/dashboard" />}
              className="h-11 px-2"
            >
              {/* <span className="flex size-8 items-center justify-center rounded-xl bg-primary text-primary-foreground">
                <Workflow className="size-4.5" />
              </span>

              <span className="text-lg font-semibold tracking-tight">
                opspilot<span className="text-primary">.</span>
              </span> */}
              <Brand linked={false} />
              
            </SidebarMenuButton>
          </SidebarMenuItem>
        </SidebarMenu>
      </SidebarHeader>

      <SidebarContent className="px-2">
        <NavMain items={navigation} />

        <NavDocuments items={chats} />
      </SidebarContent>

      <SidebarFooter className="border-t border-sidebar-border p-3">
        {userQuery.isPending ? (
          <div className="h-12 animate-pulse rounded-lg bg-muted" />
        ) : user ? (
          <NavUser
            user={{
              name: user.name,
              email: user.email,
              avatar: "",
            }}
          />
        ) : null}
      </SidebarFooter>
    </Sidebar>
  )
}
