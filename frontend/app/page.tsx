"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

export default function Dashboard() {
  const [data, setData] = useState<{ active_employees: any[]; expiring_contracts: any[] } | null>(null);

  useEffect(() => { api.dashboard(60).then(setData); }, []);

  if (!data) return <p className="text-sm text-gray-500">Loading...</p>;

  return (
    <div className="space-y-8">
      <h1 className="text-2xl font-semibold">Dashboard</h1>

      <div className="grid grid-cols-2 gap-4">
        <Card>
          <CardHeader><CardTitle className="text-sm text-gray-500">Active Employees</CardTitle></CardHeader>
          <CardContent><p className="text-3xl font-bold">{data.active_employees.length}</p></CardContent>
        </Card>
        <Card>
          <CardHeader><CardTitle className="text-sm text-gray-500">Contracts Expiring (60d)</CardTitle></CardHeader>
          <CardContent><p className="text-3xl font-bold">{data.expiring_contracts.length}</p></CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader><CardTitle>Expiring Contracts</CardTitle></CardHeader>
        <CardContent>
          {data.expiring_contracts.length === 0
            ? <p className="text-sm text-gray-400">No contracts expiring soon.</p>
            : (
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-left text-gray-500 border-b">
                    <th className="pb-2">Employee</th>
                    <th className="pb-2">Title</th>
                    <th className="pb-2">Expires</th>
                    <th className="pb-2">Alert</th>
                  </tr>
                </thead>
                <tbody>
                  {data.expiring_contracts.map((c) => {
                    const days = Math.ceil((new Date(c.end_date).getTime() - Date.now()) / 86400000);
                    return (
                      <tr key={c.id} className="border-b last:border-0">
                        <td className="py-2">
                          <Link href={`/employees/${c.employee_id}`} className="hover:underline font-medium">
                            {c.first_name} {c.last_name}
                          </Link>
                        </td>
                        <td className="py-2 text-gray-600">{c.title}</td>
                        <td className="py-2">{c.end_date}</td>
                        <td className="py-2">
                          <Badge variant={days <= 20 ? "destructive" : "secondary"}>
                            {days}d
                          </Badge>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle>Active Employees</CardTitle></CardHeader>
        <CardContent>
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-gray-500 border-b">
                <th className="pb-2">Name</th>
                <th className="pb-2">Position</th>
                <th className="pb-2">Department</th>
              </tr>
            </thead>
            <tbody>
              {data.active_employees.map((e) => (
                <tr key={e.id} className="border-b last:border-0">
                  <td className="py-2">
                    <Link href={`/employees/${e.id}`} className="hover:underline font-medium">
                      {e.first_name} {e.last_name}
                    </Link>
                  </td>
                  <td className="py-2 text-gray-600">{e.position ?? "—"}</td>
                  <td className="py-2 text-gray-600">{e.department ?? "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </CardContent>
      </Card>
    </div>
  );
}
