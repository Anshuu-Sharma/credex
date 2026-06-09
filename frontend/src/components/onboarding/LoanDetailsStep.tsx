"use client";

import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";

const LOAN_TYPES = [
  "Term Loan", "Working Capital", "Cash Credit / Overdraft (CC/OD)",
  "Letter of Credit (LC)", "Bank Guarantee (BG)", "Bill Discounting",
  "Project Finance", "External Commercial Borrowing (ECB)",
  "Non-Convertible Debenture (NCD)", "Commercial Paper (CP)"
];

interface Props {
  data: any;
  onChange: (updates: any) => void;
}

export function LoanDetailsStep({ data, onChange }: Props) {
  return (
    <div className="space-y-6">
      <div className="space-y-2">
        <Label>Loan Type</Label>
        <Select value={data.loan_type} onValueChange={(v) => onChange({ loan_type: v })}>
          <SelectTrigger><SelectValue placeholder="Select loan type" /></SelectTrigger>
          <SelectContent>
            {LOAN_TYPES.map((t) => <SelectItem key={t} value={t}>{t}</SelectItem>)}
          </SelectContent>
        </Select>
      </div>

      <div className="space-y-2">
        <Label htmlFor="loan_amount">Loan Amount (INR Crores)</Label>
        <div className="relative">
          <span className="absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground text-sm">&#8377;</span>
          <Input
            id="loan_amount"
            type="number"
            className="pl-7"
            placeholder="e.g., 500"
            value={data.loan_amount || ""}
            onChange={(e) => onChange({ loan_amount: parseFloat(e.target.value) || 0 })}
          />
          <span className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground text-sm">Cr.</span>
        </div>
      </div>

      <div className="space-y-2">
        <Label>Loan Tenure: {data.loan_tenure_months} months ({(data.loan_tenure_months / 12).toFixed(1)} years)</Label>
        <input
          type="range"
          min={1}
          max={360}
          value={data.loan_tenure_months}
          onChange={(e) => onChange({ loan_tenure_months: parseInt(e.target.value) })}
          className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer accent-primary"
        />
        <div className="flex justify-between text-xs text-muted-foreground">
          <span>1 month</span>
          <span>15 years</span>
          <span>30 years</span>
        </div>
      </div>

      <div className="space-y-2">
        <Label htmlFor="interest_rate">Expected Interest Rate (%)</Label>
        <Input
          id="interest_rate"
          type="number"
          step="0.25"
          placeholder="e.g., 10.5"
          value={data.interest_rate || ""}
          onChange={(e) => onChange({ interest_rate: parseFloat(e.target.value) || 0 })}
        />
      </div>

      {data.loan_amount > 0 && data.loan_tenure_months > 0 && data.interest_rate > 0 && (
        <div className="rounded-lg bg-emerald-50/60 border border-emerald-200/60 p-4">
          <h4 className="font-medium text-emerald-900 mb-2">Loan Summary</h4>
          <div className="grid grid-cols-2 gap-2 text-sm text-emerald-800">
            <div>Principal: &#8377;{data.loan_amount} Cr.</div>
            <div>Tenure: {data.loan_tenure_months} months</div>
            <div>Rate: {data.interest_rate}% p.a.</div>
            <div>
              EMI (approx): &#8377;{(
                (data.loan_amount * 10000000 * (data.interest_rate / 1200) * Math.pow(1 + data.interest_rate / 1200, data.loan_tenure_months)) /
                (Math.pow(1 + data.interest_rate / 1200, data.loan_tenure_months) - 1) / 10000000
              ).toFixed(2)} Cr./month
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
