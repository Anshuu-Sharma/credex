"use client";

import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Search, Loader2, TrendingUp, TrendingDown, Minus } from "lucide-react";

const CATEGORIES: [string, string][] = [
  ["news", "News"],
  ["litigation", "Litigation"],
  ["rating", "Rating"],
  ["regulatory", "Regulatory"],
];

interface Props {
  findings: any[];
  onRun: () => void;
  loading: boolean;
}

export function ResearchPanel({ findings, onRun, loading }: Props) {
  const riskColor = (level: string) => {
    if (level === "HIGH") return "bg-red-100 text-red-800 border-red-200";
    if (level === "MEDIUM") return "bg-yellow-100 text-yellow-800 border-yellow-200";
    return "bg-green-100 text-green-800 border-green-200";
  };

  const sentimentIcon = (label: string) => {
    if (label === "positive") return <TrendingUp className="w-4 h-4 text-green-600" />;
    if (label === "negative") return <TrendingDown className="w-4 h-4 text-red-600" />;
    return <Minus className="w-4 h-4 text-gray-500" />;
  };

  return (
    <div className="flex flex-col min-h-0 gap-4">
      <div className="flex items-center justify-between shrink-0">
        <p className="text-sm text-muted-foreground">AI-powered secondary research using web data and Gemini analysis</p>
        <Button onClick={onRun} disabled={loading}>
          {loading ? <Loader2 className="w-4 h-4 mr-1 animate-spin" /> : <Search className="w-4 h-4 mr-1" />}
          Run Research
        </Button>
      </div>

      {findings.length === 0 ? (
        <Card className="rounded-xl shadow-sm shadow-black/[0.02] shrink-0">
          <CardContent className="p-8 text-center">
            <Search className="w-12 h-12 mx-auto mb-4 text-muted-foreground" />
            <h3 className="text-lg font-semibold mb-1">No Research Yet</h3>
            <p className="text-muted-foreground">Click &quot;Run Research&quot; to gather findings about the entity</p>
          </CardContent>
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {CATEGORIES.map(([key, label]) => {
            const catFindings = findings.filter((f: any) => f.category === key);
            return (
              <Card key={key} className="rounded-xl shadow-sm shadow-black/[0.02] flex flex-col overflow-hidden">
                <div className="shrink-0 px-4 py-2 border-b border-[#E0DDD6]/60">
                  <h3 className="font-semibold text-sm text-[#1A1A1A]">{label}</h3>
                </div>
                <div className="h-[280px] min-h-0 overflow-y-auto p-3">
                  {catFindings.length === 0 ? (
                    <p className="text-sm text-muted-foreground py-4 text-center">No findings in this category</p>
                  ) : (
                    <div className="space-y-2">
                      {catFindings.map((f: any, i: number) => (
                        <Card key={i} className="rounded-lg shadow-sm border-[#E0DDD6]/60">
                          <CardContent className="p-3">
                            <div className="flex items-start justify-between gap-2">
                              <div className="flex-1 min-w-0">
                                <div className="flex items-center gap-2 mb-1">
                                  {sentimentIcon(f.sentiment_label)}
                                  <h4 className="font-medium text-sm truncate">{f.title}</h4>
                                </div>
                                <p className="text-xs text-muted-foreground line-clamp-2">{f.summary}</p>
                                {f.source_url && (
                                  <p className="text-xs text-muted-foreground mt-1 truncate">Source: {f.source_url}</p>
                                )}
                              </div>
                              <Badge className={riskColor(f.risk_level)}>{f.risk_level}</Badge>
                            </div>
                          </CardContent>
                        </Card>
                      ))}
                    </div>
                  )}
                </div>
              </Card>
            );
          })}
        </div>
      )}
    </div>
  );
}
