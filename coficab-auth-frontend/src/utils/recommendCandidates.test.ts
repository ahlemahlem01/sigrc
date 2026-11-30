import { isRecommendCandidate, rolesOf } from './recommendCandidates';

describe('recommendation candidates', () => {
  it('keeps employees and drops administrators', () => {
    expect(isRecommendCandidate({ roles: ['user'] })).toBe(true);
    expect(isRecommendCandidate({ roles: ['admin'] })).toBe(false);
    expect(isRecommendCandidate({ roles: ['superadmin'] })).toBe(false);
    expect(isRecommendCandidate({ roles: ['user', 'admin'] })).toBe(false);
  });

  it('keeps a person whose roles are unknown', () => {
    expect(isRecommendCandidate({})).toBe(true);
    expect(isRecommendCandidate({ roles: [] })).toBe(true);
  });

  it('reads the roles of the API in any spelling', () => {
    expect(rolesOf({ roles: ['Admin'] })).toEqual(['admin']);
    expect(rolesOf({ Roles: ['User'] })).toEqual(['user']);
    expect(rolesOf({ role: 'SuperAdmin' })).toEqual(['superadmin']);
    expect(rolesOf({})).toEqual([]);
  });
});
