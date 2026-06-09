"use client";

import Link from "next/link";

import { useEffect, useRef, useState } from "react";
import {
  Building2,
  Upload,
  FileSpreadsheet,
  BarChart3,
  Shield,
  Zap,
  Eye,
  Clock,
  Database,
  ArrowRight,
  CheckCircle2,
  ChevronRight,
  FileText,
  TrendingUp,
  Lock,
  Sparkles,
  Timer,
  AlertTriangle,
  ChevronDown,
} from "lucide-react";
import { CredexLogo } from "@/components/CredexLogo";

/* ── Animated counter hook ── */
function useCounter(target: number, duration = 2000, suffix = "") {
  const [count, setCount] = useState(0);
  const ref = useRef<HTMLDivElement>(null);
  const started = useRef(false);

  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting && !started.current) {
          started.current = true;
          const startTime = performance.now();
          const animate = (now: number) => {
            const elapsed = now - startTime;
            const progress = Math.min(elapsed / duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3);
            setCount(Math.round(eased * target));
            if (progress < 1) requestAnimationFrame(animate);
          };
          requestAnimationFrame(animate);
        }
      },
      { threshold: 0.3 }
    );
    if (ref.current) observer.observe(ref.current);
    return () => observer.disconnect();
  }, [target, duration]);

  return { count, ref };
}

/* ── Data ── */
const PIPELINE_STEPS = [
  {
    icon: Building2,
    title: "Entity Onboarding",
    description:
      "Register the corporate borrower with company details, financials, and loan requirements in under 5 minutes.",
    number: "01",
    image: "/images/credit-report.jpg",
    color: "from-emerald-500/20 to-emerald-500/5",
  },
  {
    icon: Upload,
    title: "Document Ingestion",
    description:
      "Upload financial documents — AI auto-classifies ALM, Annual Reports, Shareholding patterns with 95%+ accuracy.",
    number: "02",
    image: "/images/document-scan.jpg",
    color: "from-blue-500/20 to-blue-500/5",
  },
  {
    icon: FileSpreadsheet,
    title: "Data Extraction",
    description:
      "Gemini AI extracts structured data from PDFs — tables, ratios, financials — with configurable schemas.",
    number: "03",
    image: "/images/ai-analysis.jpg",
    color: "from-violet-500/20 to-violet-500/5",
  },
  {
    icon: BarChart3,
    title: "Analysis & Report",
    description:
      "Cross-verification, Five Cs scoring, SWOT analysis, and full Credit Appraisal Memo generation.",
    number: "04",
    image: "/images/financial-charts.jpg",
    color: "from-amber-500/20 to-amber-500/5",
  },
];

const FEATURES = [
  {
    icon: Zap,
    title: "AI-Powered Extraction",
    description:
      "Gemini extracts structured financial data from unstructured PDFs with high accuracy and configurable schemas.",
    gradient: "from-emerald-500 to-teal-600",
  },
  {
    icon: Eye,
    title: "Cross-Verification",
    description:
      "Automatically cross-checks data across multiple documents to catch inconsistencies and red flags.",
    gradient: "from-blue-500 to-indigo-600",
  },
  {
    icon: Shield,
    title: "Five Cs Credit Scoring",
    description:
      "Systematic scoring across Character, Capacity, Capital, Collateral, and Conditions with full rationale.",
    gradient: "from-violet-500 to-purple-600",
  },
  {
    icon: Database,
    title: "Web-Scale Research",
    description:
      "AI scans news, litigation, credit ratings, and regulatory filings for comprehensive due diligence.",
    gradient: "from-amber-500 to-orange-600",
  },
];

