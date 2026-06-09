"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { LayoutDashboard, CheckCircle2 } from "lucide-react";
import { useEntityStore } from "@/lib/store";

const stages = [
  { id: 1, label: "Entity Onboarding", href: "/onboarding" },
  { id: 2, label: "Document Ingestion", href: "/ingestion" },
  { id: 3, label: "Data Extraction", href: "/extraction" },
  { id: 4, label: "Analysis & Report", href: "/analysis" },
];

export default function Sidebar() {
  const pathname = usePathname();
  const { entityName, currentStage } = useEntityStore();

  return (
    <aside className="flex h-screen w-[272px] flex-col bg-[var(--sidebar)] border-r border-[var(--sidebar-border)]">
      {/* Logo */}
      <div className="flex items-center gap-3 px-6 pt-7 pb-5">
        <img
          src="/logo-credex.png"
          alt="Credex"
          className="h-10 w-10 rounded-xl object-contain"
        />
        <span className="text-lg font-extrabold tracking-tight text-[var(--sidebar-foreground)]">
          Credex
        </span>
      </div>

      {/* Entity badge */}
      {entityName && (
        <div className="mx-4 mb-4 rounded-xl bg-emerald-900/50 border border-emerald-800 px-4 py-3">
          <p className="text-[10px] font-semibold uppercase tracking-widest text-emerald-400">
            Active Entity
          </p>
          <p className="mt-1 truncate text-sm font-bold text-[var(--sidebar-foreground)]">
            {entityName}
          </p>
        </div>
      )}

      {/* Navigation */}
      <nav className="sidebar-scroll flex-1 overflow-y-auto px-3 py-5">
        <p className="mb-3 px-3 text-[10px] font-semibold uppercase tracking-[0.08em] text-emerald-400">
          Workflow
        </p>
        <ul className="space-y-1">
          <li>
            <Link
              href="/dashboard"
              className={`flex items-center gap-3 rounded-xl px-3 py-2.5 transition-all ${
                pathname === "/dashboard"
                  ? "bg-emerald-700 text-white"
                  : "text-emerald-200 hover:bg-emerald-800 hover:text-white"
              }`}
            >
              <div
                className={`flex h-9 w-9 items-center justify-center rounded-lg transition-colors ${
                  pathname === "/dashboard"
                    ? "bg-emerald-500 text-white shadow-lg shadow-emerald-500/25"
                    : "bg-emerald-900 text-emerald-400"
                }`}
              >
                <LayoutDashboard className="h-4 w-4" />
              </div>
              <div>
                <span className="text-sm font-medium">Dashboard</span>
                <p className={`text-[11px] ${pathname === "/dashboard" ? "text-white/80" : "text-emerald-400"}`}>
                  All entities
                </p>
              </div>
            </Link>
          </li>
          {stages.map((stage) => {
            const isActive = pathname === stage.href;
            const isCompleted = stage.id < currentStage;

            return (
              <li key={stage.id}>
                <Link
                  href={stage.href}
                  className={`flex items-center gap-3 rounded-xl px-3 py-2.5 transition-all ${
                    isActive
                      ? "bg-emerald-700 text-white"
                      : "text-emerald-200 hover:bg-emerald-800 hover:text-white"
                  }`}
                >
                  <div
                    className={`flex h-9 w-9 items-center justify-center rounded-lg transition-colors ${
                      isActive
                        ? "bg-emerald-500 text-white shadow-lg shadow-emerald-500/25"
                        : isCompleted
                          ? "bg-emerald-800 text-emerald-300"
                          : "bg-emerald-900 text-emerald-400"
                    }`}
                  >
                    {isCompleted ? (
                      <CheckCircle2 className="h-4 w-4" />
                    ) : (
                      <span className="text-xs font-bold">{stage.id}</span>
                    )}
                  </div>
                  <span className="text-sm font-medium">{stage.label}</span>
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>
    </aside>
  );
}
