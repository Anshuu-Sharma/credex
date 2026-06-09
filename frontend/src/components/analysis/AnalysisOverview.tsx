"use client";

import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Building2, MapPin, IndianRupee, CheckCircle2, Loader2, Target } from "lucide-react";
import { cn } from "@/lib/utils";

interface EntityData {
  company_name: string;
  sector?: string | null;
  loan_amount?: number | null;
  loan_type?: string | null;
  status?: string;
}

interface CreditScoreData {
  total_score: number;
  rating: string;
  decision: string;
  reasoning?: Record<string, string> | null;
  character_score?: number | null;
  capacity_score?: number | null;
  capital_score?: number | null;
  collateral_score?: number | null;
  conditions_score?: number | null;
}

interface AnalysisOverviewProps {
  entity: EntityData | null;
  score: CreditScoreData | null;
  onComputeScore: () => void;
  loading: boolean;
}

function decisionStyle(decision: string): string {
  if (!decision) return "bg-muted text-muted-foreground";
  if (decision === "Approve" || decision === "Approve with Monitoring")
    return "bg-emerald-600 text-white";
  if (decision === "Conditional Approval" || decision === "Refer to Committee")
    return "bg-amber-600 text-white";
  if (decision === "Decline") return "bg-red-600 text-white";
  return "bg-muted text-muted-foreground";
}

function barColor(pct: number): string {
  if (pct >= 75) return "bg-emerald-600";
  if (pct >= 55) return "bg-amber-500";
  return "bg-red-500";
}

const FIVE_CS = [
  { key: "character", label: "Character", weight: "20%" },
  { key: "capacity", label: "Capacity", weight: "25%" },
  { key: "capital", label: "Capital", weight: "20%" },
  { key: "collateral", label: "Collateral", weight: "20%" },
  { key: "conditions", label: "Conditions", weight: "15%" },
] as const;

