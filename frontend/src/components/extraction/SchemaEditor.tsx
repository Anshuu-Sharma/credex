"use client";

import { useState } from "react";
import { toast } from "sonner";
import { createSchema, updateSchema } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Plus, Trash2, Save } from "lucide-react";

interface SchemaField {
  name: string;
  type: string;
  description: string;
  required: boolean;
}

interface Props {
  entityId: number;
  docType: string;
  schemas: any[];
  onRefresh: () => void;
}

export function SchemaEditor({ entityId, docType, schemas, onRefresh }: Props) {
  const currentSchema = schemas.find((s: any) => s.doc_type === docType);
  const [fields, setFields] = useState<SchemaField[]>(
    currentSchema?.fields || []
  );
  const [schemaName, setSchemaName] = useState(currentSchema?.schema_name || `${docType} Schema`);
  const [saving, setSaving] = useState(false);

  const addField = () => {
    setFields([...fields, { name: "", type: "string", description: "", required: false }]);
  };

  const removeField = (index: number) => {
    setFields(fields.filter((_, i) => i !== index));
  };

  const updateField = (index: number, updates: Partial<SchemaField>) => {
    setFields(fields.map((f, i) => (i === index ? { ...f, ...updates } : f)));
  };

  const handleSave = async () => {
    const validFields = fields.filter((f) => f.name.trim());
    if (validFields.length === 0) {
      toast.error("Add at least one field");
      return;
    }
    setSaving(true);
    try {
      if (currentSchema && currentSchema.id > 0) {
        await updateSchema(entityId, currentSchema.id, { schema_name: schemaName, fields: validFields });
      } else {
        await createSchema(entityId, { doc_type: docType, schema_name: schemaName, fields: validFields });
      }
      toast.success("Schema saved");
      onRefresh();
    } catch (e: any) {
      toast.error(e.message || "Failed to save schema");
    } finally {
      setSaving(false);
    }
  };

  return (
    <Card className="rounded-xl shadow-sm shadow-black/[0.02]">
      <CardHeader>
        <CardTitle className="text-lg">Schema Configuration</CardTitle>
        <CardDescription>
          Define the extraction schema for <Badge variant="outline">{docType}</Badge> documents.
          Adding or modifying fields will change what data Gemini extracts.
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="space-y-2">
          <Label>Schema Name</Label>
          <Input value={schemaName} onChange={(e) => setSchemaName(e.target.value)} />
        </div>

        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Field Name</TableHead>
              <TableHead>Type</TableHead>
              <TableHead>Description</TableHead>
              <TableHead className="w-20">Required</TableHead>
              <TableHead className="w-12"></TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {fields.map((field, i) => (
              <TableRow key={i}>
                <TableCell>
                  <Input
                    value={field.name}
                    onChange={(e) => updateField(i, { name: e.target.value })}
                    placeholder="field_name"
                    className="h-8"
                  />
                </TableCell>
                <TableCell>
                  <Select value={field.type} onValueChange={(v) => { if (v) updateField(i, { type: v }); }}>
                    <SelectTrigger className="h-8"><SelectValue /></SelectTrigger>
                    <SelectContent>
                      <SelectItem value="string">String</SelectItem>
                      <SelectItem value="number">Number</SelectItem>
                      <SelectItem value="array">Array</SelectItem>
                      <SelectItem value="boolean">Boolean</SelectItem>
                    </SelectContent>
                  </Select>
                </TableCell>
                <TableCell>
                  <Input
                    value={field.description}
                    onChange={(e) => updateField(i, { description: e.target.value })}
                    placeholder="Description"
                    className="h-8"
                  />
                </TableCell>
                <TableCell>
                  <input
                    type="checkbox"
                    checked={field.required}
                    onChange={(e) => updateField(i, { required: e.target.checked })}
                    className="h-4 w-4"
                  />
                </TableCell>
                <TableCell>
                  <Button size="sm" variant="ghost" onClick={() => removeField(i)}>
                    <Trash2 className="w-4 h-4 text-destructive" />
                  </Button>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>

        <div className="flex items-center gap-2">
          <Button variant="outline" size="sm" onClick={addField}>
            <Plus className="w-4 h-4 mr-1" /> Add Field
          </Button>
        </div>

        <div className="flex justify-end gap-2 pt-4 border-t">
          <Button onClick={handleSave} disabled={saving}>
            <Save className="w-4 h-4 mr-1" /> Save Schema
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}
