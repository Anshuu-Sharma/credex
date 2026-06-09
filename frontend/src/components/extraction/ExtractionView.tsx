"use client";

import { useState } from "react";
import { toast } from "sonner";
import { updateExtraction } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Play, Save, Loader2, Edit3, X } from "lucide-react";

interface Props {
  entityId: number;
  docId: number;
  extraction: any;
  document: any;
  onExtract: () => void;
  onRefresh: () => void;
  extracting: boolean;
}

export function ExtractionView({ entityId, docId, extraction, document, onExtract, onRefresh, extracting }: Props) {
  const [editing, setEditing] = useState(false);
  const [editData, setEditData] = useState<any>(null);
  const [saving, setSaving] = useState(false);

  if (!extraction) {
    return (
      <Card className="rounded-xl shadow-sm shadow-black/[0.02]">
        <CardContent className="p-8 text-center">
          <h3 className="text-lg font-semibold mb-2">No Extraction Yet</h3>
          <p className="text-muted-foreground mb-4">
            Extract structured data from &quot;{document?.original_filename}&quot;
          </p>
          <Button onClick={onExtract} disabled={extracting}>
            {extracting ? <Loader2 className="w-4 h-4 mr-1 animate-spin" /> : <Play className="w-4 h-4 mr-1" />}
            Extract Data
          </Button>
        </CardContent>
      </Card>
    );
  }

  const data = editing ? editData : extraction.extracted_data;

  const startEditing = () => {
    setEditData(JSON.parse(JSON.stringify(extraction.extracted_data)));
    setEditing(true);
  };

  const cancelEditing = () => {
    setEditing(false);
    setEditData(null);
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      await updateExtraction(entityId, extraction.id, { extracted_data: editData, user_edited: true });
      toast.success("Extraction data updated");
      setEditing(false);
      onRefresh();
    } catch (e: any) {
      toast.error(e.message || "Save failed");
    } finally {
      setSaving(false);
    }
  };

  const updateField = (key: string, value: any) => {
    setEditData((prev: any) => ({ ...prev, [key]: value }));
  };

  const confidenceColor = (conf: number) => {
    if (conf >= 0.8) return "bg-green-100 text-green-800";
    if (conf >= 0.5) return "bg-yellow-100 text-yellow-800";
    return "bg-red-100 text-red-800";
  };

  const renderValue = (key: string, value: any): React.ReactNode => {
    if (value === null || value === undefined) return <span className="text-muted-foreground italic">null</span>;
    if (Array.isArray(value)) {
      return (
        <div className="space-y-1">
          {value.map((item, i) => (
            <div key={i} className="text-sm bg-muted/50 rounded p-2">
              {typeof item === "object" ? (
                <div className="grid grid-cols-2 gap-1">
                  {Object.entries(item).map(([k, v]) => (
                    <div key={k}>
                      <span className="text-muted-foreground text-xs">{k}:</span>{" "}
                      <span className="font-medium">{String(v)}</span>
                    </div>
                  ))}
                </div>
              ) : String(item)}
            </div>
          ))}
        </div>
      );
    }
    if (typeof value === "object") {
      return (
        <div className="grid grid-cols-2 gap-1 text-sm">
          {Object.entries(value).map(([k, v]) => (
            <div key={k}>
              <span className="text-muted-foreground">{k}:</span> <span className="font-medium">{String(v)}</span>
            </div>
          ))}
        </div>
      );
    }
    return String(value);
  };

  return (
    <Card className="rounded-xl shadow-sm shadow-black/[0.02]">
      <CardHeader className="flex flex-row items-center justify-between">
        <div>
          <CardTitle className="text-lg">{extraction.schema_name}</CardTitle>
          <div className="flex items-center gap-2 mt-1">
            <Badge className={confidenceColor(extraction.confidence || 0)}>
              {((extraction.confidence || 0) * 100).toFixed(0)}% confidence
            </Badge>
            {extraction.user_edited && <Badge variant="outline">Edited</Badge>}
          </div>
        </div>
        <div className="flex items-center gap-2">
          {editing ? (
            <>
              <Button size="sm" variant="outline" onClick={cancelEditing}><X className="w-4 h-4 mr-1" /> Cancel</Button>
              <Button size="sm" onClick={handleSave} disabled={saving}>
                {saving ? <Loader2 className="w-4 h-4 mr-1 animate-spin" /> : <Save className="w-4 h-4 mr-1" />}
                Save
              </Button>
            </>
          ) : (
            <>
              <Button size="sm" variant="outline" onClick={startEditing}>
                <Edit3 className="w-4 h-4 mr-1" /> Edit
              </Button>
              <Button size="sm" variant="outline" onClick={onExtract} disabled={extracting}>
                {extracting ? <Loader2 className="w-4 h-4 mr-1 animate-spin" /> : <Play className="w-4 h-4 mr-1" />}
                Re-Extract
              </Button>
            </>
          )}
        </div>
      </CardHeader>
      <CardContent>
        <div className="space-y-3">
          {Object.entries(data || {}).filter(([key]) => key !== "confidence").map(([key, value]) => (
            <div key={key} className="grid grid-cols-3 gap-4 py-2 border-b last:border-0">
              <div className="font-medium text-sm capitalize">
                {key.replace(/_/g, " ")}
              </div>
              <div className="col-span-2">
                {editing && !Array.isArray(value) && typeof value !== "object" ? (
                  <Input
                    value={String(editData[key] ?? "")}
                    onChange={(e) => updateField(key, e.target.value)}
                    className="h-8"
                  />
                ) : (
                  renderValue(key, value)
                )}
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