export function AnalysisOverview({
  entity,
  score,
  onComputeScore,
  loading,
}: AnalysisOverviewProps) {
  const hasScore = !!score;

  return (
    <div className="space-y-6">
      {/* Top row: Entity | Risk Score | AI Recommendation */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* Entity */}
        <Card className="rounded-xl shadow-sm border-[#E0DDD6]/60 overflow-hidden">
          <CardContent className="p-5">
            <div className="flex items-start gap-3">
              <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-[#16613B] text-white">
                <Building2 className="h-6 w-6" />
              </div>
              <div className="min-w-0 flex-1">
                <h2 className="text-lg font-bold text-[#1A1A1A] truncate">
                  {entity?.company_name ?? "—"}
                </h2>
                <span
                  className={cn(
                    "inline-block mt-1.5 rounded-full px-2.5 py-0.5 text-xs font-medium",
                    hasScore ? "bg-emerald-100 text-emerald-800" : "bg-amber-100 text-amber-800"
                  )}
                >
                  {hasScore ? "SCORED" : "ACTIVE APPLICATION"}
                </span>
                <div className="mt-3 space-y-1.5 text-sm text-muted-foreground">
                  {entity?.sector && (
                    <div className="flex items-center gap-2">
                      <Building2 className="h-3.5 w-3.5 shrink-0" />
                      <span>{entity.sector}</span>
                    </div>
                  )}
                  <div className="flex items-center gap-2">
                    <MapPin className="h-3.5 w-3.5 shrink-0" />
                    <span>India</span>
                  </div>
                  {(entity?.loan_amount != null || entity?.loan_type) && (
                    <div className="flex items-center gap-2">
                      <IndianRupee className="h-3.5 w-3.5 shrink-0" />
                      <span>
                        Request: ₹{entity?.loan_amount ?? "—"} Cr
                        {entity?.loan_type ? ` (${entity.loan_type})` : ""}
                      </span>
                    </div>
                  )}
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Risk Score */}
        <Card className="rounded-xl shadow-sm border-[#E0DDD6]/60 overflow-hidden">
          <CardContent className="p-5 flex flex-col justify-center items-center min-h-[140px]">
            {hasScore ? (
              <>
                <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                  Risk Score
                </p>
                <p className="text-3xl font-extrabold text-[#16613B] mt-1">
                  {Math.round(score!.total_score)}/100
                </p>
                <p className="text-sm font-semibold text-[#1A1A1A] mt-0.5">
                  {score!.rating}
                </p>
              </>
            ) : (
              <>
                <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                  Risk Score
                </p>
                <p className="text-lg text-muted-foreground mt-1">—</p>
              </>
            )}
          </CardContent>
        </Card>

        {/* AI Recommendation */}
        <Card className="rounded-xl shadow-sm border-[#E0DDD6]/60 overflow-hidden">
          <CardContent className="p-5 flex flex-col min-h-[140px]">
            <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
              AI Recommendation
            </p>
            {hasScore ? (
              <>
                <div className={cn("mt-2 inline-flex items-center gap-2 rounded-lg px-3 py-1.5 w-fit", decisionStyle(score!.decision))}>
                  <CheckCircle2 className="h-4 w-4" />
                  <span className="font-bold">{score!.decision}</span>
                </div>
                {score!.reasoning && typeof score.reasoning === "object" && (
                  <p className="text-sm text-muted-foreground mt-3 line-clamp-3">
                    {Object.values(score.reasoning).filter(Boolean)[0] ?? "—"}
                  </p>
                )}
              </>
            ) : (
              <>
                <p className="text-sm text-muted-foreground mt-2">Compute score to see recommendation</p>
                <Button
                  size="sm"
                  className="mt-3 w-fit bg-[#16613B] hover:bg-[#124F30]"
                  onClick={onComputeScore}
                  disabled={loading}
                >
                  {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Target className="h-4 w-4 mr-1" />}
                  Compute Score
                </Button>
              </>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Risk Snapshot - Five Cs */}
      {hasScore && score!.reasoning && (
        <div>
          <h3 className="text-sm font-semibold text-[#1A1A1A] mb-3 flex items-center gap-2">
            <CheckCircle2 className="h-4 w-4 text-emerald-600" />
            Risk Snapshot
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
            {FIVE_CS.map(({ key, label, weight }) => {
              const val = (score as any)[`${key}_score`] ?? 0;
              const pct = typeof val === "number" ? Math.round(val) : 0;
              const summary = (score!.reasoning as Record<string, string>)?.[key] ?? "—";
              return (
                <Card key={key} className="rounded-xl shadow-sm border-[#E0DDD6]/60 overflow-hidden">
                  <CardContent className="p-4">
                    <div className="flex justify-between items-baseline mb-2">
                      <span className="text-sm font-semibold text-[#1A1A1A]">{label}</span>
                      <span className="text-sm font-bold text-[#16613B]">{pct}%</span>
                    </div>
                    <div className="w-full bg-muted rounded-full h-2 mb-3">
                      <div
                        className={cn("h-2 rounded-full transition-all", barColor(pct))}
                        style={{ width: `${Math.min(100, pct)}%` }}
                      />
                    </div>
                    <p className="text-xs text-muted-foreground line-clamp-3">{summary}</p>
                  </CardContent>
                </Card>
              );
            })}
          </div>
        </div>
      )}

      {/* When no score: prompt to compute */}
      {!hasScore && entity && (
        <Card className="rounded-xl shadow-sm border-dashed border-[#E0DDD6] bg-muted/30">
          <CardContent className="py-6 flex flex-col sm:flex-row items-center justify-between gap-4">
            <p className="text-sm text-muted-foreground text-center sm:text-left">
              Run research and cross-verification, then compute the credit score to see the full risk overview above.
            </p>
            <Button
              onClick={onComputeScore}
              disabled={loading}
              className="bg-[#16613B] hover:bg-[#124F30] shrink-0"
            >
              {loading ? <Loader2 className="h-4 w-4 animate-spin mr-1" /> : <Target className="h-4 w-4 mr-1" />}
              Compute Score
            </Button>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
