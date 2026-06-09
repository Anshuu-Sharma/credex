"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { toast } from "sonner";
import { useEntityStore, useDocumentStore } from "@/lib/store";
import { getDocuments } from "@/lib/api";
import StageIndicator from "@/components/layout/StageIndicator";
import { DocumentUploadCard } from "@/components/ingestion/DocumentUploadCard";
import { Button } from "@/components/ui/button";
import { ArrowRight, AlertCircle, CheckCircle2 } from "lucide-react";

const DOC_TYPES = [
  { type: "ALM", label: "Asset Liability Management", description: "Maturity profile, ALM statement" },
  { type: "SHAREHOLDING", label: "Shareholding Pattern", description: "Promoter, FII, DII holdings" },
  { type: "BORROWING_PROFILE", label: "Borrowing Profile", description: "Debt schedule, facility details" },
  { type: "ANNUAL_REPORT", label: "Annual Report / Financials", description: "P&L, Balance Sheet, Cash Flow" },
  { type: "PORTFOLIO_PERFORMANCE", label: "Portfolio Performance", description: "NPA data, asset quality, sector exposure" },
];

export default function IngestionPage() {
  const router = useRouter();
  const { entityId, entityName, setStage } = useEntityStore();
  const { documents, setDocuments } = useDocumentStore();
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!entityId) {
      router.push("/dashboard");
      return;
    }
    loadDocuments();
  }, [entityId]);

  const loadDocuments = async () => {
    if (!entityId) return;
    try {
      const docs = await getDocuments(entityId) as any[];
      setDocuments(docs);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const getDocForType = (type: string) => {
    return documents.find((d: any) => d.doc_type === type);
  };

  const approvedCount = documents.filter((d: any) => d.is_approved).length;

  const handleProceed = () => {
    if (approvedCount < 1) {
      toast.error("Please upload and approve at least one document");
      return;
    }
    setStage(3);
    router.push("/extraction");
  };

  return (
    <div className="space-y-6">
      <StageIndicator />
      <div className="max-w-5xl mx-auto">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-2xl font-bold tracking-tight">Document Ingestion</h1>
            <p className="text-muted-foreground">
              Upload financial documents for {entityName || "the entity"}. AI will auto-classify each document.
            </p>
          </div>
          <div className="flex items-center gap-4">
            <div className="inline-flex items-center gap-1.5 rounded-full bg-emerald-50 border border-emerald-200 px-3 py-1 text-sm font-medium text-emerald-700">
              <CheckCircle2 className="w-3.5 h-3.5" />
              {approvedCount}/{documents.length} approved
            </div>
            <Button onClick={handleProceed} disabled={approvedCount < 1}>
              Proceed to Extraction <ArrowRight className="w-4 h-4 ml-1" />
            </Button>
          </div>
        </div>

        {!entityId && (
          <div className="rounded-lg border border-yellow-200 bg-yellow-50 p-4 flex items-center gap-2">
            <AlertCircle className="w-5 h-5 text-yellow-600" />
            <span className="text-yellow-800">Please complete entity onboarding first.</span>
          </div>
        )}

        <div className="grid gap-4">
          {DOC_TYPES.map((dt) => (
            <DocumentUploadCard
              key={dt.type}
              docType={dt.type}
              label={dt.label}
              description={dt.description}
              entityId={entityId!}
              existingDoc={getDocForType(dt.type)}
              onUploadComplete={loadDocuments}
            />
          ))}
        </div>
      </div>
    </div>
  );
}
