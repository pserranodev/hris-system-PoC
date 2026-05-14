import type { Metadata } from "next";
import { Geist } from "next/font/google";
import Link from "next/link";
import "./globals.css";

const geist = Geist({ subsets: ["latin"] });

export const metadata: Metadata = { title: "Flink HRIS" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${geist.className} h-full`}>
      <body className="min-h-full bg-gray-50">
        <div className="flex min-h-screen">
          <aside className="w-52 bg-white border-r flex flex-col p-4 gap-1 shrink-0">
            <span className="font-semibold text-lg mb-4 px-2">Flink HRIS</span>
            <Link href="/" className="px-2 py-1.5 rounded hover:bg-gray-100 text-sm">
              Dashboard
            </Link>
            <Link href="/employees" className="px-2 py-1.5 rounded hover:bg-gray-100 text-sm">
              Employees
            </Link>
          </aside>
          <main className="flex-1 p-8">{children}</main>
        </div>
      </body>
    </html>
  );
}
