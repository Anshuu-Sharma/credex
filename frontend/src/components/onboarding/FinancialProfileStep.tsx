"use client";

import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

interface Props {
  data: any;
  onChange: (updates: any) => void;
}

export function FinancialProfileStep({ data, onChange }: Props) {
  return (
    <div className="space-y-6">
      <div className="space-y-2">
        <Label htmlFor="annual_turnover">Annual Turnover (INR Crores)</Label>
        <div className="relative">
          <span className="absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground text-sm">&#8377;</span>
          <Input
            id="annual_turnover"
            type="number"
            className="pl-7"
            placeholder="e.g., 5000"
            value={data.annual_turnover || ""}
            onChange={(e) => onChange({ annual_turnover: parseFloat(e.target.value) || 0 })}
          />
          <span className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground text-sm">Cr.</span>
        </div>
        <p className="text-xs text-muted-foreground">Enter the latest audited annual turnover in INR Crores</p>
      </div>

      <div className="rounded-lg bg-emerald-50/60 border border-emerald-200/60 p-4">
        <h4 className="font-medium text-emerald-900 mb-2">Turnover Classification</h4>
        <div className="grid grid-cols-2 gap-2 text-sm text-emerald-800">
          <div>{"< \u20B9250 Cr \u2192 Micro/Small"}</div>
          <div>{"\u20B9250-500 Cr \u2192 Medium"}</div>
          <div>{"\u20B9500-5000 Cr \u2192 Mid-Corporate"}</div>
          <div>{"> \u20B95000 Cr \u2192 Large Corporate"}</div>
        </div>
        {data.annual_turnover > 0 && (
          <div className="mt-2 font-medium text-emerald-900">
            Classification: {
              data.annual_turnover < 250 ? "Micro/Small Enterprise" :
              data.annual_turnover < 500 ? "Medium Enterprise" :
              data.annual_turnover < 5000 ? "Mid-Corporate" :
              "Large Corporate"
            }
          </div>
        )}
      </div>
    </div>
  );
}
