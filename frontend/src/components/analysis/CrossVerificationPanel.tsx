"use client";

import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { GitCompare, Loader2, CheckCircle2, AlertTriangle, XCircle } from "lucide-react";

interface Props {
  findings: any[];
  onRun: () => void;
  loading: boolean;
}

export function CrossVerificationPanel({ findings, onRun, loading }: Props) {
  const severityConfig = (severity: string) => {
    switch (severity) {
      case "RED": return { color: "bg-red-100 text-red-800", icon: <XCircle className="w-4 h-4 text-red-600" /> };
      case "YELLOW": return { color: "bg-yellow-100 text-yellow-800", icon: <AlertTriangle className="w-4 h-4 text-yellow-600" /> };
      default: return { color: "bg-green-100 text-green-800", icon: <CheckCircle2 className="w-4 h-4 text-green-600" /> };
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <p className="text-sm text-muted-foreground">Cross-verify extracted data across documents for consistency</p>
        <Button onClick={onRun} disabled={loading}>
          {loading ? <Loader2 className="w-4 h-4 mr-1 animate-spin" /> : <GitCompare className="w-4 h-4 mr-1" />}
          Run Cross-Verification
        </Button>
      </div>

      {findings.length === 0 ? (
        <Card className="rounded-xl shadow-sm shadow-black/[0.02]">
          <CardContent className="p-8 text-center">
            <GitCompare className="w-12 h-12 mx-auto mb-4 text-muted-foreground" />
            <h3 className="text-lg font-semibold mb-1">No Verification Results</h3>
            <p className="text-muted-foreground">Run cross-verification to check data consistency</p>
          </CardContent>
        </Card>
      ) : (
        <Card className="rounded-xl shadow-sm shadow-black/[0.02]">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead className="w-12">Status</TableHead>
                <TableHead>Check</TableHead>
                <TableHead>Finding</TableHead>
                <TableHead>Sources</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {findings.map((f: any, i: number) => {
                const config = severityConfig(f.severity);
                return (
                  <TableRow key={i}>
                    <TableCell>{config.icon}</TableCell>
                    <TableCell className="font-medium">{f.check}</TableCell>
                    <TableCell>
                      <span className="text-sm">{f.message}</span>
                    </TableCell>
                    <TableCell>
                      <div className="flex gap-1">
                        {f.sources?.map((s: string) => (
                          <Badge key={s} variant="outline" className="text-xs">{s}</Badge>
                        ))}
                      </div>
                    </TableCell>
                  </TableRow>
                );
              })}
            </TableBody>
          </Table>
        </Card>
      )}

      {findings.length > 0 && (
        <div className="flex gap-4 text-sm">
          <div className="flex items-center gap-1">
            <div className="w-3 h-3 rounded-full bg-red-500" />
            <span>Red: {findings.filter((f: any) => f.severity === "RED").length}</span>
          </div>
          <div className="flex items-center gap-1">
            <div className="w-3 h-3 rounded-full bg-yellow-500" />
            <span>Yellow: {findings.filter((f: any) => f.severity === "YELLOW").length}</span>
          </div>
          <div className="flex items-center gap-1">
            <div className="w-3 h-3 rounded-full bg-green-500" />
            <span>Green: {findings.filter((f: any) => f.severity === "GREEN").length}</span>
          </div>
        </div>
      )}
    </div>
  );
}
