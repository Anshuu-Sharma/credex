"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from "@/components/ui/accordion";
import { FileText, Download, Loader2 } from "lucide-react";

interface Props {
  sections: any;
  onGenerate: () => void;
  onDownload: () => void;
  generating: boolean;
}

/** Strip markdown heading lines (e.g. ## Executive Summary) so only clean report text is shown. */
function formatReportContent(content: string): string {
  if (typeof content !== "string") return "";
  return content
    .split("\n")
    .filter((line) => !/^\s*#+\s*/.test(line.trim()))
    .join("\n")
    .replace(/\n{3,}/g, "\n\n")
    .trim();
}

export function ReportPanel({ sections, onGenerate, onDownload, generating }: Props) {
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <p className="text-sm text-muted-foreground">Generate comprehensive credit assessment report</p>
        <div className="flex gap-2">
          <Button onClick={onGenerate} disabled={generating}>
            {generating ? <Loader2 className="w-4 h-4 mr-1 animate-spin" /> : <FileText className="w-4 h-4 mr-1" />}
            {generating ? "Generating..." : "Generate Report"}
          </Button>
          {sections && (
            <Button onClick={onDownload} variant="outline">
              <Download className="w-4 h-4 mr-1" /> Download DOCX
            </Button>
          )}
        </div>
      </div>

      {!sections ? (
        <Card className="rounded-xl shadow-sm shadow-black/[0.02]">
          <CardContent className="p-8 text-center">
            <FileText className="w-12 h-12 mx-auto mb-4 text-muted-foreground" />
            <h3 className="text-lg font-semibold mb-1">No Report Generated</h3>
            <p className="text-muted-foreground">
              Complete research, scoring, and SWOT analysis, then generate the final report
            </p>
          </CardContent>
        </Card>
      ) : (
        <Card className="rounded-xl shadow-sm shadow-black/[0.02]">
          <CardHeader>
            <CardTitle>Credit Assessment Report Preview</CardTitle>
          </CardHeader>
          <CardContent>
            {sections.sections ? (
              <Accordion className="w-full">
                {Object.entries(sections.sections as Record<string, string>).map(([key, content]) => (
                  <AccordionItem key={key} value={key}>
                    <AccordionTrigger className="capitalize">
                      {key.replace(/_/g, " ")}
                    </AccordionTrigger>
                    <AccordionContent>
                      <div className="prose prose-sm max-w-none whitespace-pre-wrap space-y-1">
                        {formatReportContent(content)}
                      </div>
                    </AccordionContent>
                  </AccordionItem>
                ))}
              </Accordion>
            ) : (
              <div className="prose prose-sm max-w-none">
                <pre className="whitespace-pre-wrap text-sm">{JSON.stringify(sections, null, 2)}</pre>
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
}