const BEFORE_AFTER = [
  {
    label: "Manual Process",
    icon: Timer,
    color: "text-red-500",
    bg: "bg-red-50",
    border: "border-red-200",
    items: [
      "2-3 weeks per credit appraisal",
      "Manual data entry from PDFs",
      "Siloed document review",
      "Subjective credit assessment",
      "Inconsistent report quality",
      "Limited cross-verification",
    ],
  },
  {
    label: "With Credex",
    icon: Sparkles,
    color: "text-emerald-600",
    bg: "bg-emerald-50",
    border: "border-emerald-200",
    items: [
      "Under 4 hours end-to-end",
      "AI extracts data automatically",
      "Unified multi-document analysis",
      "Systematic Five Cs framework",
      "Professional CAM every time",
      "7-point cross-verification",
    ],
  },
];

export default function LandingPage() {
  const stat1 = useCounter(90, 2000);
  const stat2 = useCounter(15, 1500);
  const stat3 = useCounter(4, 1200);
  const stat4 = useCounter(7, 1800);

  return (
    <div className="min-h-screen bg-[#F8F7F4]">
      {/* ── Navbar ── */}
      <nav className="fixed top-0 inset-x-0 z-50 backdrop-blur-xl border-b border-[#E0DDD6]/60 bg-[#F8F7F4]/80">
        <div className="max-w-7xl mx-auto flex items-center justify-between px-6 py-3.5">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg overflow-hidden">
              <CredexLogo className="h-9 w-9 object-contain" />
            </div>
            <span className="text-lg font-bold tracking-tight text-[#1A1A1A]">
              Credex
            </span>
          </div>

          <div className="hidden md:flex items-center gap-8 text-sm font-medium text-[#6B7280]">
            <a href="#how-it-works" className="hover:text-[#1A1A1A] transition-colors">
              How it Works
            </a>
            <a href="#features" className="hover:text-[#1A1A1A] transition-colors">
              Features
            </a>
            <a href="#compare" className="hover:text-[#1A1A1A] transition-colors">
              Why Us
            </a>
            <a href="#impact" className="hover:text-[#1A1A1A] transition-colors">
              Impact
            </a>
          </div>

          <Link
            href="/dashboard"
            className="inline-flex items-center gap-2 rounded-lg bg-[#16613B] px-5 py-2.5 text-sm font-semibold text-white shadow-md shadow-emerald-900/20 transition-all hover:bg-[#124F30] hover:shadow-lg hover:-translate-y-0.5"
          >
            Start Assessment
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
      </nav>

      {/* ── Hero ── */}
      <section className="relative min-h-screen flex items-center overflow-hidden pt-16">
        {/* Background layers */}
        <div className="absolute inset-0 hero-gradient" />
        <div className="absolute inset-0 noise-overlay" />

        {/* Floating orbs */}
        <div className="absolute top-20 left-[10%] w-72 h-72 rounded-full bg-emerald-200/30 blur-3xl animate-float" />
        <div className="absolute bottom-20 right-[15%] w-96 h-96 rounded-full bg-amber-200/20 blur-3xl animate-float delay-300" />
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] rounded-full bg-emerald-100/20 blur-3xl" />

        <div className="relative z-10 max-w-7xl mx-auto px-6 py-20 w-full">
          <div className="grid lg:grid-cols-2 gap-12 lg:gap-20 items-center">
            {/* Left — Copy */}
            <div>
              <div className="animate-fade-in-up opacity-0">
                <div className="inline-flex items-center gap-2 rounded-full bg-white/80 backdrop-blur border border-emerald-200/60 px-4 py-1.5 mb-8 shadow-sm">
                  <div className="h-2 w-2 rounded-full bg-[#16613B] animate-pulse" />
                  <span className="text-xs font-semibold tracking-wide text-[#16613B] uppercase">
                    AI-Powered Credit Decisioning
                  </span>
                </div>
              </div>

              <h1 className="animate-fade-in-up opacity-0 delay-100 text-[3.25rem] lg:text-[4rem] leading-[1.08] tracking-tight text-[#1A1A1A] font-extrabold">
                Credit Appraisal,{" "}
                <span className="relative">
                  <span className="relative z-10 text-[#16613B]">Reimagined</span>
                  <span className="absolute bottom-2 left-0 right-0 h-3 bg-emerald-200/50 -z-0 rounded-full" />
                </span>{" "}
                <br className="hidden lg:block" />
                with AI
              </h1>

              <p className="animate-fade-in-up opacity-0 delay-200 mt-6 text-lg leading-relaxed text-[#555] max-w-lg">
                Transform weeks of manual CAM preparation into hours. Ingest
                documents, extract data, cross-verify, score, and generate
                comprehensive credit reports — all powered by Gemini AI.
              </p>

              <div className="animate-fade-in-up opacity-0 delay-300 mt-10 flex flex-wrap items-center gap-4">
                <Link
                  href="/dashboard"
                  className="group inline-flex items-center gap-2.5 rounded-xl bg-[#16613B] px-7 py-4 text-sm font-semibold text-white shadow-lg shadow-emerald-900/25 transition-all hover:bg-[#124F30] hover:shadow-xl hover:-translate-y-0.5"
                >
                  Begin Assessment
                  <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-1" />
                </Link>
                <a
                  href="#how-it-works"
                  className="inline-flex items-center gap-2 rounded-xl border border-[#E0DDD6] bg-white/80 backdrop-blur px-7 py-4 text-sm font-semibold text-[#1A1A1A] shadow-sm transition-all hover:border-emerald-300 hover:shadow-md hover:-translate-y-0.5"
                >
                  See How it Works
                  <ChevronDown className="h-4 w-4" />
                </a>
              </div>

              <div className="animate-fade-in-up opacity-0 delay-400 mt-10 flex flex-wrap items-center gap-5">
                {[
                  "Document AI Classification",
                  "Five Cs Scoring",
                  "SWOT Generation",
                ].map((item) => (
                  <div
                    key={item}
                    className="flex items-center gap-2 text-sm text-[#555]"
                  >
                    <CheckCircle2 className="h-4 w-4 text-[#16613B] shrink-0" />
                    {item}
                  </div>
                ))}
              </div>
            </div>

            {/* Right — Hero visual */}
            <div className="animate-fade-in opacity-0 delay-300 hidden lg:block">
              <div className="relative">
                {/* Glow behind card */}
                <div className="absolute -inset-4 bg-gradient-to-br from-emerald-400/20 via-transparent to-amber-400/10 rounded-3xl blur-2xl" />

                {/* Main dashboard card */}
                <div className="relative bg-white rounded-2xl border border-[#E0DDD6] shadow-2xl shadow-black/[0.08] overflow-hidden">
                  {/* Browser chrome */}
                  <div className="flex items-center gap-2 px-5 py-3.5 bg-[#FAFAF8] border-b border-[#E0DDD6]">
                    <div className="flex gap-1.5">
                      <div className="h-3 w-3 rounded-full bg-red-400" />
                      <div className="h-3 w-3 rounded-full bg-amber-400" />
                      <div className="h-3 w-3 rounded-full bg-emerald-400" />
                    </div>
                    <div className="ml-4 flex-1 h-7 rounded-md bg-white border border-[#E0DDD6] flex items-center px-3">
                      <Lock className="h-3 w-3 text-[#16613B] mr-2" />
                      <span className="text-xs text-[#999]">
                        credex.ai/analysis
                      </span>
                    </div>
                  </div>

                  {/* Dashboard content */}
                  <div className="p-6">
                    {/* Score header */}
                    <div className="bg-gradient-to-r from-[#16613B] to-[#1a7a4a] rounded-xl p-5 mb-5 text-white">
                      <div className="flex items-center justify-between">
                        <div>
                          <p className="text-emerald-200 text-[10px] font-semibold uppercase tracking-widest">
                            Credit Rating
                          </p>
                          <p className="text-4xl font-extrabold mt-1 tracking-tight">
                            AA
                          </p>
                        </div>
                        <div className="text-right">
                          <p className="text-emerald-200 text-[10px] font-semibold uppercase tracking-widest">
                            Total Score
                          </p>
                          <p className="text-4xl font-extrabold mt-1 tracking-tight">
                            78<span className="text-xl font-bold text-emerald-200">/100</span>
                          </p>
                        </div>
                      </div>
                      <div className="mt-3 flex items-center gap-2 bg-white/10 rounded-lg px-3 py-2">
                        <CheckCircle2 className="h-4 w-4 text-emerald-300" />
                        <span className="text-sm text-emerald-100 font-medium">
                          Recommended: Approve with Monitoring
                        </span>
                      </div>
                    </div>

                    {/* Five Cs bars */}
                    <div className="space-y-3">
                      {[
                        { name: "Character", value: 82, color: "bg-emerald-500" },
                        { name: "Capacity", value: 90, color: "bg-emerald-500" },
                        { name: "Capital", value: 85, color: "bg-emerald-500" },
                        { name: "Collateral", value: 65, color: "bg-amber-500" },
                        { name: "Conditions", value: 72, color: "bg-emerald-500" },
                      ].map((item) => (
                        <div key={item.name}>
                          <div className="flex justify-between text-xs mb-1.5">
                            <span className="font-semibold text-[#1A1A1A]">
                              {item.name}
                            </span>
                            <span className="font-bold text-[#1A1A1A]">
                              {item.value}
                            </span>
                          </div>
                          <div className="h-2.5 rounded-full bg-gray-100 overflow-hidden">
                            <div
                              className={`h-full rounded-full ${item.color} transition-all duration-1000 ease-out`}
                              style={{ width: `${item.value}%` }}
                            />
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>

                {/* Floating badge */}
                <div className="absolute -bottom-4 -left-4 bg-white rounded-xl border border-[#E0DDD6] shadow-lg p-3 flex items-center gap-3 animate-float delay-200">
                  <div className="h-10 w-10 rounded-lg bg-emerald-50 flex items-center justify-center">
                    <TrendingUp className="h-5 w-5 text-[#16613B]" />
                  </div>
                  <div>
                    <p className="text-xs font-bold text-[#1A1A1A]">SWOT Generated</p>
                    <p className="text-[10px] text-[#6B7280]">4 strengths, 2 risks found</p>
                  </div>
                </div>

                {/* Floating badge top-right */}
                <div className="absolute -top-3 -right-3 bg-white rounded-xl border border-[#E0DDD6] shadow-lg p-3 flex items-center gap-3 animate-float delay-500">
                  <div className="h-10 w-10 rounded-lg bg-blue-50 flex items-center justify-center">
                    <FileText className="h-5 w-5 text-blue-600" />
                  </div>
                  <div>
                    <p className="text-xs font-bold text-[#1A1A1A]">CAM Ready</p>
                    <p className="text-[10px] text-[#6B7280]">12 sections, 5 charts</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Bottom scroll indicator */}
        <div className="absolute bottom-8 left-1/2 -translate-x-1/2 animate-bounce">
          <ChevronDown className="h-5 w-5 text-[#6B7280]" />
        </div>
      </section>

      {/* ── Trust Bar ── */}
      <section className="py-8 bg-white border-y border-[#E0DDD6]/60">
        <div className="max-w-7xl mx-auto px-6">
          <div className="flex flex-wrap items-center justify-center gap-8 md:gap-14">
            <p className="text-xs font-semibold tracking-widest text-[#999] uppercase">
              Powered by
            </p>
            {[
              { name: "Gemini AI", icon: Sparkles },
              { name: "CIBIL", icon: Shield },
              { name: "MCA", icon: Building2 },
              { name: "EPFO", icon: Database },
              { name: "eCourts", icon: FileText },
            ].map((item) => {
              const Icon = item.icon;
              return (
                <div
                  key={item.name}
                  className="flex items-center gap-2 text-[#999] hover:text-[#555] transition-colors"
                >
                  <Icon className="h-4 w-4" />
                  <span className="text-sm font-semibold">{item.name}</span>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* ── Explainer Video ── */}
      <section className="py-24 bg-[#F8F7F4]">
        <div className="max-w-4xl mx-auto px-6">
          <div className="text-center mb-12">
            <p className="text-xs font-semibold tracking-widest text-[#C4841D] uppercase mb-3">
              See it in action
            </p>
            <h2 className="text-3xl md:text-4xl font-extrabold text-[#1A1A1A] tracking-tight">
              The 4-Hour Memo
            </h2>
            <p className="mt-4 text-[#6B7280] max-w-xl mx-auto leading-relaxed">
              Watch how Credex transforms weeks of manual credit appraisal into a
              streamlined, AI-powered workflow.
            </p>
          </div>
          <div className="relative rounded-2xl overflow-hidden border border-[#E0DDD6] shadow-2xl shadow-black/[0.08] bg-black">
            <video
              controls
              playsInline
              preload="metadata"
              poster=""
              className="w-full aspect-video"
            >
              <source src="/Credex__The_4-Hour_Memo.mp4" type="video/mp4" />
              Your browser does not support the video tag.
            </video>
          </div>
        </div>
      </section>

      {/* ── How it Works ── */}
      <section id="how-it-works" className="py-28 bg-white relative">
        <div className="max-w-7xl mx-auto px-6">
          <div className="text-center mb-20">
            <p className="text-xs font-semibold tracking-widest text-[#16613B] uppercase mb-3">
              The Pipeline
            </p>
            <h2 className="text-4xl lg:text-5xl font-extrabold tracking-tight text-[#1A1A1A]">
              From Documents to Decision
            </h2>
            <p className="mt-5 text-lg text-[#6B7280] max-w-2xl mx-auto">
              Four systematic stages transform raw financial documents into an
              actionable credit appraisal memo.
            </p>
          </div>

          <div className="space-y-8">
            {PIPELINE_STEPS.map((step, index) => {
              const Icon = step.icon;
              const isEven = index % 2 === 1;
              return (
                <div
                  key={step.title}
                  className={`group grid md:grid-cols-2 gap-8 items-center ${
                    isEven ? "md:direction-rtl" : ""
                  }`}
                >
                  {/* Image side */}
                  <div
                    className={`relative overflow-hidden rounded-2xl shadow-lg ${
                      isEven ? "md:order-2" : ""
                    }`}
                  >
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img
                      src={step.image}
                      alt={step.title}
                      className="w-full h-64 md:h-80 object-cover rounded-2xl transition-transform duration-500 group-hover:scale-105"
                    />
                    {/* Subtle bottom gradient for contrast */}
                    <div className="absolute inset-0 bg-gradient-to-t from-black/20 to-transparent rounded-2xl" />
                    {/* Step number overlay */}
                    <div className="absolute top-4 left-4 z-10 h-12 w-12 rounded-xl bg-white/90 backdrop-blur flex items-center justify-center shadow-lg">
                      <span className="text-lg font-extrabold text-[#16613B]">
                        {step.number}
                      </span>
                    </div>
                  </div>

                  {/* Content side */}
                  <div className={`${isEven ? "md:order-1 md:text-right" : ""} py-4`}>
                    <div
                      className={`inline-flex h-12 w-12 items-center justify-center rounded-xl bg-emerald-50 text-[#16613B] mb-5 group-hover:bg-[#16613B] group-hover:text-white transition-colors`}
                    >
                      <Icon className="h-6 w-6" />
                    </div>
                    <h3 className="text-2xl font-bold text-[#1A1A1A] mb-3">
                      {step.title}
                    </h3>
                    <p className="text-[#6B7280] leading-relaxed text-lg max-w-md">
                      {step.description}
                    </p>
                    {index < PIPELINE_STEPS.length - 1 && (
                      <div className={`mt-6 ${isEven ? "md:justify-end" : ""} flex`}>
                        <div className="flex items-center gap-2 text-sm font-medium text-[#16613B]">
                          <span>Next Step</span>
                          <ChevronRight className="h-4 w-4" />
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* ── Features — Bento Grid ── */}
      <section id="features" className="py-28 bg-[#F8F7F4] relative noise-overlay">
        <div className="relative z-10 max-w-7xl mx-auto px-6">
          <div className="text-center mb-20">
            <p className="text-xs font-semibold tracking-widest text-[#C4841D] uppercase mb-3">
              Capabilities
            </p>
            <h2 className="text-4xl lg:text-5xl font-extrabold tracking-tight text-[#1A1A1A]">
              Intelligence at Every Stage
            </h2>
            <p className="mt-5 text-lg text-[#6B7280] max-w-2xl mx-auto">
              Purpose-built AI modules that handle the heavy lifting of credit
              analysis.
            </p>
          </div>

          {/* Bento grid */}
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-5">
            {/* Large feature card */}
            <div className="lg:col-span-2 lg:row-span-2 group relative overflow-hidden rounded-2xl border border-[#E0DDD6] bg-white shadow-sm transition-all hover:shadow-xl hover:border-emerald-200">
              <div className="relative h-64 lg:h-80 overflow-hidden">
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img
                  src="/images/hero-dashboard.jpg"
                  alt="AI-powered analytics dashboard"
                  className="absolute inset-0 w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-white via-white/20 to-transparent" />
              </div>
              <div className="p-8">
                <div className="inline-flex h-12 w-12 items-center justify-center rounded-xl overflow-hidden mb-5">
                  <CredexLogo className="h-12 w-12 object-contain" />
                </div>
                <h3 className="text-xl font-bold text-[#1A1A1A] mb-2">
                  End-to-End AI Pipeline
                </h3>
                <p className="text-[#6B7280] leading-relaxed max-w-lg">
                  From document upload to final credit report — every step is
                  enhanced by Gemini AI. Automatic classification, structured
                  extraction, cross-document verification, and intelligent
                  scoring work together seamlessly.
                </p>
              </div>
            </div>

            {/* Smaller feature cards */}
            {FEATURES.map((feature) => {
              const Icon = feature.icon;
              return (
                <div
                  key={feature.title}
                  className="group rounded-2xl border border-[#E0DDD6] bg-white p-7 transition-all hover:shadow-xl hover:border-emerald-200 hover:-translate-y-1"
                >
                  <div
                    className={`inline-flex h-12 w-12 items-center justify-center rounded-xl bg-gradient-to-br ${feature.gradient} text-white mb-5 shadow-lg`}
                  >
                    <Icon className="h-6 w-6" />
                  </div>
                  <h3 className="text-lg font-bold text-[#1A1A1A] mb-2">
                    {feature.title}
                  </h3>
                  <p className="text-sm text-[#6B7280] leading-relaxed">
                    {feature.description}
                  </p>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* ── Before vs After ── */}
      <section id="compare" className="py-28 bg-white">
        <div className="max-w-7xl mx-auto px-6">
          <div className="text-center mb-16">
            <p className="text-xs font-semibold tracking-widest text-[#16613B] uppercase mb-3">
              The Difference
            </p>
            <h2 className="text-4xl lg:text-5xl font-extrabold tracking-tight text-[#1A1A1A]">
              Manual vs. AI-Powered
            </h2>
            <p className="mt-5 text-lg text-[#6B7280] max-w-2xl mx-auto">
              See why leading financial institutions are switching to automated
              credit analysis.
            </p>
          </div>

          <div className="grid md:grid-cols-2 gap-6 max-w-4xl mx-auto">
            {BEFORE_AFTER.map((col) => {
              const Icon = col.icon;
              return (
                <div
                  key={col.label}
                  className={`rounded-2xl border ${col.border} ${col.bg} p-8 transition-all hover:shadow-lg`}
                >
                  <div className="flex items-center gap-3 mb-6">
                    <div
                      className={`h-10 w-10 rounded-xl ${col.bg} flex items-center justify-center`}
                    >
                      <Icon className={`h-5 w-5 ${col.color}`} />
                    </div>
                    <h3 className={`text-lg font-bold ${col.color}`}>
                      {col.label}
                    </h3>
                  </div>
                  <ul className="space-y-3.5">
                    {col.items.map((item) => (
                      <li key={item} className="flex items-start gap-3">
                        {col.color.includes("red") ? (
                          <AlertTriangle className="h-4 w-4 text-red-400 mt-0.5 shrink-0" />
                        ) : (
                          <CheckCircle2 className="h-4 w-4 text-emerald-500 mt-0.5 shrink-0" />
                        )}
                        <span className="text-sm text-[#555] leading-relaxed">
                          {item}
                        </span>
                      </li>
                    ))}
                  </ul>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* ── Stats ── */}
      <section id="impact" className="py-24 bg-[#16613B] relative overflow-hidden">
        {/* Decorative blobs */}
        <div className="absolute inset-0">
          <div className="absolute top-0 left-[20%] w-80 h-80 rounded-full bg-white/[0.05] blur-3xl" />
          <div className="absolute bottom-0 right-[20%] w-96 h-96 rounded-full bg-white/[0.03] blur-3xl" />
        </div>

        <div className="relative z-10 max-w-7xl mx-auto px-6">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-extrabold text-white tracking-tight">
              Measurable Impact
            </h2>
            <p className="mt-3 text-emerald-200 text-lg">
              Numbers that speak for themselves
            </p>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
            {[
              {
                ref: stat1.ref,
                count: stat1.count,
                suffix: "%",
                label: "Time Reduction",
                sublabel: "vs. manual CAM preparation",
              },
              {
                ref: stat2.ref,
                count: stat2.count,
                suffix: "+",
                label: "Data Sources",
                sublabel: "integrated & analysed",
              },
              {
                ref: stat3.ref,
                count: stat3.count,
                prefix: "<",
                suffix: "hrs",
                label: "CAM Ready",
                sublabel: "end-to-end turnaround",
              },
              {
                ref: stat4.ref,
                count: stat4.count,
                suffix: "",
                label: "Cross-Checks",
                sublabel: "automated verifications",
              },
            ].map((stat) => (
              <div key={stat.label} className="text-center" ref={stat.ref}>
                <p className="text-5xl md:text-6xl font-extrabold text-white tracking-tight">
                  {stat.prefix || ""}
                  {stat.count}
                  {stat.suffix}
                </p>
                <p className="mt-3 text-sm font-semibold text-emerald-100">
                  {stat.label}
                </p>
                <p className="text-xs text-emerald-200/70 mt-0.5">
                  {stat.sublabel}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── Workflow showcase with image ── */}
      <section className="py-28 bg-[#F8F7F4] noise-overlay relative">
        <div className="relative z-10 max-w-7xl mx-auto px-6">
          <div className="grid lg:grid-cols-2 gap-16 items-center">
            <div className="relative rounded-2xl overflow-hidden shadow-2xl shadow-black/[0.08]">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src="/images/team-meeting.jpg"
                alt="Credit analysis team collaboration"
                className="w-full h-auto object-cover"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-[#1A1A1A]/40 to-transparent" />
              <div className="absolute bottom-6 left-6 right-6">
                <div className="bg-white/95 backdrop-blur rounded-xl p-4 shadow-lg">
                  <div className="flex items-center gap-3">
                    <div className="h-10 w-10 rounded-lg bg-[#16613B] flex items-center justify-center">
                      <FileText className="h-5 w-5 text-white" />
                    </div>
                    <div>
                      <p className="text-sm font-bold text-[#1A1A1A]">
                        Credit Report Generated
                      </p>
                      <p className="text-xs text-[#6B7280]">
                        12 sections with charts &bull; Ready for committee
                        review
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div>
              <p className="text-xs font-semibold tracking-widest text-[#C4841D] uppercase mb-3">
                Built for Credit Teams
              </p>
              <h2 className="text-4xl font-extrabold tracking-tight text-[#1A1A1A] mb-6">
                Professional Reports, Every Time
              </h2>
              <p className="text-lg text-[#6B7280] leading-relaxed mb-8">
                Generate comprehensive Credit Appraisal Memos with embedded
                charts, financial analysis, and AI-powered insights. Download as
                DOCX ready for committee presentation.
              </p>

              <div className="space-y-4">
                {[
                  {
                    icon: BarChart3,
                    title: "Embedded Visualizations",
                    desc: "Radar charts, financial bars, ratio gauges, shareholding donuts",
                  },
                  {
                    icon: Shield,
                    title: "Systematic Scoring",
                    desc: "Five Cs framework with weighted components and rationale",
                  },
                  {
                    icon: Eye,
                    title: "Cross-Verified Data",
                    desc: "7-point verification across all uploaded documents",
                  },
                ].map((item) => {
                  const Icon = item.icon;
                  return (
                    <div key={item.title} className="flex items-start gap-4">
                      <div className="h-10 w-10 rounded-lg bg-emerald-50 flex items-center justify-center shrink-0">
                        <Icon className="h-5 w-5 text-[#16613B]" />
                      </div>
                      <div>
                        <h4 className="font-bold text-[#1A1A1A]">
                          {item.title}
                        </h4>
                        <p className="text-sm text-[#6B7280]">{item.desc}</p>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* ── CTA ── */}
      <section className="py-28 bg-white relative overflow-hidden">
        {/* Background decoration */}
        <div className="absolute inset-0">
          <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[800px] h-[800px] rounded-full bg-emerald-50/50 blur-3xl" />
        </div>

        <div className="relative z-10 max-w-3xl mx-auto px-6 text-center">
          <div className="inline-flex items-center gap-2 rounded-full bg-amber-50 border border-amber-200 px-4 py-1.5 mb-8 shadow-sm">
            <Clock className="h-3.5 w-3.5 text-[#C4841D]" />
            <span className="text-xs font-semibold text-[#C4841D]">
              Reduce CAM prep from weeks to hours
            </span>
          </div>
          <h2 className="text-4xl lg:text-5xl font-extrabold tracking-tight text-[#1A1A1A] mb-5">
            Ready to Transform Your{" "}
            <span className="text-[#16613B]">Credit Process?</span>
          </h2>
          <p className="text-lg text-[#6B7280] mb-12 max-w-xl mx-auto">
            Start with a single entity assessment and see how AI-driven analysis
            produces comprehensive credit appraisal memos in hours, not weeks.
          </p>
          <Link
            href="/dashboard"
            className="group inline-flex items-center gap-3 rounded-xl bg-[#16613B] px-10 py-5 text-base font-semibold text-white shadow-xl shadow-emerald-900/25 transition-all hover:bg-[#124F30] hover:shadow-2xl hover:-translate-y-1"
          >
            Start Your First Assessment
            <ArrowRight className="h-5 w-5 transition-transform group-hover:translate-x-1" />
          </Link>
          <p className="mt-6 text-sm text-[#999]">
            No signup required &bull; Free to use &bull; Instant results
          </p>
        </div>
      </section>

      {/* ── Footer ── */}
      <footer className="border-t border-[#E0DDD6] bg-[#FAFAF8] py-10">
        <div className="max-w-7xl mx-auto px-6">
          <div className="flex flex-col md:flex-row items-center justify-between gap-4">
            <div className="flex items-center gap-2.5">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg overflow-hidden">
                <CredexLogo className="h-8 w-8 object-contain" />
              </div>
              <span className="text-sm font-bold text-[#1A1A1A]">
                Credex
              </span>
            </div>
            <p className="text-xs text-[#999]">
              AI-Powered Credit Decisioning Engine &bull; Built for Indian
              Financial Institutions
            </p>
            <div className="flex items-center gap-6 text-xs text-[#999]">
              <span>Powered by Gemini AI</span>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}
