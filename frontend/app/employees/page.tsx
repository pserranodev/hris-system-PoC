"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";

export default function EmployeesPage() {
  const [employees, setEmployees] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const load = () => api.listEmployees().then(setEmployees).finally(() => setLoading(false));
  useEffect(() => { load(); }, []);

  const deactivate = async (id: number, name: string) => {
    if (!confirm(`Deactivate ${name}?`)) return;
    await api.deactivateEmployee(id);
    load();
  };

  if (loading) return <p className="text-sm text-gray-500">Loading...</p>;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Employees</h1>
        <Link href="/employees/new">
          <Button size="sm">+ New Employee</Button>
        </Link>
      </div>

      <Card>
        <CardContent className="pt-4">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-gray-500 border-b">
                <th className="pb-2">Name</th>
                <th className="pb-2">Position</th>
                <th className="pb-2">Department</th>
                <th className="pb-2">Status</th>
                <th className="pb-2"></th>
              </tr>
            </thead>
            <tbody>
              {employees.map((e) => (
                <tr key={e.id} className="border-b last:border-0">
                  <td className="py-2">
                    <Link href={`/employees/${e.id}`} className="hover:underline font-medium">
                      {e.first_name} {e.last_name}
                    </Link>
                    <p className="text-gray-400 text-xs">{e.email}</p>
                  </td>
                  <td className="py-2 text-gray-600">{e.position ?? "—"}</td>
                  <td className="py-2 text-gray-600">{e.department ?? "—"}</td>
                  <td className="py-2">
                    <Badge variant={e.is_active ? "secondary" : "outline"}>
                      {e.is_active ? "Active" : "Inactive"}
                    </Badge>
                  </td>
                  <td className="py-2 text-right space-x-2">
                    <Link href={`/employees/${e.id}/edit`}>
                      <Button variant="ghost" size="sm">Edit</Button>
                    </Link>
                    <Button variant="ghost" size="sm" className="text-red-500"
                      onClick={() => deactivate(e.id, `${e.first_name} ${e.last_name}`)}>
                      Deactivate
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </CardContent>
      </Card>
    </div>
  );
}
