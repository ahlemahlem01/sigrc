import i18n from '../../i18n';

/** Coaching copy for D1–D8 in the UI language. */
export const stepMeta = (n: number): { title: string; ask: string; why: string; how: string } | undefined =>
  n >= 1 && n <= 8
    ? {
        title: i18n.t(`eightD.step${n}.title`),
        ask: i18n.t(`eightD.step${n}.ask`),
        why: i18n.t(`eightD.step${n}.why`),
        how: i18n.t(`eightD.step${n}.how`),
      }
    : undefined;

export function downloadBlob(blob: Blob, name: string) {
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = name;
  a.click();
  window.URL.revokeObjectURL(url);
}

export function statusLabel(code?: string) {
  switch (String(code || '').toUpperCase()) {
    case 'PENDING_VALIDATION': return { text: i18n.t('eightD.statusPending'), bg: '#fff7ed', color: '#9a3412' };
    case 'CLOSED':
    case 'VALIDATED': return { text: i18n.t('eightD.statusClosed'), bg: '#ecfdf5', color: '#047857' };
    case 'REJECTED': return { text: i18n.t('eightD.statusRejected'), bg: '#fef2f2', color: '#b91c1c' };
    default: return { text: i18n.t('eightD.statusOpen'), bg: '#eff6ff', color: '#1d4ed8' };
  }
}
