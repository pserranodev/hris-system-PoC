import type { Metadata } from "next";
import { Geist } from "next/font/google";
import AppShell from "@/components/AppShell";
import "./globals.css";

const geist = Geist({ subsets: ["latin"] });

export const metadata: Metadata = { title: "Flink HRIS" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${geist.className} h-full`}>
      <body className="min-h-full bg-gray-50">
        <AppShell>{children}</AppShell>
      </body>
    </html>
  );
}
