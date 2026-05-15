"use client";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";

export default function EmployeeDetail() {
  const { id } = useParams<{ id: string }>();
  const eid = id ? Number(id) : null;

  const [employee, setEmployee] = useState<any>(null);
  const [contracts, setContracts] = useState<any[]>([]);
  const [vacations, setVacations] = useState<any[]>([]);
  const [balance, setBalance] = useState<any>(null);
  const [emergencyContacts, setEmergencyContacts] = useState<any[]>([]);

  useEffect(() => {
    if (!eid || isNaN(eid)) return;
    api.getEmployee(eid).then(setEmployee);
    api.listContracts(eid).then(setContracts);
    api.listVacations(eid).then(setVacations);
    api.vacationBalance(eid).then(setBalance).catch(() => {});
    api.listEmergencyContacts(eid).then(setEmergencyContacts);
  }, [eid]);

  const resolve = async (reqId: number, status: string) => {
    if (!eid) return;
    await api.resolveVacation(reqId, { status, resolver_user_id: 1 });
    api.listVacations(eid).then(setVacations);
    api.vacationBalance(eid).then(setBalance).catch(() => {});
  };

  if (!eid || !employee) return <p className="text-sm text-gray-500">Loading...</p>;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">{employee.first_name} {employee.last_name}</h1>
        <p className="text-gray-500 text-sm">{employee.position} · {employee.department}</p>
      </div>

      <div className="grid grid-cols-3 gap-4 text-sm">
        <Card><CardContent className="pt-4 space-y-1">
          <p className="text-gray-400">Email</p><p>{employee.email}</p>
        </CardContent></Card>
        <Card><CardContent className="pt-4 space-y-1">
          <p className="text-gray-400">Phone</p><p>{employee.phone ?? "—"}</p>
        </CardContent></Card>
        <Card><CardContent className="pt-4 space-y-1">
          <p className="text-gray-400">Hire date</p><p>{employee.hire_date ?? "—"}</p>
        </CardContent></Card>
      </div>

      {/* Contracts */}
      <Card>
        <CardHeader><CardTitle>Contracts</CardTitle></CardHeader>
        <CardContent>
          {contracts.length === 0
            ? <p className="text-sm text-gray-400">No contracts.</p>
            : (
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-left text-gray-500 border-b">
                    <th className="pb-2">Title</th>
                    <th className="pb-2">Salary</th>
                    <th className="pb-2">Start</th>
                    <th className="pb-2">End</th>
                    <th className="pb-2">Status</th>
                  </tr>
                </thead>
                <tbody>
                  {contracts.map((c) => (
                    <tr key={c.id} className="border-b last:border-0">
                      <td className="py-2 font-medium">{c.title}</td>
                      <td className="py-2">{Number(c.salary).toLocaleString()} CHF</td>
                      <td className="py-2 text-gray-600">{c.start_date}</td>
                      <td className="py-2 text-gray-600">{c.end_date ?? "—"}</td>
                      <td className="py-2">
                        <Badge variant={c.is_active ? "secondary" : "outline"}>
                          {c.is_active ? "Active" : "Ended"}
                        </Badge>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
        </CardContent>
      </Card>

      {/* Vacation balance */}
      {balance && (
        <div className="grid grid-cols-3 gap-4 text-sm">
          {[
            { label: "Total days", value: balance.total },
            { label: "Used", value: balance.used },
            { label: "Available", value: balance.available },
          ].map(({ label, value }) => (
            <Card key={label}><CardContent className="pt-4 space-y-1">
              <p className="text-gray-400">{label}</p>
              <p className="text-2xl font-bold">{value}</p>
            </CardContent></Card>
          ))}
        </div>
      )}

      {/* Vacation requests */}
      <Card>
        <CardHeader><CardTitle>Vacation Requests</CardTitle></CardHeader>
        <CardContent>
          {vacations.length === 0
            ? <p className="text-sm text-gray-400">No vacation requests.</p>
            : (
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-left text-gray-500 border-b">
                    <th className="pb-2">From</th>
                    <th className="pb-2">To</th>
                    <th className="pb-2">Days</th>
                    <th className="pb-2">Status</th>
                    <th className="pb-2"></th>
                  </tr>
                </thead>
                <tbody>
                  {vacations.map((v) => (
                    <tr key={v.id} className="border-b last:border-0">
                      <td className="py-2">{v.start_date}</td>
                      <td className="py-2">{v.end_date}</td>
                      <td className="py-2">{v.days_requested}</td>
                      <td className="py-2">
                        <Badge variant={
                          v.status === "approved" ? "secondary"
                          : v.status === "rejected" ? "destructive"
                          : "outline"
                        }>
                          {v.status}
                        </Badge>
                      </td>
                      <td className="py-2 text-right space-x-1">
                        {v.status === "pending" && (
                          <>
                            <Button size="sm" variant="ghost" className="text-green-600"
                              onClick={() => resolve(v.id, "approved")}>Approve</Button>
                            <Button size="sm" variant="ghost" className="text-red-500"
                              onClick={() => resolve(v.id, "rejected")}>Reject</Button>
                          </>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
        </CardContent>
      </Card>

      {/* Emergency contacts */}
      <Card>
        <CardHeader><CardTitle>Emergency Contacts</CardTitle></CardHeader>
        <CardContent>
          {emergencyContacts.length === 0
            ? <p className="text-sm text-gray-400">No emergency contacts.</p>
            : (
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-left text-gray-500 border-b">
                    <th className="pb-2">Name</th>
                    <th className="pb-2">Relationship</th>
                    <th className="pb-2">Phone</th>
                    <th className="pb-2">Email</th>
                  </tr>
                </thead>
                <tbody>
                  {emergencyContacts.map((c) => (
                    <tr key={c.id} className="border-b last:border-0">
                      <td className="py-2 font-medium">{c.name}</td>
                      <td className="py-2 text-gray-600">{c.relationship ?? "—"}</td>
                      <td className="py-2">{c.phone_number ?? "—"}</td>
                      <td className="py-2">{c.email ?? "—"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
        </CardContent>
      </Card>
    </div>
  );
}
