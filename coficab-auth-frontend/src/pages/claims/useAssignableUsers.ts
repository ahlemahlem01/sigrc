import { useEffect, useState } from 'react';
import { getUsersForAssignment } from '../../services/actionPlanService';
import { rolesOf } from '../../utils/recommendCandidates';
import type { AssignableUserOption } from './ClaimEditModal';

/** One user of the administration API as an option of the assignment list (shared by the claims directory and the creation form). */
export function mapAssignableUser(u: any): AssignableUserOption {
  const id = String(u.id ?? u.userId ?? '');
  const label = u.fullName || [u.firstName, u.lastName].filter(Boolean).join(' ').trim() || u.email || id;
  return {
    id,
    label,
    email: u.email ? String(u.email) : undefined,
    roles: rolesOf(u),
    department: u.department ?? u.Department ?? undefined,
    departmentId: u.departmentId ? String(u.departmentId) : u.DepartmentId ? String(u.DepartmentId) : undefined,
  };
}

/** The list the API returns, whatever its envelope (array, `$values`, `items`). */
export function usersFromResponse(data: any): any[] {
  return Array.isArray(data) ? data : (data?.$values ?? data?.items ?? []);
}

/** People an administrator can assign a claim to. Empty (and no request) unless `canAssign`. */
export function useAssignableUsers(accessToken: string | null | undefined, canAssign: boolean): AssignableUserOption[] {
  const [users, setUsers] = useState<AssignableUserOption[]>([]);
  useEffect(() => {
    if (!accessToken || !canAssign) {
      setUsers([]);
      return;
    }
    let cancelled = false;
    (async () => {
      try {
        const res = await getUsersForAssignment(accessToken);
        if (cancelled) return;
        setUsers(usersFromResponse(res.data).map(mapAssignableUser).filter((u) => u.id));
      } catch {
        if (!cancelled) setUsers([]);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [accessToken, canAssign]);
  return users;
}
