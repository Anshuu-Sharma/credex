"use client";

import { useState, useMemo } from "react";
import { toast } from "sonner";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Activity, Loader2, TrendingDown, TrendingUp, Minus, Plus, X, Search } from "lucide-react";
import { runStressTestBatch, type StressTestResponse, type StressScoreSnapshot, type StressScenarioPayload } from "@/lib/api";
import { cn } from "@/lib/utils";

const PRESET_SUGGESTIONS: { label: string; payload: StressScenarioPayload }[] = [
  { label: "Revenue -10%", payload: { scenario: "revenue_down", revenue_shock_pct: 10 } },
  { label: "Revenue -20%", payload: { scenario: "revenue_down", revenue_shock_pct: 20 } },
  { label: "Revenue -5%", payload: { scenario: "revenue_down", revenue_shock_pct: 5 } },
  { label: "Revenue -15%", payload: { scenario: "revenue_down", revenue_shock_pct: 15 } },
  { label: "Revenue -25%", payload: { scenario: "revenue_down", revenue_shock_pct: 25 } },
  { label: "Inflation +100 bps", payload: { scenario: "inflation_up", rate_increase_bps: 100 } },
  { label: "Inflation +50 bps", payload: { scenario: "inflation_up", rate_increase_bps: 50 } },
  { label: "Inflation +200 bps", payload: { scenario: "inflation_up", rate_increase_bps: 200 } },
];

function payloadToLabel(p: StressScenarioPayload): string {
  if (p.scenario === "revenue_down") return `Revenue -${p.revenue_shock_pct ?? 10}%`;
  return `Rate up ${p.rate_increase_bps ?? 100} bps`;
}

