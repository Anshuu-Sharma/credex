"use client";

import { useState, useEffect, useMemo } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { useEntityStore } from "@/lib/store";
import { getDashboardEntities, type DashboardEntity } from "@/lib/api";
import { EntityCard } from "@/components/dashboard/EntityCard";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { PlusCircle, LayoutDashboard, Inbox, TrendingUp, ShieldAlert, CheckCircle, BarChart2, Search, X, FileText, Clock } from "lucide-react";
import { CredexLogo } from "@/components/CredexLogo";
import { PieChart, Pie, Cell, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip } from "recharts";
import { cn } from "@/lib/utils";

const FILTER_ALL = "all";
const FILTER_IN_PROGRESS = "in_progress";
const DECISION_OPTIONS = [
  "Approve",
  "Approve with Monitoring",
  "Conditional Approval",
  "Refer to Committee",
  "Decline",
];

function filterEntities(entities: DashboardEntity[], filter: string, searchQuery: string): DashboardEntity[] {
  let out = entities;
  if (filter !== FILTER_ALL) {
    if (filter === FILTER_IN_PROGRESS) out = out.filter((e) => !e.credit_score);
    else out = out.filter((e) => e.credit_score?.decision === filter);
  }
  if (searchQuery.trim()) {
    const q = searchQuery.trim().toLowerCase();
    out = out.filter(
      (e) =>
        (e.company_name && e.company_name.toLowerCase().includes(q)) ||
        (e.sector && e.sector.toLowerCase().includes(q)) ||
        (e.loan_type && e.loan_type.toLowerCase().includes(q))
    );
  }
  return out;
}

function computeKPIs(entities: DashboardEntity[]) {
  const scored = entities.filter((e) => e.credit_score != null);
  const totalExposure = scored.reduce((sum, e) => sum + (e.loan_amount ?? 0), 0);
  const highRiskCount = scored.filter(
    (e) =>
      (e.credit_score!.total_score != null && e.credit_score!.total_score < 55) ||
      e.credit_score!.decision === "Decline" ||
      e.credit_score!.decision === "Refer to Committee"
  ).length;
  const approvedCount = scored.filter(
    (e) =>
      e.credit_score!.decision === "Approve" || e.credit_score!.decision === "Approve with Monitoring"
  ).length;
  const approvalRate = scored.length ? Math.round((approvedCount / scored.length) * 100) : null;
  const avgRiskScore =
    scored.length && scored.every((e) => e.credit_score!.total_score != null)
      ? Math.round(
          scored.reduce((s, e) => s + (e.credit_score!.total_score ?? 0), 0) / scored.length
        )
      : null;
  const inProgress = entities.filter((e) => !e.credit_score).length;
  return {
    totalExposure,
    highRiskCount,
    approvalRate,
    avgRiskScore,
    scoredCount: scored.length,
    totalApplications: entities.length,
    inProgress,
  };
}

function getRiskDistribution(entities: DashboardEntity[]) {
  const low = entities.filter((e) => e.credit_score && (e.credit_score.total_score ?? 0) >= 75).length;
  const medium = entities.filter(
    (e) => e.credit_score && (e.credit_score.total_score ?? 0) >= 55 && (e.credit_score.total_score ?? 0) < 75
  ).length;
  const high = entities.filter(
    (e) => e.credit_score && (e.credit_score.total_score ?? 0) < 55
  ).length;
  const notScored = entities.filter((e) => !e.credit_score).length;
  return [
    { name: "Low risk", value: low, fill: "var(--chart-1)" },
    { name: "Medium risk", value: medium, fill: "var(--chart-2)" },
    { name: "High risk", value: high, fill: "var(--chart-3)" },
    { name: "Not scored", value: notScored, fill: "hsl(var(--muted))" },
  ].filter((d) => d.value > 0);
}

function getSectorConcentration(entities: DashboardEntity[]) {
  const bySector: Record<string, number> = {};
  for (const e of entities) {
    const s = (e.sector && e.sector.trim()) || "Unspecified";
    bySector[s] = (bySector[s] ?? 0) + 1;
  }
  return Object.entries(bySector)
    .map(([name, count]) => ({ name, count }))
    .sort((a, b) => b.count - a.count)
    .slice(0, 8);
}

