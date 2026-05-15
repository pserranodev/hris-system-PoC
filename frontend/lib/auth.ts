const KEY = "token";

export const getToken = (): string | null =>
  typeof window !== "undefined" ? localStorage.getItem(KEY) : null;

export const setToken = (t: string): void => localStorage.setItem(KEY, t);

export const clearToken = (): void => localStorage.removeItem(KEY);

export const getTokenPayload = (): { sub: string; role: string } | null => {
  const token = getToken();
  if (!token) return null;
  try {
    return JSON.parse(atob(token.split(".")[1]));
  } catch {
    return null;
  }
};
