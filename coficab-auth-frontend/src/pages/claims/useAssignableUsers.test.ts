import { mapAssignableUser, usersFromResponse } from './useAssignableUsers';

describe('assignable users', () => {
  it('reads the list in any envelope', () => {
    expect(usersFromResponse([{ id: 'a' }])).toEqual([{ id: 'a' }]);
    expect(usersFromResponse({ $values: [{ id: 'b' }] })).toEqual([{ id: 'b' }]);
    expect(usersFromResponse({ items: [{ id: 'c' }] })).toEqual([{ id: 'c' }]);
    expect(usersFromResponse(null)).toEqual([]);
  });

  it('builds the option with the best available name and the roles', () => {
    expect(mapAssignableUser({ id: 'u1', fullName: 'Ines Gharbi', email: 'i@c.tn', roles: ['User'], departmentId: 7 })).toEqual({
      id: 'u1', label: 'Ines Gharbi', email: 'i@c.tn', roles: ['user'], department: undefined, departmentId: '7',
    });
    expect(mapAssignableUser({ userId: 'u2', firstName: 'Aya', lastName: 'Mabrouk' }).label).toBe('Aya Mabrouk');
    expect(mapAssignableUser({ id: 'u3', email: 'x@c.tn' }).label).toBe('x@c.tn');
    expect(mapAssignableUser({ id: 'u4' }).label).toBe('u4');
  });
});
