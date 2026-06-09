"use client";

import { CheckCircle2 } from "lucide-react";
import { useEntityStore } from "@/lib/store";

const stages = [
  { id: 1, label: "Entity Onboarding" },
  { id: 2, label: "Document Ingestion" },
  { id: 3, label: "Data Extraction" },
  { id: 4, label: "Analysis & Report" },
];

export default function StageIndicator() {
  const { currentStage } = useEntityStore();

  return (
    <div className="flex items-center gap-2 rounded-xl border border-[var(--border)] bg-white px-5 py-3.5 shadow-sm shadow-black/[0.02]">
      {stages.map((stage, index) => {
        const isActive = stage.id === currentStage;
        const isCompleted = stage.id < currentStage;

        return (
          <div key={stage.id} className="flex items-center">
            <div className="flex items-center gap-2">
              <div
                className={`flex h-7 w-7 items-center justify-center rounded-full text-xs font-bold transition-colors ${
                  isCompleted
                    ? "bg-emerald-100 text-emerald-700"
                    : isActive
                      ? "bg-[var(--emerald)] text-white shadow-md shadow-emerald-600/20"
                      : "bg-[var(--muted)] text-[var(--muted-foreground)]"
                }`}
              >
                {isCompleted ? (
                  <CheckCircle2 className="h-4 w-4" />
                ) : (
                  stage.id
                )}
              </div>
              <span
                className={`hidden text-sm font-medium sm:inline ${
                  isActive
                    ? "text-[var(--emerald)]"
                    : isCompleted
                      ? "text-emerald-700"
                      : "text-[var(--muted-foreground)]"
                }`}
              >
                {stage.label}
              </span>
            </div>

            {index < stages.length - 1 && (
              <div
                className={`mx-3 h-0.5 w-8 rounded-full transition-colors ${
                  stage.id < currentStage
                    ? "bg-emerald-400"
                    : "bg-[var(--border)]"
                }`}
              />
            )}
          </div>
        );
      })}
    </div>
  );
}
