"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

const EMPTY = {
  first_name: "", last_name: "", email: "", phone: "",
  position: "", department: "", hire_date: "",
};

export default function NewEmployeePage() {
  const router = useRouter();
  const [form, setForm] = useState(EMPTY);
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  const set = (k: string) => (e: React.ChangeEvent<HTMLInputElement>) =>
    setForm((f) => ({ ...f, [k]: e.target.value }));

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    try {
      await api.createEmployee(form);
      router.push("/employees");
    } catch (err: any) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="max-w-lg space-y-6">
      <h1 className="text-2xl font-semibold">New Employee</h1>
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
              { key: "hire_date",  label: "Hire date",  type: "date" },
            ].map(({ key, label, required, type }) => (
              <div key={key} className="flex flex-col gap-1">
                <label className="text-sm text-gray-500">{label}</label>
                <input
                  type={type ?? "text"}
                  required={required}
                  value={(form as any)[key]}
                  onChange={set(key)}
                  className="border rounded px-3 py-1.5 text-sm focus:outline-none focus:ring-1 focus:ring-gray-400"
                />
              </div>
            ))}
            {error && <p className="text-sm text-red-500">{error}</p>}
            <div className="flex gap-2 pt-2">
              <Button type="submit" disabled={saving}>
                {saving ? "Saving…" : "Create"}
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
