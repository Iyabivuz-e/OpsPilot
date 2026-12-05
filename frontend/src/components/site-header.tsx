
"use client"

import { usePathname } from "next/navigation"

import { Separator } from "@/components/ui/separator"
import { SidebarTrigger } from "@/components/ui/sidebar"

function getHeaderTitle(pathname: string) {
  if (pathname === "/dashboard") return "Overview"
  if (pathname.startsWith("/cases")) return "Cases"
  if (pathname.startsWith("/analytics")) return "Analytics"
  if (pathname === "/chat") return "Assistant"

  if (pathname.startsWith("/chat/")) {
    return "Assistant"
  }

  return "OpsPilot"
}

export function SiteHeader() {
  const pathname = usePathname()
  const title = getHeaderTitle(pathname)

  return (
    <header className="sticky top-0 z-10 flex h-(--header-height) shrink-0 items-center border-b border-border/70 bg-background/90 backdrop-blur-xl">
      <div className="flex w-full items-center gap-3 px-4 lg:px-6">
        <SidebarTrigger className="-ml-1" />

        <Separator
          orientation="vertical"
          className="h-4"
        />

        <h1 className="text-sm font-semibold tracking-tight">
          {title}
        </h1>
      </div>
    </header>
  )
}
