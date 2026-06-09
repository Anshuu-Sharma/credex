"use client";

import { useState, useEffect, useCallback } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from "@/components/ui/accordion";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogClose,
} from "@/components/ui/dialog";
import { Target, Loader2, Calendar, BarChart3, TrendingUp } from "lucide-react";
import { RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar, ResponsiveContainer, Legend } from "recharts";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer as RC2 } from "recharts";
import { AreaChart, Area, Line as AreaLine, XAxis as AX2, YAxis as AY2, CartesianGrid as CG2, Tooltip as T2, Legend as Leg2, ResponsiveContainer as RC3 } from "recharts";
import { getPeers, computeScoreCompare, getRevenueTrend, getCashFlowVelocity, type CompareScoreResponse, type PeerCandidate, type RevenueTrendPoint, type CashFlowVelocityPoint } from "@/lib/api";
import { cn } from "@/lib/utils";

const PERIOD_OPTIONS = [
  { value: "3m", label: "Last 3 Months" },
  { value: "6m", label: "Last 6 Months" },
  { value: "12m", label: "1 Year" },
];

interface Props {
  entityId: number | string;
  entityName?: string;
  score: any;
  compareResult: CompareScoreResponse | null;
  onCompareResult: (result: CompareScoreResponse | null) => void;
  onCompute: () => void;
  loading: boolean;
}

