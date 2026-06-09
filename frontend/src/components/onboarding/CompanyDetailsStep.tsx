"use client";

import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";

const SECTORS = [
  "Information Technology", "Banking & Financial Services", "Pharmaceuticals",
  "Manufacturing", "Automobile", "FMCG", "Telecommunications",
  "Energy & Power", "Infrastructure & Construction", "Real Estate",
  "Healthcare", "Education", "Agriculture & Allied", "Textiles",
  "Chemicals & Petrochemicals", "Metals & Mining", "Media & Entertainment",
  "Logistics & Transportation", "Retail & E-commerce", "Others"
];

interface Props {
  data: any;
  onChange: (updates: any) => void;
}

export function CompanyDetailsStep({ data, onChange }: Props) {
  return (
    <div className="space-y-4">
      <div className="space-y-2">
        <Label htmlFor="company_name">Company Name *</Label>
        <Input
          id="company_name"
          placeholder="e.g., Tata Steel Limited"
          value={data.company_name}
          onChange={(e) => onChange({ company_name: e.target.value })}
        />
      </div>
      <div className="grid grid-cols-2 gap-4">
        <div className="space-y-2">
          <Label htmlFor="cin">CIN (Corporate Identity Number)</Label>
          <Input
            id="cin"
            placeholder="e.g., L27100MH1907PLC000260"
            value={data.cin}
            onChange={(e) => onChange({ cin: e.target.value.toUpperCase() })}
          />
          <p className="text-xs text-muted-foreground">21-character alphanumeric code</p>
        </div>
        <div className="space-y-2">
          <Label htmlFor="pan">PAN Number</Label>
          <Input
            id="pan"
            placeholder="e.g., AAACT2727Q"
            value={data.pan}
            onChange={(e) => onChange({ pan: e.target.value.toUpperCase() })}
            maxLength={10}
          />
          <p className="text-xs text-muted-foreground">10-character PAN</p>
        </div>
      </div>
      <div className="grid grid-cols-2 gap-4">
        <div className="space-y-2">
          <Label>Industry Sector</Label>
          <Select value={data.sector} onValueChange={(v) => onChange({ sector: v })}>
            <SelectTrigger><SelectValue placeholder="Select sector" /></SelectTrigger>
            <SelectContent>
              {SECTORS.map((s) => <SelectItem key={s} value={s}>{s}</SelectItem>)}
            </SelectContent>
          </Select>
        </div>
        <div className="space-y-2">
          <Label htmlFor="incorporation_date">Date of Incorporation</Label>
          <Input
            id="incorporation_date"
            type="date"
            value={data.incorporation_date}
            onChange={(e) => onChange({ incorporation_date: e.target.value })}
          />
        </div>
      </div>
    </div>
  );
}