function getDecisionMix(entities: DashboardEntity[]) {
  const buckets: Record<string, number> = {
    "Approve": 0,
    "Approve with Monitoring": 0,
    "Conditional Approval": 0,
    "Refer to Committee": 0,
    "Decline": 0,
    "In progress": 0,
  };
  for (const e of entities) {
    if (!e.credit_score) {
      buckets["In progress"]++;
    } else {
      const d = e.credit_score.decision || "In progress";
      buckets[d] = (buckets[d] ?? 0) + 1;
    }
  }
  const colors: Record<string, string> = {
    "Approve": "var(--chart-1)",
    "Approve with Monitoring": "var(--chart-5)",
    "Conditional Approval": "var(--chart-2)",
    "Refer to Committee": "var(--chart-3)",
    "Decline": "var(--chart-4)",
    "In progress": "hsl(var(--muted))",
  };
  return Object.entries(buckets)
    .filter(([, v]) => v > 0)
    .map(([name, value]) => ({ name, value, fill: colors[name] ?? "hsl(var(--muted))" }));
}

function getExposureBySector(entities: DashboardEntity[]) {
  const bySector: Record<string, number> = {};
  for (const e of entities) {
    const s = (e.sector && e.sector.trim()) || "Unspecified";
    bySector[s] = (bySector[s] ?? 0) + (e.loan_amount ?? 0);
  }
  return Object.entries(bySector)
    .map(([name, exposure]) => ({ name, exposure: Math.round(exposure * 10) / 10 }))
    .sort((a, b) => b.exposure - a.exposure)
    .slice(0, 8);
}

