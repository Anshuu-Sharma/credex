"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { LayoutGrid, Loader2, TrendingUp, TrendingDown, Zap, Shield } from "lucide-react";

interface Props {
  swot: any;
  onGenerate: () => void;
  loading: boolean;
}

export function SWOTPanel({ swot, onGenerate, loading }: Props) {
  if (!swot) {
    return (
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <p className="text-sm text-muted-foreground">Generate AI-powered SWOT analysis</p>
          <Button onClick={onGenerate} disabled={loading}>
            {loading ? <Loader2 className="w-4 h-4 mr-1 animate-spin" /> : <LayoutGrid className="w-4 h-4 mr-1" />}
            Generate SWOT
          </Button>
        </div>
        <Card className="rounded-xl shadow-sm shadow-black/[0.02]">
          <CardContent className="p-8 text-center">
            <LayoutGrid className="w-12 h-12 mx-auto mb-4 text-muted-foreground" />
            <h3 className="text-lg font-semibold mb-1">No SWOT Analysis</h3>
            <p className="text-muted-foreground">Compute credit score first, then generate SWOT analysis</p>
          </CardContent>
        </Card>
      </div>
    );
  }

  const quadrants = [
    { title: "Strengths", items: swot.strengths || [], icon: TrendingUp, bg: "bg-green-50", border: "border-green-200", text: "text-green-800", iconColor: "text-green-600" },
    { title: "Weaknesses", items: swot.weaknesses || [], icon: TrendingDown, bg: "bg-red-50", border: "border-red-200", text: "text-red-800", iconColor: "text-red-600" },
    { title: "Opportunities", items: swot.opportunities || [], icon: Zap, bg: "bg-blue-50", border: "border-blue-200", text: "text-blue-800", iconColor: "text-blue-600" },
    { title: "Threats", items: swot.threats || [], icon: Shield, bg: "bg-orange-50", border: "border-orange-200", text: "text-orange-800", iconColor: "text-orange-600" },
  ];

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <p className="text-sm text-muted-foreground">AI-generated SWOT analysis for credit decision</p>
        <Button onClick={onGenerate} disabled={loading} variant="outline">
          {loading ? <Loader2 className="w-4 h-4 mr-1 animate-spin" /> : <LayoutGrid className="w-4 h-4 mr-1" />}
          Regenerate
        </Button>
      </div>

      <div className="grid grid-cols-2 gap-4">
        {quadrants.map(({ title, items, icon: Icon, bg, border, text, iconColor }) => (
          <Card key={title} className={`${bg} ${border} rounded-xl`}>
            <CardHeader className="pb-2">
              <CardTitle className={`text-lg flex items-center gap-2 ${text}`}>
                <Icon className={`w-5 h-5 ${iconColor}`} />
                {title}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <ul className="space-y-2">
                {items.map((item: string, i: number) => (
                  <li key={i} className={`text-sm ${text} flex items-start gap-2`}>
                    <span className="mt-1.5 w-1.5 h-1.5 rounded-full bg-current shrink-0" />
                    {item}
                  </li>
                ))}
              </ul>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