function parseCustomScenario(query: string): StressScenarioPayload | null {
  const q = query.trim().toLowerCase();
  const revenueMatch = q.match(/revenue\s*-?\s*(\d+)\s*%?/i) ?? q.match(/^(\d+)\s*%\s*rev/i);
  if (revenueMatch) {
    const pct = Math.min(100, Math.max(1, parseInt(revenueMatch[1], 10)));
    return { scenario: "revenue_down", revenue_shock_pct: pct };
  }
  const inflMatch = q.match(/inflation\s*\+\s*(\d+)\s*bps?/i) ?? q.match(/(\d+)\s*bps?/i) ?? q.match(/rate\s*\+\s*(\d+)/i);
  if (inflMatch) {
    const bps = Math.min(500, Math.max(10, parseInt(inflMatch[1], 10)));
    return { scenario: "inflation_up", rate_increase_bps: bps };
  }
  const numOnly = /^\d+$/.test(q) ? parseInt(q, 10) : null;
  if (numOnly != null && numOnly >= 1 && numOnly <= 100) {
    return { scenario: "revenue_down", revenue_shock_pct: Math.min(100, numOnly) };
  }
  return null;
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

interface AddedScenario {
  id: string;
  label: string;
  payload: StressScenarioPayload;
}

interface Props {
  entityId: number | string;
  baseScore: StressScoreSnapshot | null;
}

function ScenarioResultCard({ result }: { result: StressTestResponse }) {
  return (
    <>
      <div className="rounded-lg border border-amber-200 bg-amber-50/50 px-4 py-2 text-sm font-medium text-amber-900">
        Scenario: {result.scenario_label}
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Card className="rounded-xl border-[#E0DDD6]/60 overflow-hidden">
          <CardContent className="p-5">
            <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-2">Base</p>
            <p className="text-3xl font-bold text-[#1A1A1A]">{result.base.total_score}/100</p>
            <p className="text-sm text-muted-foreground mt-1">{result.base.rating}</p>
            {result.base.decision && (
              <span className={cn("inline-block mt-2 rounded-lg px-3 py-1 text-sm font-medium", decisionStyle(result.base.decision))}>
                {result.base.decision}
              </span>
            )}
          </CardContent>
        </Card>
        <Card className="rounded-xl border-2 border-amber-300 bg-amber-50/30 overflow-hidden">
          <CardContent className="p-5">
            <div className="flex items-center justify-between">
              <p className="text-xs font-semibold uppercase tracking-wider text-amber-800">Stressed</p>
              {result.base.total_score != null && result.stressed.total_score != null && (
                <span className={cn(
                  "text-sm font-bold",
                  (result.stressed.total_score - result.base.total_score) < 0 ? "text-red-600" : "text-emerald-600"
                )}>
                  {(result.stressed.total_score - result.base.total_score) >= 0 ? "+" : ""}
                  {(result.stressed.total_score - result.base.total_score).toFixed(1)} pts
                </span>
              )}
            </div>
            <p className="text-3xl font-bold text-[#1A1A1A]">{result.stressed.total_score}/100</p>
            <p className="text-sm text-muted-foreground mt-1">{result.stressed.rating}</p>
            {result.stressed.decision && (
              <span className={cn("inline-block mt-2 rounded-lg px-3 py-1 text-sm font-medium", decisionStyle(result.stressed.decision))}>
                {result.stressed.decision}
              </span>
            )}
          </CardContent>
        </Card>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card className="rounded-xl border-[#E0DDD6]/60">
          <CardContent className="p-5">
            <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-2">Debt servicing ability</p>
            <p className="text-xl font-bold text-[#1A1A1A]">{result.stressed.debt_servicing_ability.label}</p>
            <div className="mt-2 h-2 w-full rounded-full bg-muted overflow-hidden">
              <div
                className={cn(
                  "h-full rounded-full transition-all",
                  result.stressed.debt_servicing_ability.score >= 70 ? "bg-emerald-600" :
                  result.stressed.debt_servicing_ability.score >= 45 ? "bg-amber-500" : "bg-red-500"
                )}
                style={{ width: `${result.stressed.debt_servicing_ability.score}%` }}
              />
            </div>
            <p className="text-sm text-muted-foreground mt-2">Under stress, debt servicing would be {result.stressed.debt_servicing_ability.label.toLowerCase()}.</p>
          </CardContent>
        </Card>
        <Card className="rounded-xl border-[#E0DDD6]/60">
          <CardContent className="p-5">
            <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-2">Default probability</p>
            <p className="text-xl font-bold text-[#1A1A1A]">{result.stressed.default_probability.label}</p>
            <p className="text-sm text-muted-foreground mt-1">{result.stressed.default_probability.band}</p>
            <p className="text-sm text-muted-foreground mt-2">{result.stressed.default_probability.description}</p>
          </CardContent>
        </Card>
        <Card className="rounded-xl border-[#E0DDD6]/60">
          <CardContent className="p-5">
            <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-2">Loan recommendation</p>
            <p className="text-lg font-bold text-[#1A1A1A] mt-1">{result.stressed.rating}</p>
            {result.stressed.decision && (
              <span className={cn("inline-flex mt-2 rounded-lg px-3 py-1.5 text-sm font-medium", decisionStyle(result.stressed.decision))}>
                {result.stressed.decision}
              </span>
            )}
          </CardContent>
        </Card>
      </div>
      <div>
        <h4 className="text-sm font-semibold text-[#1A1A1A] mb-2">Key insights</h4>
        <div className="space-y-2">
          {result.key_insights.map((insight, i) => (
            <Card key={i} className={cn(
              "rounded-xl border-l-4",
              insight.direction === "worse" && "border-l-amber-500 bg-amber-50/30",
              insight.direction === "better" && "border-l-emerald-500 bg-emerald-50/30",
              insight.direction === "neutral" && "border-l-muted bg-muted/20"
            )}>
              <CardContent className="p-3 flex items-start gap-2">
                {insight.direction === "worse" && <TrendingDown className="h-4 w-4 shrink-0 text-amber-600" />}
                {insight.direction === "better" && <TrendingUp className="h-4 w-4 shrink-0 text-emerald-600" />}
                {insight.direction === "neutral" && <Minus className="h-4 w-4 shrink-0 text-muted-foreground" />}
                <div>
                  <p className="font-medium text-sm text-[#1A1A1A]">{insight.title}</p>
                  <p className="text-xs text-muted-foreground mt-0.5">{insight.detail}</p>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </>
  );
}

export function StressTestPanel({ entityId, baseScore }: Props) {
  const [searchQuery, setSearchQuery] = useState("");
  const [addedScenarios, setAddedScenarios] = useState<AddedScenario[]>([]);
  const [results, setResults] = useState<StressTestResponse[]>([]);
  const [cumulativeResult, setCumulativeResult] = useState<StressTestResponse | null>(null);
  const [loading, setLoading] = useState(false);

  const id = typeof entityId === "string" ? parseInt(entityId, 10) : entityId;

  const searchSuggestions = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    const fromPresets = q
      ? PRESET_SUGGESTIONS.filter((s) => s.label.toLowerCase().includes(q))
      : PRESET_SUGGESTIONS;
    const custom = parseCustomScenario(searchQuery);
    const list: { label: string; payload: StressScenarioPayload }[] = [...fromPresets];
    if (custom) {
      const label = payloadToLabel(custom);
      if (!list.some((s) => payloadToLabel(s.payload) === label)) list.unshift({ label, payload: custom });
    }
    return list;
  }, [searchQuery]);

  const addScenario = (payload: StressScenarioPayload) => {
    const label = payloadToLabel(payload);
    if (addedScenarios.some((s) => s.label === label)) {
      toast.info("Scenario already added");
      return;
    }
    setAddedScenarios((prev) => [
      ...prev,
      { id: `${payload.scenario}-${payload.revenue_shock_pct ?? payload.rate_increase_bps}-${Date.now()}`, label, payload },
    ]);
    setSearchQuery("");
  };

  const removeScenario = (scenarioId: string) => {
    setAddedScenarios((prev) => prev.filter((s) => s.id !== scenarioId));
  };

  const handleRun = async () => {
    if (Number.isNaN(id)) return;
    const toRun = addedScenarios.length > 0 ? addedScenarios : PRESET_SUGGESTIONS.slice(0, 3).map((s, i) => ({ id: `preset-${i}`, label: s.label, payload: s.payload }));
    setLoading(true);
    setResults([]);
    setCumulativeResult(null);
    try {
      const { results: list, cumulative } = await runStressTestBatch(id, toRun.map((s) => s.payload));
      setResults(list);
      setCumulativeResult(cumulative ?? null);
      toast.success(cumulative ? `Ran ${list.length} scenario(s) + cumulative` : `Ran ${list.length} scenario(s)`);
    } catch (e: any) {
      toast.error(e.message || "Stress test failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <p className="text-sm text-muted-foreground">
        Add one or more scenarios (search or type custom, e.g. &quot;Revenue -15%&quot; or &quot;Inflation +50 bps&quot;), then run the stress test to see debt servicing ability, default probability, and loan recommendation under stress.
      </p>

      <div className="space-y-2">
        <label className="text-sm font-medium text-[#1A1A1A]">Add scenarios</label>
        <div className="flex flex-wrap gap-2">
          <div className="relative flex-1 min-w-[200px]">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && searchSuggestions[0]) {
                  e.preventDefault();
                  addScenario(searchSuggestions[0].payload);
                }
              }}
              placeholder="Search or type (e.g. Revenue -15%, 50 bps)"
              className="w-full rounded-lg border border-[#E0DDD6]/60 bg-background pl-9 pr-3 py-2 text-sm placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-[#16613B]"
            />
          </div>
          <Button
            type="button"
            variant="outline"
            size="sm"
            onClick={() => searchSuggestions[0] && addScenario(searchSuggestions[0].payload)}
            className="border-[#16613B] text-[#16613B] hover:bg-[#16613B]/10"
          >
            <Plus className="h-4 w-4 mr-1" />
            Add
          </Button>
        </div>
        {searchQuery && (
          <div className="rounded-lg border border-[#E0DDD6]/60 bg-background shadow-sm overflow-hidden">
            {searchSuggestions.slice(0, 6).map((s, i) => (
              <button
                key={i}
                type="button"
                onClick={() => addScenario(s.payload)}
                className="w-full px-4 py-2 text-left text-sm hover:bg-muted/50 flex items-center justify-between"
              >
                <span>{s.label}</span>
                <Plus className="h-4 w-4 text-muted-foreground" />
              </button>
            ))}
            {searchSuggestions.length === 0 && (
              <p className="px-4 py-3 text-sm text-muted-foreground">Try &quot;Revenue -15%&quot; or &quot;100 bps&quot;</p>
            )}
          </div>
        )}
      </div>

      {addedScenarios.length > 0 && (
        <div className="space-y-2">
          <p className="text-sm font-medium text-[#1A1A1A]">Scenarios to run ({addedScenarios.length})</p>
          <div className="flex flex-wrap gap-2">
            {addedScenarios.map((s) => (
              <span
                key={s.id}
                className="inline-flex items-center gap-1.5 rounded-full bg-[#16613B]/10 text-[#16613B] px-3 py-1.5 text-sm font-medium"
              >
                {s.label}
                <button type="button" onClick={() => removeScenario(s.id)} className="hover:bg-[#16613B]/20 rounded-full p-0.5" aria-label="Remove">
                  <X className="h-3.5 w-3.5" />
                </button>
              </span>
            ))}
          </div>
        </div>
      )}

      <Button
        onClick={handleRun}
        disabled={loading}
        className="bg-[#16613B] hover:bg-[#124F30]"
      >
        {loading ? (
          <Loader2 className="h-4 w-4 animate-spin" />
        ) : (
          <Activity className="h-4 w-4 mr-1" />
        )}
        Run stress test {addedScenarios.length > 0 ? `(${addedScenarios.length} scenario${addedScenarios.length > 1 ? "s" : ""})` : "(3 presets)"}
      </Button>

      {baseScore?.total_score != null && results.length === 0 && !loading && (
        <Card className="rounded-xl border-[#E0DDD6]/60">
          <CardContent className="p-4">
            <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-2">Current (base)</p>
            <p className="text-2xl font-bold text-[#1A1A1A]">{baseScore.total_score}/100</p>
            <p className="text-sm text-muted-foreground">{baseScore.rating} — {baseScore.decision}</p>
          </CardContent>
        </Card>
      )}

      {(cumulativeResult || results.length > 0) && (
        <div className="space-y-8">
          <h3 className="text-lg font-semibold text-[#1A1A1A]">Results</h3>
          {cumulativeResult ? (
            <Card className="rounded-xl border-2 border-[#16613B]/40 bg-[#16613B]/5 overflow-hidden">
              <CardContent className="p-6 space-y-4">
                <div className="rounded-lg border border-[#16613B]/30 bg-[#16613B]/10 px-4 py-2 text-sm font-semibold text-[#16613B]">
                  {cumulativeResult.scenario_label}
                </div>
                <ScenarioResultCard result={cumulativeResult} />
              </CardContent>
            </Card>
          ) : (
            results.map((result, idx) => (
              <Card key={idx} className="rounded-xl border-[#E0DDD6]/60 overflow-hidden">
                <CardContent className="p-6 space-y-4">
                  <ScenarioResultCard result={result} />
                </CardContent>
              </Card>
            ))
          )}
        </div>
      )}
    </div>
  );
}