export function CreditScorePanel({ entityId, entityName, score, compareResult, onCompareResult, onCompute, loading }: Props) {
  const id = typeof entityId === "string" ? parseInt(entityId, 10) : entityId;
  const [comparisonMode, setComparisonMode] = useState<"industry" | "competitors">("industry");
  const [dateRange, setDateRange] = useState("6m");
  const [peers, setPeers] = useState<PeerCandidate[]>([]);
  const [peersLoading, setPeersLoading] = useState(false);
  const [selectedPeerIds, setSelectedPeerIds] = useState<number[]>([]);
  const [compareLoading, setCompareLoading] = useState(false);
  const [modalIndustry, setModalIndustry] = useState(false);
  const [modalCompetitors, setModalCompetitors] = useState(false);
  const [revenueTrend, setRevenueTrend] = useState<RevenueTrendPoint[]>([]);
  const [cashFlowVelocity, setCashFlowVelocity] = useState<CashFlowVelocityPoint[]>([]);
  const [chartsLoading, setChartsLoading] = useState(false);

  const fetchPeers = useCallback(async () => {
    if (Number.isNaN(id)) return;
    setPeersLoading(true);
    try {
      const list = await getPeers(id);
      setPeers(list);
      if (list.length === 0) setModalCompetitors(true);
    } catch {
      setPeers([]);
    } finally {
      setPeersLoading(false);
    }
  }, [id]);

  useEffect(() => {
    if (comparisonMode === "competitors" && !Number.isNaN(id)) fetchPeers();
  }, [comparisonMode, id, fetchPeers]);

  const fetchCharts = useCallback(async () => {
    if (Number.isNaN(id)) return;
    setChartsLoading(true);
    try {
      const [trendRes, velRes] = await Promise.all([
        getRevenueTrend(id, dateRange),
        getCashFlowVelocity(id, dateRange),
      ]);
      setRevenueTrend(trendRes.data || []);
      setCashFlowVelocity(velRes.data || []);
    } catch {
      setRevenueTrend([]);
      setCashFlowVelocity([]);
    } finally {
      setChartsLoading(false);
    }
  }, [id, dateRange]);

  useEffect(() => {
    if (!Number.isNaN(id)) fetchCharts();
  }, [id, fetchCharts]);

  const handleCompareIndustry = async () => {
    if (Number.isNaN(id)) return;
    setCompareLoading(true);
    onCompareResult(null);
    try {
      const result = await computeScoreCompare(id, { benchmark: "industry" });
      onCompareResult(result);
    } catch (e: any) {
      if (e?.status === 409 || e?.code === "NO_INDUSTRY_BENCHMARK") setModalIndustry(true);
    } finally {
      setCompareLoading(false);
    }
  };

  const handleCompareCompetitors = async () => {
    if (Number.isNaN(id) || selectedPeerIds.length === 0) return;
    setCompareLoading(true);
    onCompareResult(null);
    try {
      const result = await computeScoreCompare(id, {
        benchmark: "competitors",
        peer_ids: selectedPeerIds,
      });
      onCompareResult(result);
    } catch {
      setModalCompetitors(true);
    } finally {
      setCompareLoading(false);
    }
  };

  useEffect(() => {
    if (comparisonMode === "industry") handleCompareIndustry();
  }, [comparisonMode]);

  const togglePeer = (peerId: number) => {
    setSelectedPeerIds((prev) =>
      prev.includes(peerId) ? prev.filter((x) => x !== peerId) : [...prev, peerId]
    );
  };

  const displayScore = compareResult || score;
  const hasBenchmarkScores =
    compareResult &&
    compareResult.benchmark_capacity_score != null &&
    compareResult.benchmark_character_score != null;

  if (!score && !compareResult) {
    return (
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <p className="text-sm text-muted-foreground">Compute Five Cs credit score based on extracted data</p>
          <Button onClick={onCompute} disabled={loading}>
            {loading ? <Loader2 className="w-4 h-4 mr-1 animate-spin" /> : <Target className="w-4 h-4 mr-1" />}
            Compute Score
          </Button>
        </div>
        <Card className="rounded-xl shadow-sm shadow-black/[0.02]">
          <CardContent className="p-8 text-center">
            <Target className="w-12 h-12 mx-auto mb-4 text-muted-foreground" />
            <h3 className="text-lg font-semibold mb-1">No Score Computed</h3>
            <p className="text-muted-foreground">Run research and cross-verification first, then compute the credit score</p>
          </CardContent>
        </Card>
      </div>
    );
  }

  const radarEntity = [
    { subject: "Character", entity: displayScore?.character_score ?? 0, benchmark: compareResult?.benchmark_character_score ?? 0, fullMark: 100 },
    { subject: "Capacity", entity: displayScore?.capacity_score ?? 0, benchmark: compareResult?.benchmark_capacity_score ?? 0, fullMark: 100 },
    { subject: "Capital", entity: displayScore?.capital_score ?? 0, benchmark: compareResult?.benchmark_capital_score ?? 0, fullMark: 100 },
    { subject: "Collateral", entity: displayScore?.collateral_score ?? 0, benchmark: compareResult?.benchmark_collateral_score ?? 0, fullMark: 100 },
    { subject: "Conditions", entity: displayScore?.conditions_score ?? 0, benchmark: compareResult?.benchmark_conditions_score ?? 0, fullMark: 100 },
  ];

  const decisionColor = (decision: string) => {
    if (decision.includes("Approve") && !decision.includes("Conditional")) return "bg-green-600";
    if (decision.includes("Conditional") || decision.includes("Monitor")) return "bg-yellow-600";
    if (decision.includes("Refer")) return "bg-orange-600";
    return "bg-red-600";
  };

  return (
    <div className="space-y-6">
      {/* Top bar: date range + vs Industry | vs Competitors */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div className="flex flex-wrap items-center gap-4">
        <div className="flex items-center gap-2 rounded-lg border border-[#E0DDD6]/60 bg-background px-3 py-2">
          <Calendar className="h-4 w-4 text-[#16613B]" />
          <select
            value={dateRange}
            onChange={(e) => setDateRange(e.target.value)}
            className="bg-transparent text-sm font-medium text-[#16613B] outline-none"
          >
            {PERIOD_OPTIONS.map((o) => (
              <option key={o.value} value={o.value}>{o.label}</option>
            ))}
          </select>
        </div>
        <div className="flex rounded-lg border border-[#E0DDD6]/60 p-0.5 bg-muted/30">
          <button
            type="button"
            onClick={() => setComparisonMode("industry")}
            className={cn(
              "rounded-md px-4 py-2 text-sm font-medium transition-colors",
              comparisonMode === "industry"
                ? "bg-[#16613B] text-white"
                : "text-[#16613B] hover:bg-muted"
            )}
          >
            vs Industry
          </button>
          <button
            type="button"
            onClick={() => setComparisonMode("competitors")}
            className={cn(
              "rounded-md px-4 py-2 text-sm font-medium transition-colors",
              comparisonMode === "competitors"
                ? "bg-[#16613B] text-white"
                : "text-[#16613B] hover:bg-muted"
            )}
          >
            vs Competitors
          </button>
        </div>
        </div>
        <Button onClick={onCompute} disabled={loading} variant="outline" size="sm">
          {loading ? <Loader2 className="h-4 w-4 mr-1 animate-spin" /> : <Target className="h-4 w-4 mr-1" />}
          Recompute score
        </Button>
      </div>

      {/* Vs Competitors: peer selector */}
      {comparisonMode === "competitors" && (
        <Card className="rounded-xl shadow-sm border-[#E0DDD6]/60">
          <CardHeader>
            <CardTitle className="text-base">Select competitors to compare</CardTitle>
            <p className="text-sm text-muted-foreground">Choose at least one peer from your sector</p>
          </CardHeader>
          <CardContent className="space-y-4">
            {peersLoading ? (
              <p className="text-sm text-muted-foreground flex items-center gap-2">
                <Loader2 className="h-4 w-4 animate-spin" /> Loading peers…
              </p>
            ) : peers.length === 0 ? (
              <p className="text-sm text-muted-foreground">No other entities in this sector with data.</p>
            ) : (
              <div className="flex flex-wrap gap-3">
                {peers.map((p) => (
                  <label
                    key={p.id}
                    className="flex items-center gap-2 rounded-lg border border-[#E0DDD6]/60 px-3 py-2 cursor-pointer hover:bg-muted/50"
                  >
                    <input
                      type="checkbox"
                      checked={selectedPeerIds.includes(p.id)}
                      onChange={() => togglePeer(p.id)}
                      className="rounded border-[#16613B]"
                    />
                    <span className="text-sm font-medium">{p.company_name}</span>
                  </label>
                ))}
              </div>
            )}
            {comparisonMode === "competitors" && (
              <Button
                onClick={handleCompareCompetitors}
                disabled={compareLoading || selectedPeerIds.length === 0}
                className="bg-[#16613B] hover:bg-[#124F30]"
              >
                {compareLoading ? <Loader2 className="h-4 w-4 mr-1 animate-spin" /> : <Target className="h-4 w-4 mr-1" />}
                Compare
              </Button>
            )}
            {selectedPeerIds.length === 0 && peers.length > 0 && (
              <p className="text-sm text-amber-600">Select at least one competitor to compare.</p>
            )}
          </CardContent>
        </Card>
      )}

      {/* Industry: auto-compare on tab switch; show Compare button to retry */}
      {comparisonMode === "industry" && (
        <div className="flex items-center gap-2">
          <Button
            onClick={handleCompareIndustry}
            disabled={compareLoading}
            variant="outline"
            size="sm"
          >
            {compareLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
            Refresh comparison
          </Button>
          {compareResult?.benchmark_label && (
            <span className="text-sm text-muted-foreground">({compareResult.benchmark_label})</span>
          )}
        </div>
      )}

      {compareResult?.peer_summary && compareResult.peer_summary.length > 0 && (
        <p className="text-sm text-muted-foreground">
          Compared with: {compareResult.peer_summary.map((p) => p.company_name).join(", ")}
        </p>
      )}

      {/* Credit Rating - full width row on top only */}
      {displayScore && (
        <Card className="overflow-hidden rounded-xl shadow-sm border-[#E0DDD6]/60">
          <div className={`${decisionColor(displayScore.decision)} text-white p-4 flex items-center justify-between`}>
            <div>
              <h2 className="text-2xl font-bold">{displayScore.rating}</h2>
              <p className="text-white/80">Credit Rating</p>
            </div>
            <div className="text-right">
              <h2 className="text-2xl font-bold">{displayScore.total_score}/100</h2>
              <p className="text-white/80">{displayScore.decision}</p>
            </div>
          </div>
        </Card>
      )}

      {/* 2x2 grid: Radar | Score Rationale, Revenue Trend | Cash Flow Velocity */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Five Cs Radar - top left */}
        <Card className="rounded-xl shadow-sm border-[#E0DDD6]/60">
          <CardHeader>
            <CardTitle>Five Cs Radar</CardTitle>
            {compareResult?.benchmark_label && (
              <p className="text-sm text-muted-foreground">{compareResult.benchmark_label}</p>
            )}
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <RadarChart data={radarEntity}>
                <PolarGrid />
                <PolarAngleAxis dataKey="subject" tick={{ fontSize: 12 }} />
                <PolarRadiusAxis angle={90} domain={[0, 100]} tick={{ fontSize: 10 }} />
                <Radar
                  name={entityName || "Entity"}
                  dataKey="entity"
                  stroke="#16613B"
                  fill="#16613B"
                  fillOpacity={0.2}
                  strokeWidth={2}
                />
                {hasBenchmarkScores && (
                  <Radar
                    name={compareResult.benchmark_label || "Benchmark"}
                    dataKey="benchmark"
                    stroke="#94a382"
                    fill="#94a382"
                    fillOpacity={0.15}
                    strokeWidth={2}
                  />
                )}
                <Legend />
              </RadarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* Score Rationale - bottom left */}
        {displayScore?.reasoning && (
          <Card className="rounded-xl shadow-sm border-[#E0DDD6]/60">
            <CardHeader><CardTitle>Score Rationale</CardTitle></CardHeader>
            <CardContent>
              <Accordion>
                {Object.entries(displayScore.reasoning as Record<string, string>).map(([key, value]) => (
                  <AccordionItem key={key} value={key}>
                    <AccordionTrigger className="capitalize">{key}</AccordionTrigger>
                    <AccordionContent>
                      <p className="text-sm text-muted-foreground">{value}</p>
                    </AccordionContent>
                  </AccordionItem>
                ))}
              </Accordion>
            </CardContent>
          </Card>
        )}

        {/* Revenue Trend - bottom right */}
        <Card className="rounded-xl shadow-sm border-[#E0DDD6]/60">
          <CardHeader className="flex flex-row items-center gap-2">
            <TrendingUp className="h-5 w-5 text-[#16613B]" />
            <CardTitle>Revenue Trend</CardTitle>
          </CardHeader>
          <CardContent>
            {chartsLoading ? (
              <div className="h-[240px] flex items-center justify-center text-muted-foreground">
                <Loader2 className="h-8 w-8 animate-spin" />
              </div>
            ) : revenueTrend.length > 0 ? (
              <RC2 width="100%" height={240}>
                <LineChart data={revenueTrend} margin={{ top: 5, right: 5, left: 0, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E0DDD6" />
                  <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Legend />
                  <Line type="monotone" dataKey="revenue" stroke="#16613B" strokeWidth={2} dot={{ fill: "#16613B" }} name={entityName || "Entity"} />
                  <Line type="monotone" dataKey="industry_revenue" stroke="#94a382" strokeWidth={2} strokeDasharray="5 5" dot={{ fill: "#94a382" }} name="Industry benchmark" />
                </LineChart>
              </RC2>
            ) : (
              <p className="text-sm text-muted-foreground py-8 text-center">No revenue trend data</p>
            )}
          </CardContent>
        </Card>

        {/* Cash Flow Velocity - bottom right */}
        <Card className="rounded-xl shadow-sm border-[#E0DDD6]/60">
          <CardHeader className="flex flex-row items-center gap-2">
            <BarChart3 className="h-5 w-5 text-[#16613B]" />
            <CardTitle>Cash Flow Velocity</CardTitle>
          </CardHeader>
          <CardContent>
            {chartsLoading ? (
              <div className="h-[240px] flex items-center justify-center text-muted-foreground">
                <Loader2 className="h-8 w-8 animate-spin" />
              </div>
            ) : cashFlowVelocity.length > 0 ? (
              <RC3 width="100%" height={240}>
                <AreaChart data={cashFlowVelocity} margin={{ top: 5, right: 5, left: 0, bottom: 5 }}>
                  <defs>
                    <linearGradient id="velGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#16613B" stopOpacity={0.3} />
                      <stop offset="100%" stopColor="#16613B" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CG2 strokeDasharray="3 3" stroke="#E0DDD6" />
                  <AX2 dataKey="month" tick={{ fontSize: 11 }} />
                  <AY2 tick={{ fontSize: 11 }} />
                  <T2 />
                  <Leg2 />
                  <Area type="monotone" dataKey="velocity" stroke="#16613B" fill="url(#velGrad)" strokeWidth={2} name={entityName || "Entity"} />
                  <AreaLine type="monotone" dataKey="industry_velocity" stroke="#94a382" strokeWidth={2} strokeDasharray="5 5" dot={{ fill: "#94a382" }} name="Industry benchmark" />
                </AreaChart>
              </RC3>
            ) : (
              <p className="text-sm text-muted-foreground py-8 text-center">No cash flow velocity data</p>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Modals */}
      <Dialog open={modalIndustry} onOpenChange={setModalIndustry}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Industry comparison not available</DialogTitle>
          </DialogHeader>
          <p className="text-sm text-muted-foreground">
            Add more entities in this sector to see industry comparison.
          </p>
          <DialogClose>
            <Button variant="outline">Close</Button>
          </DialogClose>
        </DialogContent>
      </Dialog>
      <Dialog open={modalCompetitors} onOpenChange={setModalCompetitors}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Comparison not available</DialogTitle>
          </DialogHeader>
          <p className="text-sm text-muted-foreground">
            No other entities in this sector with data. Add more entities to compare.
          </p>
          <DialogClose>
            <Button variant="outline">Close</Button>
          </DialogClose>
        </DialogContent>
      </Dialog>
    </div>
  );
}
