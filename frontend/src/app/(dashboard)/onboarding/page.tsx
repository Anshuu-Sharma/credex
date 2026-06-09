"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { toast } from "sonner";
import { useEntityStore } from "@/lib/store";
import { createEntity, getEntity } from "@/lib/api";
import StageIndicator from "@/components/layout/StageIndicator";
import { CompanyDetailsStep } from "@/components/onboarding/CompanyDetailsStep";
import { FinancialProfileStep } from "@/components/onboarding/FinancialProfileStep";
import { LoanDetailsStep } from "@/components/onboarding/LoanDetailsStep";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Building2, IndianRupee, Landmark, ChevronLeft, ChevronRight, CheckCircle2 } from "lucide-react";

const STEPS = [
  { title: "Company Details", icon: Building2, description: "Basic company information" },
  { title: "Financial Profile", icon: IndianRupee, description: "Annual turnover and financials" },
  { title: "Loan Requirements", icon: Landmark, description: "Loan type, amount and tenure" },
];

export default function OnboardingPage() {
  const router = useRouter();
  const { entityId, currentStage, setEntity, setStage } = useEntityStore();
  const [currentStep, setCurrentStep] = useState(0);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [existingEntity, setExistingEntity] = useState<any | null>(null);
  const [formData, setFormData] = useState({
    company_name: "",
    cin: "",
    pan: "",
    sector: "",
    incorporation_date: "",
    annual_turnover: 0,
    loan_type: "",
    loan_amount: 0,
    loan_tenure_months: 12,
    interest_rate: 10,
  });

  useEffect(() => {
    let cancelled = false;
    async function load() {
      if (entityId) {
        try {
          const entity = await getEntity(entityId) as any;
          if (!cancelled) {
            setExistingEntity(entity);
            setFormData({
              company_name: entity.company_name ?? "",
              cin: entity.cin ?? "",
              pan: entity.pan ?? "",
              sector: entity.sector ?? "",
              incorporation_date: entity.incorporation_date ?? "",
              annual_turnover: entity.annual_turnover ?? 0,
              loan_type: entity.loan_type ?? "",
              loan_amount: entity.loan_amount ?? 0,
              loan_tenure_months: entity.loan_tenure_months ?? 12,
              interest_rate: entity.interest_rate ?? 10,
            });
          }
        } catch {
          if (!cancelled) setExistingEntity(null);
        }
      }
      if (!cancelled) setIsLoading(false);
    }
    load();
    return () => { cancelled = true; };
  }, [entityId]);

  const updateFormData = (updates: Partial<typeof formData>) => {
    setFormData((prev) => ({ ...prev, ...updates }));
  };

  const handleNext = () => {
    if (currentStep === 0 && !formData.company_name) {
      toast.error("Company name is required");
      return;
    }
    setCurrentStep((prev) => Math.min(prev + 1, STEPS.length - 1));
  };

  const handleBack = () => setCurrentStep((prev) => Math.max(prev - 1, 0));

  const handleSubmit = async () => {
    if (!formData.company_name) {
      toast.error("Company name is required");
      return;
    }
    setIsSubmitting(true);
    try {
      const entity = await createEntity(formData) as any;
      setEntity(entity.id, entity.company_name);
      setStage(2);
      toast.success("Entity created. Continue from the dashboard.");
      router.push("/dashboard");
    } catch (error: any) {
      toast.error(error.message || "Failed to create entity");
    } finally {
      setIsSubmitting(false);
    }
  };

  if (isLoading) {
    return (
      <div className="space-y-6">
        <StageIndicator />
        <div className="max-w-3xl mx-auto">
          <p className="text-muted-foreground">Loading...</p>
        </div>
      </div>
    );
  }

  // Onboarded entity: show summary when user returns to this step from sidebar
  if (existingEntity) {
    const e = existingEntity;
    return (
      <div className="space-y-6">
        <StageIndicator />
        <div className="max-w-3xl mx-auto">
          <h1 className="text-3xl font-bold mb-1">Entity Onboarding</h1>
          <p className="text-muted-foreground mb-6">Summary of the onboarded entity</p>

          <Card className="rounded-xl shadow-sm shadow-black/[0.02]">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                Onboarding Summary
              </CardTitle>
              <CardDescription>Entity profile for this assessment</CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-sm">
                <div>
                  <p className="text-muted-foreground">Entity ID</p>
                  <p className="font-medium">{e.id}</p>
                </div>
                <div>
                  <p className="text-muted-foreground">Company Name</p>
                  <p className="font-medium">{e.company_name ?? "—"}</p>
                </div>
                <div>
                  <p className="text-muted-foreground">CIN</p>
                  <p className="font-medium">{e.cin ?? "—"}</p>
                </div>
                <div>
                  <p className="text-muted-foreground">PAN</p>
                  <p className="font-medium">{e.pan ?? "—"}</p>
                </div>
                <div>
                  <p className="text-muted-foreground">Sector</p>
                  <p className="font-medium">{e.sector ?? "—"}</p>
                </div>
                <div>
                  <p className="text-muted-foreground">Incorporation Date</p>
                  <p className="font-medium">{e.incorporation_date ?? "—"}</p>
                </div>
                <div>
                  <p className="text-muted-foreground">Annual Turnover</p>
                  <p className="font-medium">{e.annual_turnover != null ? `₹${e.annual_turnover} Cr` : "—"}</p>
                </div>
                <div>
                  <p className="text-muted-foreground">Loan Type</p>
                  <p className="font-medium">{e.loan_type ?? "—"}</p>
                </div>
                <div>
                  <p className="text-muted-foreground">Loan Amount</p>
                  <p className="font-medium">{e.loan_amount != null ? `₹${e.loan_amount} Cr` : "—"}</p>
                </div>
                <div>
                  <p className="text-muted-foreground">Loan Tenure</p>
                  <p className="font-medium">{e.loan_tenure_months != null ? `${e.loan_tenure_months} months` : "—"}</p>
                </div>
                <div>
                  <p className="text-muted-foreground">Interest Rate</p>
                  <p className="font-medium">{e.interest_rate != null ? `${e.interest_rate}%` : "—"}</p>
                </div>
                <div>
                  <p className="text-muted-foreground">Status</p>
                  <p className="font-medium capitalize">{e.status ?? "—"}</p>
                </div>
              </div>

              <div className="flex justify-end">
                <Button
                  onClick={() => {
                    setStage(2);
                    router.push("/ingestion");
                  }}
                >
                  Continue to Document Ingestion
                  <ChevronRight className="w-4 h-4 ml-1" />
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <StageIndicator />
      <div className="max-w-3xl mx-auto">
        <h1 className="text-3xl font-bold mb-1">Entity Onboarding</h1>
        <p className="text-muted-foreground mb-6">Set up the company profile for credit assessment</p>

        {/* Step indicators */}
        <div className="flex items-center gap-2 mb-8">
          {STEPS.map((step, i) => (
            <div key={i} className="flex items-center gap-2 flex-1">
              <div className={`flex items-center justify-center w-8 h-8 rounded-full text-sm font-medium transition-colors ${
                i < currentStep ? "bg-emerald-100 text-emerald-700" :
                i === currentStep ? "bg-emerald-600 text-white" :
                "bg-muted text-muted-foreground"
              }`}>
                {i < currentStep ? <CheckCircle2 className="w-4 h-4" /> : i + 1}
              </div>
              <span className={`text-sm font-medium hidden sm:block ${i === currentStep ? "text-foreground" : "text-muted-foreground"}`}>
                {step.title}
              </span>
              {i < STEPS.length - 1 && <div className="flex-1 h-px bg-border" />}
            </div>
          ))}
        </div>

        <Card className="rounded-xl shadow-sm shadow-black/[0.02]">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              {(() => { const Icon = STEPS[currentStep].icon; return <Icon className="w-5 h-5" />; })()}
              {STEPS[currentStep].title}
            </CardTitle>
            <CardDescription>{STEPS[currentStep].description}</CardDescription>
          </CardHeader>
          <CardContent>
            {currentStep === 0 && <CompanyDetailsStep data={formData} onChange={updateFormData} />}
            {currentStep === 1 && <FinancialProfileStep data={formData} onChange={updateFormData} />}
            {currentStep === 2 && <LoanDetailsStep data={formData} onChange={updateFormData} />}

            <div className="flex justify-between mt-8">
              <Button variant="outline" onClick={handleBack} disabled={currentStep === 0}>
                <ChevronLeft className="w-4 h-4 mr-1" /> Back
              </Button>
              {currentStep < STEPS.length - 1 ? (
                <Button onClick={handleNext}>
                  Next <ChevronRight className="w-4 h-4 ml-1" />
                </Button>
              ) : (
                <Button onClick={handleSubmit} disabled={isSubmitting}>
                  {isSubmitting ? "Creating..." : "Create Entity & Proceed"}
                </Button>
              )}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
