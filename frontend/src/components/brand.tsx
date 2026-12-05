
import Link from "next/link"
import { Workflow } from "lucide-react"
import { cn } from "@/lib/utils"

type BrandProps = {
  className?: string
  iconClassName?: string
  textClassName?: string
  showDot?: boolean
}

export function Brand({
  className,
  iconClassName,
  textClassName,
  showDot = true,
}: BrandProps) {
  return (
    <Link
      href="/"
      aria-label="OpsPilot home"
      className={cn("inline-flex items-center gap-2.5", className)}
    >
      {/* <span
        className={cn(
          "flex size-9 items-center justify-center rounded-xl bg-primary text-primary-foreground shadow-sm",
          iconClassName
        )}
      >
        <Workflow size={19} strokeWidth={2.2} />
      </span> */}

      <span
        className={cn(
          "text-xl font-semibold tracking-tight text-foreground",
          textClassName
        )}
      >
        opspilot
        {showDot && <span className="text-primary">.</span>}
      </span>
    </Link>
  )
}
