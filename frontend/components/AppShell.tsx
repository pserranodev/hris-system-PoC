"use client";
import { useEffect } from "react";
import { usePathname, useRouter } from "next/navigation";
import Link from "next/link";
import { getToken, clearToken, getTokenPayload } from "@/lib/auth";

export default function AppShell({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    if (pathname === "/login") return;
    if (!getToken()) router.replace("/login");
  }, [pathname]);

  if (pathname === "/login") return <>{children}</>;

  const user = getTokenPayload();

  return (
    <div className="flex min-h-screen">
      <aside className="w-52 bg-white border-r flex flex-col p-4 gap-1 shrink-0">
        <span className="font-semibold text-lg mb-4 px-2">Flink HRIS</span>
        <Link href="/" className="px-2 py-1.5 rounded hover:bg-gray-100 text-sm">
          Dashboard
        </Link>
        <Link href="/employees" className="px-2 py-1.5 rounded hover:bg-gray-100 text-sm">
          Employees
        </Link>
        <div className="mt-auto space-y-1">
          {user && (
            <div className="px-2 py-1.5 text-xs text-gray-400">
              <span className="capitalize">{user.role}</span>
            </div>
          )}
          <button
            onClick={() => { clearToken(); router.replace("/login"); }}
            className="px-2 py-1.5 rounded hover:bg-gray-100 text-sm text-gray-400 w-full text-left"
          >
            Sign out
          </button>
        </div>
      </aside>
      <main className="flex-1 p-8">{children}</main>
    </div>
  );
}
