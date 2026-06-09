"use client";

import { useState } from "react";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
  DialogFooter,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Label } from "@/components/ui/label";
import { CheckCircle2, AlertTriangle } from "lucide-react";

const DOC_TYPES = [
  { value: "ALM", label: "Asset Liability Management" },
  { value: "SHAREHOLDING", label: "Shareholding Pattern" },
  { value: "BORROWING_PROFILE", label: "Borrowing Profile" },
  { value: "ANNUAL_REPORT", label: "Annual Report / Financials" },
  { value: "PORTFOLIO_PERFORMANCE", label: "Portfolio Performance" },
];

interface Props {
  doc: any;
  expectedType: string;
  onApprove: () => void;
  onOverride: (newType: string) => void;
  onClose: () => void;
}

export function ClassificationReview({ doc, expectedType, onApprove, onOverride, onClose }: Props) {
  const [selectedType, setSelectedType] = useState(doc.classified_type || expectedType);
  const isMatch = doc.classified_type === expectedType;

  return (
    <Dialog open onOpenChange={onClose}>
      <DialogContent className="max-w-lg rounded-xl">
        <DialogHeader>
          <DialogTitle>Review Classification</DialogTitle>
          <DialogDescription>
            Review the AI classification for &quot;{doc.original_filename}&quot;
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-4">
          {/* AI Result */}
          <div className="rounded-xl border p-4 space-y-2">
            <div className="flex items-center gap-2">
              {isMatch ? (
                <CheckCircle2 className="w-5 h-5 text-green-600" />
              ) : (
                <AlertTriangle className="w-5 h-5 text-yellow-600" />
              )}
              <span className="font-medium">AI Classification</span>
            </div>
            <div className="flex items-center gap-2">
              <Badge>{doc.classified_type}</Badge>
              <Badge variant={doc.classification_confidence > 0.7 ? "default" : "secondary"}>
                {((doc.classification_confidence || 0) * 100).toFixed(0)}% confidence
              </Badge>
            </div>
            {doc.classification_reasoning && (
              <p className="text-sm text-muted-foreground">{doc.classification_reasoning}</p>
            )}
            {!isMatch && (
              <p className="text-sm text-yellow-700">
                Expected: <strong>{expectedType}</strong>, but AI classified as <strong>{doc.classified_type}</strong>
              </p>
            )}
          </div>

          {/* Override */}
          <div className="space-y-2">
            <Label>Override Classification</Label>
            <Select value={selectedType} onValueChange={setSelectedType}>
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {DOC_TYPES.map((dt) => (
                  <SelectItem key={dt.value} value={dt.value}>{dt.label}</SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        </div>

        <DialogFooter>
          <Button variant="outline" onClick={onClose}>Cancel</Button>
          {selectedType !== doc.classified_type ? (
            <Button onClick={() => onOverride(selectedType)}>
              Override & Approve
            </Button>
          ) : (
            <Button onClick={onApprove}>
              <CheckCircle2 className="w-4 h-4 mr-1" /> Approve as {doc.classified_type}
            </Button>
          )}
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
