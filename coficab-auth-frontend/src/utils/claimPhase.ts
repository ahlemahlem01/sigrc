import { Claim } from '../types/qualityAnalysis';
import { resolveClaimStatus } from './Claimutils';

/** Phase of a claim in the directory (pure rules, no state): validated, rejected, closed, open. */
export const isValidatedClaim = (claim: Claim): boolean => resolveClaimStatus(claim) === 'VALIDATED';

export const isRejectedClaim = (claim: Claim): boolean => resolveClaimStatus(claim) === 'REJECTED';

export const isClosedClaim = (claim: Claim): boolean => {
  const resolved = resolveClaimStatus(claim);
  return resolved === 'CLOTUREE' || resolved === 'CLOSED';
};

export const isOpenClaim = (claim: Claim): boolean => {
  if (resolveClaimStatus(claim) === 'DRAFT') return false;
  return !isValidatedClaim(claim) && !isClosedClaim(claim) && !isRejectedClaim(claim);
};
