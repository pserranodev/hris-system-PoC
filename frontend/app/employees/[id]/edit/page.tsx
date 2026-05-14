"use client";
import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

export default function EditEmployeePage() {
  const { id } = useParams<{ id: string }>();
  const eid = id ? Number(id) : null;
  const router = useRouter();

  const [form, setForm] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!eid || isNaN(eid)) return;
    api.getEmployee(eid).then((e) =>
      setForm({
        first_name: e.first_name ?? "",
        last_name:  e.last_name  ?? "",
        email:      e.email      ?? "",
        phone:      e.phone      ?? "",
        position:   e.position   ?? "",
        department: e.department ?? "",
      })
    );
  }, [eid]);

  const set = (k: string) => (e: React.ChangeEvent<HTMLInputElement>) =>
    setForm((f: any) => ({ ...f, [k]: e.target.value }));

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!eid) return;
    setSaving(true);
    setError(null);
    try {
      await api.updateEmployee(eid, form);
      router.push(`/employees/${eid}`);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  if (!form) return <p className="text-sm text-gray-500">Loading...</p>;

  return (
    <div className="max-w-lg space-y-6">
      <h1 className="text-2xl font-semibold">Edit Employee</h1>
      <Card>
        <CardContent className="pt-6">
          <form onSubmit={submit} className="space-y-4">
            {[
              { key: "first_name", label: "First name", required: true },
              { key: "last_name",  label: "Last name",  required: true },
              { key: "email",      label: "Email",      required: true, type: "email" },
              { key: "phone",      label: "Phone" },
              { key: "position",   label: "Position" },
              { key: "department", label: "Department" },
            ].map(({ key, label, required, type }) => (
              <div key={key} className="flex flex-col gap-1">
                <label className="text-sm text-gray-500">{label}</label>
                <input
                  type={type ?? "text"}
                  required={required}
                  value={form[key]}
                  onChange={set(key)}
                  className="border rounded px-3 py-1.5 text-sm focus:outline-none focus:ring-1 focus:ring-gray-400"
                />
              </div>
            ))}
            {error && <p className="text-sm text-red-500">{error}</p>}
            <div className="flex gap-2 pt-2">
              <Button type="submit" disabled={saving}>
                {saving ? "Saving…" : "Save changes"}
              </Button>
              <Button type="button" variant="ghost" onClick={() => router.back()}>
                Cancel
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
