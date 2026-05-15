import { getToken, clearToken } from "@/lib/auth";

const BASE = "http://localhost:8000";

async function request(path: string, options?: RequestInit) {
  const token = getToken();
  const res = await fetch(`${BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    ...options,
  });

  if (res.status === 401) {
    clearToken();
    window.location.href = "/login";
    throw new Error("Unauthorized");
  }
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail ?? `HTTP ${res.status}`);
  }
  if (res.status === 204) return null;
  return res.json();
}

export const api = {
  // Auth
  login: (data: { email: string; password: string }) =>
    request("/auth/login", { method: "POST", body: JSON.stringify(data) }),
  me: () => request("/auth/me"),

  // Dashboard
  dashboard: (withinDays = 30) =>
    request(`/dashboard?within_days=${withinDays}`),

  // Employees
  listEmployees: () => request("/employees"),
  getEmployee: (id: number) => request(`/employees/${id}`),
  createEmployee: (data: object) =>
    request("/employees", { method: "POST", body: JSON.stringify(data) }),
  updateEmployee: (id: number, data: object) =>
    request(`/employees/${id}`, { method: "PUT", body: JSON.stringify(data) }),
  deactivateEmployee: (id: number) =>
    request(`/employees/${id}`, { method: "DELETE" }),

  // Contracts
  listContracts: (employeeId: number) =>
    request(`/employees/${employeeId}/contracts`),
  createContract: (employeeId: number, data: object) =>
    request(`/employees/${employeeId}/contracts`, {
      method: "POST",
      body: JSON.stringify(data),
    }),
  deactivateContract: (contractId: number) =>
    request(`/contracts/${contractId}`, { method: "DELETE" }),

  // Vacations
  listVacations: (employeeId: number) =>
    request(`/employees/${employeeId}/vacations`),
  vacationBalance: (employeeId: number) =>
    request(`/employees/${employeeId}/vacations/balance`),
  requestVacation: (employeeId: number, data: object) =>
    request(`/employees/${employeeId}/vacations`, {
      method: "POST",
      body: JSON.stringify(data),
    }),
  resolveVacation: (requestId: number, data: object) =>
    request(`/vacations/${requestId}/resolve`, {
      method: "PATCH",
      body: JSON.stringify(data),
    }),

  // Emergency contacts
  listEmergencyContacts: (employeeId: number) =>
    request(`/employees/${employeeId}/emergency-contacts`),
};
