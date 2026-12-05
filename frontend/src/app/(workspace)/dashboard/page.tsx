import { SectionCards } from "@/components/section-cards"

export default function DashboardPage() {
  return (
    <main className="flex flex-1 flex-col py-5 md:py-7">
      <div className="mx-auto w-full max-w-[1600px] space-y-7">
        <div className="space-y-1 px-4 lg:px-6">
          <h1 className="text-2xl font-semibold tracking-tight">Good to see you.</h1>
          <p className="text-sm text-muted-foreground">
            Here's what's happening across your operations.
          </p>
        </div>
        <SectionCards />
      </div>
    </main>
  )
}



