"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { toast } from "sonner";
import { useEntityStore, useDocumentStore, useExtractionStore } from "@/lib/store";
import { getDocuments, getExtractions, extractAll, extractDocument, getSchemas } from "@/lib/api";
import StageIndicator from "@/components/layout/StageIndicator";
import { ExtractionView } from "@/components/extraction/ExtractionView";
import { SchemaEditor } from "@/components/extraction/SchemaEditor";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Skeleton } from "@/components/ui/skeleton";
import { ArrowRight, FileSpreadsheet, Loader2, Play, CheckCircle2, AlertCircle, Settings2 } from "lucide-react";

export default function ExtractionPage() {
  const router = useRouter();
  const { entityId, entityName, setStage } = useEntityStore();
  const { documents, setDocuments } = useDocumentStore();
  const { extractions, schemas, setExtractions, setSchemas } = useExtractionStore();
  const [selectedDocId, setSelectedDocId] = useState<number | null>(null);
  const [loading, setLoading] = useState(true);
  const [extracting, setExtracting] = useState(false);

  useEffect(() => {
    if (!entityId) { router.push("/dashboard"); return; }
    loadData();
  }, [entityId]);

  const loadData = async () => {
    if (!entityId) return;
    try {
      const [docs, exts, schs] = await Promise.all([
        getDocuments(entityId),
        getExtractions(entityId).catch(() => []),
        getSchemas(entityId).catch(() => []),
      ]);
      setDocuments(docs as any[]);
      setExtractions(exts as any[]);
      setSchemas(schs as any[]);
      const approvedDocs = (docs as any[]).filter((d: any) => d.is_approved);
      if (approvedDocs.length > 0 && !selectedDocId) {
        setSelectedDocId(approvedDocs[0].id);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleExtractAll = async () => {
    if (!entityId) return;
    setExtracting(true);
    try {
      const result = await extractAll(entityId) as any;
      toast.success(`Extracted ${result.successful}/${result.total} documents`);
      await loadData();
    } catch (e: any) {
      toast.error(e.message || "Extraction failed");
    } finally {
      setExtracting(false);
    }
  };

  const handleExtractSingle = async (docId: number) => {
    if (!entityId) return;
    setExtracting(true);
    try {
      await extractDocument(entityId, docId);
      toast.success("Document extracted successfully");
      await loadData();
    } catch (e: any) {
      toast.error(e.message || "Extraction failed");
    } finally {
      setExtracting(false);
    }
  };

  const handleProceed = () => {
    setStage(4);
    router.push("/analysis");
  };

  const approvedDocs = documents.filter((d: any) => d.is_approved);
  const getExtraction = (docId: number) => extractions.find((e: any) => e.document_id === docId);
  const extractedCount = approvedDocs.filter((d: any) => getExtraction(d.id)).length;

  if (loading) {
    return (
      <div className="space-y-6">
        <StageIndicator />
        <div className="grid grid-cols-4 gap-6">
          <Skeleton className="h-96" />
          <Skeleton className="h-96 col-span-3" />
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <StageIndicator />
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Data Extraction</h1>
          <p className="text-muted-foreground">Extract structured data from uploaded documents</p>
        </div>
        <div className="flex items-center gap-3">
          <Badge variant="outline">{extractedCount}/{approvedDocs.length} extracted</Badge>
          <Button onClick={handleExtractAll} disabled={extracting || approvedDocs.length === 0}>
            {extracting ? <Loader2 className="w-4 h-4 mr-1 animate-spin" /> : <Play className="w-4 h-4 mr-1" />}
            Extract All
          </Button>
          <Button onClick={handleProceed} disabled={extractedCount === 0}>
            Proceed to Analysis <ArrowRight className="w-4 h-4 ml-1" />
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-4 gap-6">
        {/* Document sidebar */}
        <div className="space-y-2">
          <h3 className="font-semibold text-sm text-muted-foreground uppercase tracking-wide mb-3">Documents</h3>
          {approvedDocs.map((doc: any) => {
            const extraction = getExtraction(doc.id);
            const isSelected = selectedDocId === doc.id;
            return (
              <Card
                key={doc.id}
                className={`cursor-pointer transition-all rounded-xl ${isSelected ? "ring-2 ring-emerald-500" : "hover:border-emerald-300"}`}
                onClick={() => setSelectedDocId(doc.id)}
              >
                <CardContent className="p-3">
                  <div className="flex items-center gap-2">
                    {extraction ? (
                      <CheckCircle2 className="w-4 h-4 text-green-600 shrink-0" />
                    ) : (
                      <AlertCircle className="w-4 h-4 text-muted-foreground shrink-0" />
                    )}
                    <div className="min-w-0">
                      <p className="text-sm font-medium truncate">{doc.original_filename}</p>
                      <Badge variant="outline" className="text-xs mt-1">{doc.classified_type || doc.doc_type}</Badge>
                    </div>
                  </div>
                </CardContent>
              </Card>
            );
          })}
          {approvedDocs.length === 0 && (
            <p className="text-sm text-muted-foreground">No approved documents. Go back to ingestion.</p>
          )}
        </div>

        {/* Main content */}
        <div className="col-span-3">
          {selectedDocId ? (
            <Tabs defaultValue="data">
              <TabsList>
                <TabsTrigger value="data">
                  <FileSpreadsheet className="w-4 h-4 mr-1" /> Extracted Data
                </TabsTrigger>
                <TabsTrigger value="schema">
                  <Settings2 className="w-4 h-4 mr-1" /> Schema Config
                </TabsTrigger>
              </TabsList>

              <TabsContent value="data" className="mt-4">
                <ExtractionView
                  entityId={entityId!}
                  docId={selectedDocId}
                  extraction={getExtraction(selectedDocId)}
                  document={approvedDocs.find((d: any) => d.id === selectedDocId)}
                  onExtract={() => handleExtractSingle(selectedDocId)}
                  onRefresh={loadData}
                  extracting={extracting}
                />
              </TabsContent>

              <TabsContent value="schema" className="mt-4">
                <SchemaEditor
                  entityId={entityId!}
                  docType={approvedDocs.find((d: any) => d.id === selectedDocId)?.classified_type || "ANNUAL_REPORT"}
                  schemas={schemas}
                  onRefresh={loadData}
                />
              </TabsContent>
            </Tabs>
          ) : (
            <Card className="rounded-xl shadow-sm shadow-black/[0.02]">
              <CardContent className="p-12 text-center">
                <FileSpreadsheet className="w-12 h-12 mx-auto mb-4 text-muted-foreground" />
                <h3 className="text-lg font-semibold mb-1">Select a Document</h3>
                <p className="text-muted-foreground">Choose a document from the sidebar to view or extract data</p>
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}
