/** Who the recommendation model may propose for a claim: employees (role "user"). Administrators and super-administrators
 *  assign claims but are not candidates, and the model has no punctuality history that makes sense for them. A person whose roles are
 *  unknown stays a candidate (the list never silently empties because of a missing field). */
const ADMIN_ROLES = new Set(['admin', 'superadmin']);

export function rolesOf(raw: any): string[] {
  const roles = raw?.roles ?? raw?.Roles ?? (raw?.role ? [raw.role] : []);
  return (Array.isArray(roles) ? roles : [roles]).map((r) => String(r ?? '').trim().toLowerCase()).filter(Boolean);
}

export function isRecommendCandidate(user: { roles?: string[] }): boolean {
  const roles = user.roles ?? [];
  return !roles.some((r) => ADMIN_ROLES.has(r));
}
