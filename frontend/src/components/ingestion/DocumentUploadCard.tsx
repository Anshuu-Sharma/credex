"use client";

import { useState, useCallback, useEffect } from "react";
import { useDropzone } from "react-dropzone";
import { toast } from "sonner";
import { uploadDocument, approveClassification, deleteDocument } from "@/lib/api";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Upload, FileText, CheckCircle2, Loader2, Trash2 } from "lucide-react";
import { ClassificationReview } from "./ClassificationReview";

type DocState = "empty" | "uploading" | "classifying" | "classified" | "approved";

interface Props {
  docType: string;
  label: string;
  description: string;
  entityId: number;
  existingDoc: any;
  onUploadComplete: () => void;
}

export function DocumentUploadCard({ docType, label, description, entityId, existingDoc, onUploadComplete }: Props) {
  const getStateFromDoc = (doc: any): DocState => {
    if (doc?.is_approved) return "approved";
    if (doc?.classified_type) return "classified";
    return "empty";
  };

  const [state, setState] = useState<DocState>(getStateFromDoc(existingDoc));
  const [uploading, setUploading] = useState(false);
  const [showReview, setShowReview] = useState(false);

  useEffect(() => {
    if (state !== "uploading" && state !== "classifying") {
      setState(getStateFromDoc(existingDoc));
    }
  }, [existingDoc?.id, existingDoc?.is_approved, existingDoc?.classified_type]);

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    if (acceptedFiles.length === 0) return;
    const file = acceptedFiles[0];
    if (!file.name.toLowerCase().endsWith(".pdf")) {
      toast.error("Only PDF files are accepted");
      return;
    }

    setState("uploading");
    setUploading(true);
    try {
      setState("classifying");
      await uploadDocument(entityId, file, docType);
      toast.success(`${label} uploaded and classified`);
      setState("classified");
      onUploadComplete();
    } catch (e: any) {
      toast.error(e.message || "Upload failed");
      setState("empty");
    } finally {
      setUploading(false);
    }
  }, [entityId, docType, label, onUploadComplete]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "application/pdf": [".pdf"] },
    maxFiles: 1,
    disabled: uploading || (!!existingDoc && state === "approved"),
  });

  const handleApprove = async () => {
    if (!existingDoc) return;
    try {
      await approveClassification(entityId, existingDoc.id);
      setState("approved");
      toast.success(`${label} classification approved`);
      onUploadComplete();
    } catch (e: any) {
      toast.error("Failed to approve");
    }
  };

  const handleOverride = async (newType: string) => {
    if (!existingDoc) return;
    try {
      await approveClassification(entityId, existingDoc.id, { override_type: newType });
      setState("approved");
      toast.success("Classification overridden and approved");
      onUploadComplete();
      setShowReview(false);
    } catch (e: any) {
      toast.error("Failed to override");
    }
  };

  const handleDelete = async () => {
    if (!existingDoc) return;
    try {
      await deleteDocument(entityId, existingDoc.id);
      setState("empty");
      toast.success("Document removed");
      onUploadComplete();
    } catch (e: any) {
      toast.error("Failed to delete");
    }
  };

  const doc = existingDoc;
  const isMatch = doc?.classified_type === docType;

  return (
    <>
      <Card className={`transition-all rounded-xl shadow-sm shadow-black/[0.02] ${
        doc && state === "approved" ? "border-green-300 bg-green-50/50" :
        isDragActive ? "border-emerald-500 bg-emerald-50 ring-2 ring-emerald-200" :
        state === "classified" && !isMatch ? "border-yellow-300 bg-yellow-50/50" :
        "hover:border-emerald-300"
      }`}>
        <CardContent className="p-4">
          <div className="flex items-start gap-4">
            {/* Icon */}
            <div className={`flex items-center justify-center w-12 h-12 rounded-lg shrink-0 ${
              doc && state === "approved" ? "bg-green-100" :
              state === "classified" ? "bg-emerald-100" :
              "bg-muted"
            }`}>
              {doc && state === "approved" ? <CheckCircle2 className="w-6 h-6 text-green-600" /> :
               state === "uploading" || state === "classifying" ? <Loader2 className="w-6 h-6 text-primary animate-spin" /> :
               <FileText className="w-6 h-6 text-muted-foreground" />}
            </div>

            {/* Content */}
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2 mb-1">
                <h3 className="font-semibold">{label}</h3>
                <Badge variant="outline" className="text-xs">{docType}</Badge>
                {doc && state === "approved" && <Badge className="bg-green-600">Approved</Badge>}
                {state === "classified" && !doc?.is_approved && (
                  <Badge variant="secondary">Classified</Badge>
                )}
              </div>
              <p className="text-sm text-muted-foreground mb-2">{description}</p>

              {/* Upload area or file info */}
              {!doc ? (
                <div
                  {...getRootProps()}
                  className={`border-2 border-dashed rounded-lg p-4 text-center cursor-pointer transition-colors ${
                    isDragActive ? "border-emerald-500 bg-emerald-50" : "border-muted-foreground/25 hover:border-emerald-300"
                  }`}
                >
                  <input {...getInputProps()} />
                  <Upload className="w-5 h-5 mx-auto mb-1 text-muted-foreground" />
                  <p className="text-sm text-muted-foreground">
                    {isDragActive ? "Drop PDF here" : "Drag & drop PDF or click to browse"}
                  </p>
                </div>
              ) : (
                <div className="flex items-center gap-2 text-sm">
                  <FileText className="w-4 h-4" />
                  <span className="truncate">{doc.original_filename}</span>
                  {doc.page_count && <span className="text-muted-foreground">({doc.page_count} pages)</span>}
                  {doc.classification_confidence != null && (
                    <Badge variant={doc.classification_confidence > 0.7 ? "default" : "secondary"} className="text-xs">
                      {(doc.classification_confidence * 100).toFixed(0)}% confidence
                    </Badge>
                  )}
                </div>
              )}

              {/* Classification mismatch warning */}
              {doc && doc.classified_type && doc.classified_type !== docType && !doc.is_approved && (
                <div className="mt-2 text-sm text-yellow-700 bg-yellow-50 rounded p-2 border border-yellow-200">
                  AI classified this as <strong>{doc.classified_type}</strong> instead of <strong>{docType}</strong>.
                  Review the classification below.
                </div>
              )}

              {/* Loading states */}
              {(state === "uploading" || state === "classifying") && (
                <div className="mt-2">
                  <Progress value={state === "uploading" ? 40 : 80} className="h-1.5" />
                  <p className="text-xs text-muted-foreground mt-1">
                    {state === "uploading" ? "Uploading..." : "AI is classifying..."}
                  </p>
                </div>
              )}
            </div>

            {/* Actions */}
            <div className="flex items-center gap-1 shrink-0">
              {doc && !doc.is_approved && (
                <>
                  <Button size="sm" onClick={handleApprove}>
                    <CheckCircle2 className="w-4 h-4 mr-1" /> Approve
                  </Button>
                  <Button size="sm" variant="outline" onClick={() => setShowReview(true)}>
                    Edit
                  </Button>
                </>
              )}
              {doc && (
                <Button size="sm" variant="ghost" onClick={handleDelete}>
                  <Trash2 className="w-4 h-4 text-destructive" />
                </Button>
              )}
            </div>
          </div>
        </CardContent>
      </Card>

      {showReview && doc && (
        <ClassificationReview
          doc={doc}
          expectedType={docType}
          onApprove={handleApprove}
          onOverride={handleOverride}
          onClose={() => setShowReview(false)}
        />
      )}
    </>
  );
}
