/**
 * Talq API client — wraps fetch with auth headers.
 * In production, use openapi-typescript-codegen to generate typed endpoints.
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

class TalqClient {
  private token: string | null = null;

  setToken(token: string) {
    this.token = token;
  }

  private async request<T>(path: string, options: RequestInit = {}): Promise<T> {
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
      ...((options.headers as Record<string, string>) || {}),
    };

    if (this.token) {
      headers["Authorization"] = `Bearer ${this.token}`;
    }

    const response = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: "Request failed" }));
      throw new ApiError(response.status, error.detail || error.title || "Unknown error");
    }

    if (response.status === 204) return undefined as T;
    return response.json();
  }

  // Auth
  async exchangeToken(clerkToken: string) {
    return this.request<{ user: any; token: string }>("/auth/exchange", {
      method: "POST",
      body: JSON.stringify({ clerk_token: clerkToken }),
    });
  }

  async getMe() {
    return this.request<{ user: any; plan: string; usage: any }>("/auth/me");
  }

  // Panels
  async listPanels() {
    return this.request<any[]>("/panels");
  }

  async createPanel(name: string, event?: string) {
    return this.request<any>("/panels", {
      method: "POST",
      body: JSON.stringify({ name, event }),
    });
  }

  // Usage
  async getCurrentUsage() {
    return this.request<any>("/usage/current");
  }

  // Org
  async getOrgMembers(orgId: string) {
    return this.request<any[]>(`/orgs/${orgId}/members`);
  }

  async getOrgAnalytics(orgId: string) {
    return this.request<any>(`/orgs/${orgId}/analytics`);
  }

  async updateByoKeys(orgId: string, keys: Record<string, string>) {
    return this.request<any>(`/orgs/${orgId}/byo-keys`, {
      method: "PUT",
      body: JSON.stringify(keys),
    });
  }
}

class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

export const api = new TalqClient();
export { ApiError };
