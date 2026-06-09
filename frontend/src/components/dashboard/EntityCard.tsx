"use client";

import { useRouter } from "next/navigation";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { useEntityStore } from "@/lib/store";
import type { DashboardEntity } from "@/lib/api";
import { ChevronRight, Building2 } from "lucide-react";
import { cn } from "@/lib/utils";

function getRouteForStatus(status: string): string {
  if (status === "onboarding" || status === "ingestion") return "/ingestion";
  if (status === "extraction") return "/extraction";
  return "/analysis";
}

function getStageForStatus(status: string): number {
  if (status === "onboarding" || status === "ingestion") return 2;
  if (status === "extraction") return 3;
  return 4;
}

function getStatusLabel(status: string): string {
  const labels: Record<string, string> = {
    onboarding: "Onboarding complete",
    ingestion: "Document ingestion",
    extraction: "Extraction",
    analysis: "Analysis",
    completed: "Completed",
  };
  return labels[status] || status;
}

function getDecisionColor(decision: string): string {
  if (!decision) return "text-muted-foreground";
  if (decision === "Approve" || decision === "Approve with Monitoring")
    return "text-emerald-700 font-bold";
  if (decision === "Conditional Approval" || decision === "Refer to Committee")
    return "text-amber-700 font-bold";
  if (decision === "Decline") return "text-red-700 font-bold";
  return "text-muted-foreground font-semibold";
}

interface EntityCardProps {
  entity: DashboardEntity;
}

export function EntityCard({ entity }: EntityCardProps) {
  const router = useRouter();
  const { setEntity, setStage } = useEntityStore();
  const hasScore = !!entity.credit_score;
  const cs = entity.credit_score;
  const highlights = entity.extraction_highlights;

  const handleResume = (e?: React.MouseEvent) => {
    e?.stopPropagation();
    setEntity(entity.id, entity.company_name);
    setStage(getStageForStatus(entity.status));
    router.push(getRouteForStatus(entity.status));
  };

  const cardContent = (
    <>
      {hasScore ? (
        <>
          <CardHeader className="pb-2">
            <div className="flex items-baseline justify-between gap-2 flex-wrap">
              <span className="text-2xl font-extrabold text-[#1A1A1A]">
                {cs?.total_score != null ? `${Math.round(cs.total_score)}/100` : "—"}
              </span>
              <span className="text-lg font-bold text-[#16613B]">
                {cs?.rating ?? "—"}
              </span>
            </div>
            <p className={cn("text-sm mt-1", getDecisionColor(cs?.decision ?? ""))}>
              {cs?.decision ?? "—"}
            </p>
          </CardHeader>
          <CardContent className="space-y-2 pt-0">
            <div className="flex items-center gap-2">
              <Building2 className="h-4 w-4 text-muted-foreground shrink-0" />
              <p className="font-semibold text-[#1A1A1A] truncate">{entity.company_name}</p>
            </div>
            {entity.sector && (
              <p className="text-xs text-muted-foreground">{entity.sector}</p>
            )}
            <div className="flex flex-wrap gap-x-3 gap-y-0 text-xs text-muted-foreground">
              {entity.loan_type && <span>{entity.loan_type}</span>}
              {entity.loan_amount != null && (
                <span>₹{entity.loan_amount} Cr</span>
              )}
              {entity.loan_tenure_months != null && (
                <span>{entity.loan_tenure_months} mo</span>
              )}
            </div>
            {highlights && (highlights.revenue != null || highlights.net_worth != null) && (
              <p className="text-xs text-muted-foreground">
                {highlights.revenue != null && `Revenue ₹${highlights.revenue} Cr`}
                {highlights.revenue != null && highlights.net_worth != null && " • "}
                {highlights.net_worth != null && `Net worth ₹${highlights.net_worth} Cr`}
              </p>
            )}
            {cs && (
              <div className="flex flex-wrap gap-2 pt-1 text-[10px] text-muted-foreground">
                <span>C1:{cs.character_score != null ? Math.round(cs.character_score) : "—"}</span>
                <span>C2:{cs.capacity_score != null ? Math.round(cs.capacity_score) : "—"}</span>
                <span>C3:{cs.capital_score != null ? Math.round(cs.capital_score) : "—"}</span>
                <span>C4:{cs.collateral_score != null ? Math.round(cs.collateral_score) : "—"}</span>
                <span>C5:{cs.conditions_score != null ? Math.round(cs.conditions_score) : "—"}</span>
              </div>
            )}
            {entity.report_snippet && (
              <p className="text-xs text-muted-foreground line-clamp-2 pt-0.5">
                {entity.report_snippet}
              </p>
            )}
          </CardContent>
        </>
      ) : (
        <>
          <CardHeader className="pb-2">
            <p className="text-xs font-semibold uppercase tracking-wide text-amber-600">
              Assessment in progress
            </p>
            <div className="flex items-center gap-2 mt-1">
              <Building2 className="h-4 w-4 text-muted-foreground shrink-0" />
              <p className="font-semibold text-[#1A1A1A] truncate">{entity.company_name}</p>
            </div>
            <p className="text-xs text-muted-foreground">{getStatusLabel(entity.status)}</p>
          </CardHeader>
          <CardContent className="space-y-2 pt-0">
            {entity.sector && (
              <p className="text-xs text-muted-foreground">{entity.sector}</p>
            )}
            <div className="flex flex-wrap gap-x-3 gap-y-0 text-xs text-muted-foreground">
              {entity.loan_type && <span>{entity.loan_type}</span>}
              {entity.loan_amount != null && (
                <span>₹{entity.loan_amount} Cr</span>
              )}
            </div>
            <Button
              size="sm"
              className="mt-3 w-full"
              onClick={handleResume}
            >
              Continue
              <ChevronRight className="h-4 w-4 ml-1" />
            </Button>
          </CardContent>
        </>
      )}
    </>
  );

  if (hasScore) {
    return (
      <Card
        className="cursor-pointer transition-all hover:shadow-md hover:ring-2 hover:ring-[#16613B]/20"
        onClick={handleResume}
      >
        {cardContent}
      </Card>
    );
  }

  return <Card>{cardContent}</Card>;
}
