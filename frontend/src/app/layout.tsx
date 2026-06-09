import type { Metadata } from "next";
import { Inter } from "next/font/google";
import { Toaster } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import Chatbot from "@/components/chatbot/Chatbot";
import "./globals.css";

const inter = Inter({
  variable: "--font-sans",
  subsets: ["latin"],
  weight: ["400", "500", "600", "700", "800", "900"],
});

export const metadata: Metadata = {
  title: "Credex | AI-Powered Credit Assessment",
  description:
    "Transform credit appraisal from weeks to hours with AI-driven document analysis, cross-verification, and intelligent scoring.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={inter.variable}>
      <body className="antialiased">
        <TooltipProvider>
          {children}
          <Toaster position="top-right" richColors />
          <Chatbot />
        </TooltipProvider>
      </body>
    </html>
  );
}
