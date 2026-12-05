
"use client";

import Link from "next/link";
import { cn } from "@/lib/utils";

interface BrandProps {
  className?: string;
  linked?: boolean;
}

export function Brand({
  className,
  linked = true,
}: BrandProps) {
  const content = (
    <span className="inline-flex items-center gap-2.5">
      <span className="font-semibold tracking-tight">
        OpsPilot
      </span>
    </span>
  );

  if (!linked) {
    return (
      <div className={cn("inline-flex items-center gap-2.5", className)}>
        {content}
      </div>
    );
  }

  return (
    <Link
      href="/"
      aria-label="OpsPilot home"
      className={cn("inline-flex items-center gap-2.5", className)}
    >
      {content}
    </Link>
  );
}