export default function DashboardPage() {
  const router = useRouter();
  const { reset } = useEntityStore();
  const [entities, setEntities] = useState<DashboardEntity[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState(FILTER_ALL);
  const [searchQuery, setSearchQuery] = useState("");

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const data = await getDashboardEntities();
        if (!cancelled) setEntities(data);
      } catch (e) {
        if (!cancelled) setEntities([]);
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    load();
    return () => {
      cancelled = true;
    };
  }, []);

  const filtered = filterEntities(entities, filter, searchQuery);
  const kpis = useMemo(() => computeKPIs(entities), [entities]);
  const riskData = useMemo(() => getRiskDistribution(entities), [entities]);
  const sectorData = useMemo(() => getSectorConcentration(entities), [entities]);
  const decisionData = useMemo(() => getDecisionMix(entities), [entities]);
  const exposureBySectorData = useMemo(() => getExposureBySector(entities), [entities]);

  const handleNewAssessment = () => {
    reset();
    router.push("/onboarding");
  };

  return (
    <div className="min-h-screen bg-[#F8F7F4]">
      {/* Standalone header - no sidebar */}
      <header className="sticky top-0 z-10 border-b border-[#E0DDD6]/60 bg-[#F8F7F4]/95 backdrop-blur-sm">
        <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
          <Link
            href="/dashboard"
            className="flex items-center gap-2.5 text-[#1A1A1A] hover:opacity-90"
          >
            <div className="flex h-9 w-9 items-center justify-center rounded-lg overflow-hidden">
              <CredexLogo className="h-9 w-9 object-contain" />
            </div>
            <span className="text-lg font-bold tracking-tight">Credex</span>
          </Link>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-4 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-[#16613B] text-white">
              <LayoutDashboard className="h-4 w-4" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-[#1A1A1A]">Dashboard</h1>
              <p className="text-xs text-muted-foreground">
                {entities.length} {entities.length === 1 ? "entity" : "entities"} •{" "}
                {entities.filter((e) => e.credit_score).length} with score
              </p>
            </div>
          </div>
          <Button
            onClick={handleNewAssessment}
            className="bg-[#16613B] hover:bg-[#124F30] text-white"
          >
            <PlusCircle className="h-4 w-4 mr-2" />
            New Assessment
          </Button>
        </div>

        {/* KPI row - 6 cards */}
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
          <Card className="rounded-xl border-[#E0DDD6]/60 overflow-hidden">
            <CardContent className="p-4">
              <div className="flex items-center justify-between">
                <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Total Exposure</p>
                <TrendingUp className="h-4 w-4 text-[#16613B]" />
              </div>
              <p className="text-xl font-bold text-[#1A1A1A] mt-0.5">
                ₹{loading ? "—" : kpis.totalExposure.toFixed(1)} Cr
              </p>
            </CardContent>
          </Card>
          <Card className="rounded-xl border-[#E0DDD6]/60 overflow-hidden">
            <CardContent className="p-4">
              <div className="flex items-center justify-between">
                <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">High Risk</p>
                <ShieldAlert className="h-4 w-4 text-amber-600" />
              </div>
              <p className="text-xl font-bold text-[#1A1A1A] mt-0.5">
                {loading ? "—" : kpis.highRiskCount}
              </p>
            </CardContent>
          </Card>
          <Card className="rounded-xl border-[#E0DDD6]/60 overflow-hidden">
            <CardContent className="p-4">
              <div className="flex items-center justify-between">
                <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Approval Rate</p>
                <CheckCircle className="h-4 w-4 text-[#16613B]" />
              </div>
              <p className="text-xl font-bold text-[#1A1A1A] mt-0.5">
                {loading ? "—" : kpis.approvalRate != null ? `${kpis.approvalRate}%` : "—"}
              </p>
            </CardContent>
          </Card>
          <Card className="rounded-xl border-[#E0DDD6]/60 overflow-hidden">
            <CardContent className="p-4">
              <div className="flex items-center justify-between">
                <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Avg Risk Score</p>
                <BarChart2 className="h-4 w-4 text-[#16613B]" />
              </div>
              <p className="text-xl font-bold text-[#1A1A1A] mt-0.5">
                {loading ? "—" : kpis.avgRiskScore ?? "—"}
              </p>
            </CardContent>
          </Card>
          <Card className="rounded-xl border-[#E0DDD6]/60 overflow-hidden">
            <CardContent className="p-4">
              <div className="flex items-center justify-between">
                <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Total Applications</p>
                <FileText className="h-4 w-4 text-[#16613B]" />
              </div>
              <p className="text-xl font-bold text-[#1A1A1A] mt-0.5">
                {loading ? "—" : kpis.totalApplications}
              </p>
            </CardContent>
          </Card>
          <Card className="rounded-xl border-[#E0DDD6]/60 overflow-hidden">
            <CardContent className="p-4">
              <div className="flex items-center justify-between">
                <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">In Progress</p>
                <Clock className="h-4 w-4 text-amber-600" />
              </div>
              <p className="text-xl font-bold text-[#1A1A1A] mt-0.5">
                {loading ? "—" : kpis.inProgress}
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Charts row - all 4 in one line */}
        {!loading && entities.length > 0 && (
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-3">
            <Card className="rounded-xl border-[#E0DDD6]/60 overflow-hidden">
              <CardContent className="p-3">
                <h3 className="text-xs font-semibold text-[#1A1A1A] mb-2">Risk Distribution</h3>
                {riskData.length > 0 ? (
                  <div className="h-[180px]">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={riskData}
                          dataKey="value"
                          nameKey="name"
                          cx="50%"
                          cy="50%"
                          innerRadius={44}
                          outerRadius={64}
                          paddingAngle={2}
                          label={({ name, value }) => `${name}: ${value}`}
                        >
                          {riskData.map((entry, i) => (
                            <Cell key={i} fill={entry.fill} />
                          ))}
                        </Pie>
                        <Tooltip />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                ) : (
                  <p className="text-xs text-muted-foreground py-6 text-center">No data</p>
                )}
              </CardContent>
            </Card>
            <Card className="rounded-xl border-[#E0DDD6]/60 overflow-hidden">
              <CardContent className="p-3">
                <h3 className="text-xs font-semibold text-[#1A1A1A] mb-2">Sector Concentration</h3>
                {sectorData.length > 0 ? (
                  <div className="h-[180px]">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={sectorData} margin={{ top: 4, right: 4, left: -8, bottom: 0 }}>
                        <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
                        <XAxis dataKey="name" tick={{ fontSize: 10 }} />
                        <YAxis allowDecimals={false} tick={{ fontSize: 10 }} width={24} />
                        <Tooltip />
                        <Bar dataKey="count" fill="var(--chart-1)" name="Count" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                ) : (
                  <p className="text-xs text-muted-foreground py-6 text-center">No data</p>
                )}
              </CardContent>
            </Card>
            <Card className="rounded-xl border-[#E0DDD6]/60 overflow-hidden">
              <CardContent className="p-3">
                <h3 className="text-xs font-semibold text-[#1A1A1A] mb-2">Decision Mix</h3>
                {decisionData.length > 0 ? (
                  <div className="h-[180px]">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={decisionData}
                          dataKey="value"
                          nameKey="name"
                          cx="50%"
                          cy="50%"
                          innerRadius={44}
                          outerRadius={64}
                          paddingAngle={2}
                          label={({ name, value }) => `${name}: ${value}`}
                        >
                          {decisionData.map((entry, i) => (
                            <Cell key={i} fill={entry.fill} />
                          ))}
                        </Pie>
                        <Tooltip />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                ) : (
                  <p className="text-xs text-muted-foreground py-6 text-center">No data</p>
                )}
              </CardContent>
            </Card>
            <Card className="rounded-xl border-[#E0DDD6]/60 overflow-hidden">
              <CardContent className="p-3">
                <h3 className="text-xs font-semibold text-[#1A1A1A] mb-2">Exposure by Sector (₹ Cr)</h3>
                {exposureBySectorData.length > 0 ? (
                  <div className="h-[180px]">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={exposureBySectorData} margin={{ top: 4, right: 4, left: -8, bottom: 0 }}>
                        <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
                        <XAxis dataKey="name" tick={{ fontSize: 10 }} />
                        <YAxis tick={{ fontSize: 10 }} width={28} tickFormatter={(v) => `₹${v}`} />
                        <Tooltip />
                        <Bar dataKey="exposure" fill="var(--chart-2)" name="Exposure (Cr)" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                ) : (
                  <p className="text-xs text-muted-foreground py-6 text-center">No data</p>
                )}
              </CardContent>
            </Card>
          </div>
        )}

        {/* Search + Filter + Result count */}
        <div className="flex flex-wrap items-center gap-2">
          <div className="relative flex-1 min-w-[220px] max-w-md">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground pointer-events-none" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search by company name, sector or loan type..."
              className="w-full rounded-lg border border-[#E0DDD6]/60 bg-background pl-9 pr-9 py-2 text-sm placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-[#16613B]"
            />
            {searchQuery && (
              <button
                type="button"
                onClick={() => setSearchQuery("")}
                className="absolute right-2 top-1/2 -translate-y-1/2 p-1 rounded hover:bg-muted text-muted-foreground hover:text-foreground"
                aria-label="Clear search"
              >
                <X className="h-4 w-4" />
              </button>
            )}
          </div>
          <span className="text-sm text-muted-foreground">Filter:</span>
          <Select value={filter} onValueChange={(v) => v && setFilter(v)}>
            <SelectTrigger className="w-[220px]">
              <SelectValue placeholder="All" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value={FILTER_ALL}>All</SelectItem>
              <SelectItem value={FILTER_IN_PROGRESS}>In progress</SelectItem>
              {DECISION_OPTIONS.map((d) => (
                <SelectItem key={d} value={d}>
                  {d}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          <span className="text-sm text-muted-foreground">
            {filtered.length} {filtered.length === 1 ? "application" : "applications"}
            {(searchQuery.trim() || filter !== FILTER_ALL) && " shown"}
          </span>
        </div>

        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {[1, 2, 3].map((i) => (
              <div
                key={i}
                className="h-40 rounded-xl bg-muted/50 animate-pulse"
              />
            ))}
          </div>
        ) : filtered.length === 0 ? (
          <div
            className={cn(
              "flex flex-col items-center justify-center rounded-2xl border border-dashed border-[#E0DDD6] bg-white/50 py-10 px-4"
            )}
          >
            <Inbox className="h-12 w-12 text-muted-foreground mb-4" />
            <p className="text-lg font-medium text-[#1A1A1A] mb-1">
              No assessments yet
            </p>
            <p className="text-sm text-muted-foreground mb-6 text-center max-w-sm">
              {searchQuery.trim()
                ? `No applications match "${searchQuery.trim()}". Try a different search or clear filters.`
                : filter !== FILTER_ALL
                  ? "No applications match this filter."
                  : "Start by creating your first entity assessment."}
            </p>
            <Button
              onClick={handleNewAssessment}
              variant="default"
              className="bg-[#16613B] hover:bg-[#124F30]"
            >
              <PlusCircle className="h-4 w-4 mr-2" />
              New Assessment
            </Button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {filtered.map((entity) => (
              <EntityCard key={entity.id} entity={entity} />
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
