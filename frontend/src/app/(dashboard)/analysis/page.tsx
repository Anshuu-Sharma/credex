"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { toast } from "sonner";
import { useEntityStore, useAnalysisStore } from "@/lib/store";
import { triggerResearch, getResearch, crossVerify, computeScore, getScore, generateSWOT, generateReport, getReportPreview, downloadReport } from "@/lib/api";
import StageIndicator from "@/components/layout/StageIndicator";
import { AnalysisOverview } from "@/components/analysis/AnalysisOverview";
import { ResearchPanel } from "@/components/analysis/ResearchPanel";
import { CrossVerificationPanel } from "@/components/analysis/CrossVerificationPanel";
import { CreditScorePanel } from "@/components/analysis/CreditScorePanel";
import { StressTestPanel } from "@/components/analysis/StressTestPanel";
import { SWOTPanel } from "@/components/analysis/SWOTPanel";
import { ReportPanel } from "@/components/analysis/ReportPanel";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Search, GitCompare, Target, LayoutGrid, FileText, Activity } from "lucide-react";
import { getEntity } from "@/lib/api";

export default function AnalysisPage() {
  const router = useRouter();
  const { entityId, entityName } = useEntityStore();
  const store = useAnalysisStore();
  const [loading, setLoading] = useState(false);
  const [crossVerResults, setCrossVerResults] = useState<any[]>([]);
  const [swotData, setSWOTData] = useState<any>(null);
  const [reportSections, setReportSections] = useState<any>(null);
  const [reportGenerating, setReportGenerating] = useState(false);
  const [entity, setEntity] = useState<any>(null);
  const [compareResult, setCompareResult] = useState<any>(null);

  useEffect(() => {
    if (!entityId) { router.push("/dashboard"); return; }
    loadExistingData();
  }, [entityId]);

  const loadExistingData = async () => {
    if (!entityId) return;
    const id = typeof entityId === "string" ? parseInt(entityId, 10) : entityId;
    if (Number.isNaN(id)) return;
    try {
      const [entityRes, research, score] = await Promise.all([
        getEntity(id).catch(() => null),
        getResearch(entityId).catch(() => []),
        getScore(entityId).catch(() => null),
      ]);
      setEntity(entityRes);
      store.setResearch(research as any[]);
      if (score) store.setCreditScore(score);
    } catch (e) { console.error(e); }
  };

  const handleRunResearch = async () => {
    if (!entityId) return;
    setLoading(true);
    try {
      const findings = await triggerResearch(entityId) as any[];
      store.setResearch(findings);
      toast.success(`Found ${findings.length} research findings`);
    } catch (e: any) {
      toast.error(e.message || "Research failed");
    } finally { setLoading(false); }
  };

  const handleCrossVerify = async () => {
    if (!entityId) return;
    setLoading(true);
    try {
      const result = await crossVerify(entityId) as any;
      setCrossVerResults(result.findings || []);
      store.setCrossVerification(result.findings || []);
      toast.success("Cross-verification complete");
    } catch (e: any) {
      toast.error(e.message || "Cross-verification failed");
    } finally { setLoading(false); }
  };

  const handleComputeScore = async () => {
    if (!entityId) return;
    setLoading(true);
    try {
      const score = await computeScore(entityId);
      store.setCreditScore(score);
      setCompareResult(null);
      toast.success("Credit score computed");
    } catch (e: any) {
      toast.error(e.message || "Scoring failed");
    } finally { setLoading(false); }
  };

  const handleGenerateSWOT = async () => {
    if (!entityId) return;
    setLoading(true);
    try {
      const swot = await generateSWOT(entityId);
      setSWOTData(swot);
      store.setSWOT(swot);
      toast.success("SWOT analysis generated");
    } catch (e: any) {
      toast.error(e.message || "SWOT generation failed");
    } finally { setLoading(false); }
  };

  const handleGenerateReport = async () => {
    if (!entityId) return;
    setReportGenerating(true);
    try {
      await generateReport(entityId);
      const preview = await getReportPreview(entityId);
      setReportSections(preview);
      toast.success("Report generated");
    } catch (e: any) {
      toast.error(e.message || "Report generation failed");
    } finally { setReportGenerating(false); }
  };

  const handleDownloadReport = async () => {
    if (!entityId) return;
    try {
      const blob = await downloadReport(entityId);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `credit_report_${entityName || entityId}.docx`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (e: any) {
      toast.error("Download failed");
    }
  };

  return (
    <div className="space-y-6">
      <StageIndicator />
      <div>
        <h1 className="text-2xl font-bold">Analysis & Report</h1>
        <p className="text-muted-foreground">Research, cross-verify, score, and generate credit report for {entityName}</p>
      </div>

      <AnalysisOverview
        entity={entity}
        score={compareResult ?? store.creditScore}
        onComputeScore={handleComputeScore}
        loading={loading}
      />

      <Tabs defaultValue="research">
        <TabsList className="grid w-full grid-cols-6">
          <TabsTrigger value="research"><Search className="w-4 h-4 mr-1" /> Research</TabsTrigger>
          <TabsTrigger value="crossverify"><GitCompare className="w-4 h-4 mr-1" /> Cross-Verify</TabsTrigger>
          <TabsTrigger value="score"><Target className="w-4 h-4 mr-1" /> Credit Score</TabsTrigger>
          <TabsTrigger value="stress"><Activity className="w-4 h-4 mr-1" /> Stress Test</TabsTrigger>
          <TabsTrigger value="swot"><LayoutGrid className="w-4 h-4 mr-1" /> SWOT</TabsTrigger>
          <TabsTrigger value="report"><FileText className="w-4 h-4 mr-1" /> Report</TabsTrigger>
        </TabsList>

        <TabsContent value="research" className="mt-4">
          <ResearchPanel findings={store.research} onRun={handleRunResearch} loading={loading} />
        </TabsContent>
        <TabsContent value="crossverify" className="mt-4">
          <CrossVerificationPanel findings={crossVerResults} onRun={handleCrossVerify} loading={loading} />
        </TabsContent>
        <TabsContent value="score" className="mt-4">
          <CreditScorePanel
          entityId={entityId!}
          entityName={entityName ?? undefined}
          score={store.creditScore}
          compareResult={compareResult}
          onCompareResult={setCompareResult}
          onCompute={handleComputeScore}
          loading={loading}
        />
        </TabsContent>
        <TabsContent value="stress" className="mt-4">
          <StressTestPanel entityId={entityId!} baseScore={compareResult ?? store.creditScore} />
        </TabsContent>
        <TabsContent value="swot" className="mt-4">
          <SWOTPanel swot={swotData} onGenerate={handleGenerateSWOT} loading={loading} />
        </TabsContent>
        <TabsContent value="report" className="mt-4">
          <ReportPanel
            sections={reportSections}
            onGenerate={handleGenerateReport}
            onDownload={handleDownloadReport}
            generating={reportGenerating}
          />
        </TabsContent>
      </Tabs>
    </div>
  );
}
