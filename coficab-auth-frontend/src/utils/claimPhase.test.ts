import { isClosedClaim, isOpenClaim, isRejectedClaim, isValidatedClaim } from './claimPhase';

const claim = (statusCode: string) => ({ statusCode } as any);

describe('claim phases', () => {
  it('recognises a closed claim', () => {
    expect(isClosedClaim(claim('CLOTUREE'))).toBe(true);
    expect(isClosedClaim(claim('EN_ANALYSE'))).toBe(false);
  });

  it('recognises a validated and a rejected claim', () => {
    expect(isValidatedClaim(claim('VALIDATED'))).toBe(true);
    expect(isRejectedClaim(claim('REJECTED'))).toBe(true);
    expect(isRejectedClaim(claim('VALIDATED'))).toBe(false);
  });

  it('counts as open what is neither a draft, nor validated, closed or rejected', () => {
    expect(isOpenClaim(claim('EN_ANALYSE'))).toBe(true);
    expect(isOpenClaim(claim('ASSIGNED'))).toBe(true);
    expect(isOpenClaim(claim('CLOTUREE'))).toBe(false);
    expect(isOpenClaim(claim('VALIDATED'))).toBe(false);
    expect(isOpenClaim(claim('REJECTED'))).toBe(false);
    expect(isOpenClaim(claim('DRAFT'))).toBe(false);
  });
});
