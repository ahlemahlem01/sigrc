import React from 'react';

/** Brand blue used by the 8D dossier screens (also referenced by the stylesheet below). */
export const NAVY = '#000168';

/** Stylesheet of the 8D dossier page, kept out of EightDPage.tsx so that the page file only holds behaviour and layout. */
export const EightDStyles: React.FC = () => (
  <style>{`
        .e8d-page { font-family: Inter, system-ui, sans-serif; color: #0f172a; background: #f4f6fb; min-height: calc(100dvh - 56px); padding: 16px; }
        .e8d-wrap { max-width: 1120px; margin: 0 auto; }
        .e8d-wrap.wide { max-width: min(1320px, 100%); }
        .e8d-top { display: flex; justify-content: space-between; gap: 12px; align-items: flex-start; margin-bottom: 14px; }
        .e8d-btn { display: inline-flex; align-items: center; gap: 6px; border-radius: 8px; padding: 8px 12px; font-size: 13px; font-weight: 650; cursor: pointer; border: 1px solid #d6dbe6; background: #fff; font-family: inherit; color: #0f172a; }
        .e8d-btn:disabled { opacity: .55; cursor: not-allowed; }
        .e8d-btn.primary { background: ${NAVY}; color: #fff; border-color: ${NAVY}; }
        .e8d-btn.ok { background: #047857; color: #fff; border-color: #047857; }
        .e8d-btn.warn { color: #9a3412; border-color: #fdba74; }
        .e8d-btn.ghost { background: transparent; }
        .e8d-kicker { font-size: 11px; letter-spacing: .08em; text-transform: uppercase; color: #64748b; font-weight: 700; margin-top: 10px; }
        .e8d-title { margin: 4px 0 6px; font-size: 22px; color: ${NAVY}; line-height: 1.25; }
        .e8d-sub { margin: 0; color: #64748b; font-size: 13px; display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
        .e8d-pill { display: inline-flex; align-items: center; border-radius: 999px; padding: 3px 9px; font-size: 11px; font-weight: 700; }
        .e8d-progress { height: 6px; background: #e2e8f0; border-radius: 99px; overflow: hidden; margin: 12px 0 16px; }
        .e8d-progress > span { display: block; height: 100%; background: ${NAVY}; border-radius: 99px; }
        .e8d-rail { display: grid; grid-template-columns: repeat(9, minmax(0, 1fr)); margin: 4px 0 18px; }
        .e8d-dot { position: relative; background: none; border: 0; padding: 0 2px; text-align: center; cursor: pointer; font-family: inherit; min-width: 0; }
        .e8d-dot::before { content: ''; position: absolute; top: 15px; right: 50%; width: 100%; height: 2px; background: #e2e8f0; }
        .e8d-dot:first-child::before { display: none; }
        .e8d-dot.done::before { background: #34d399; }
        .e8d-dot b { position: relative; z-index: 1; display: inline-flex; align-items: center; justify-content: center; width: 30px; height: 30px; border-radius: 50%; border: 2px solid #cbd5e1; background: #fff; color: #64748b; font-size: 11px; font-weight: 800; letter-spacing: 0; }
        .e8d-dot.done b { background: #10b981; border-color: #10b981; color: #fff; }
        .e8d-dot.on b { background: ${NAVY}; border-color: ${NAVY}; color: #fff; box-shadow: 0 0 0 4px rgba(0,1,104,.14); }
        .e8d-dot.wait { cursor: not-allowed; }
        .e8d-dot.wait b { background: #f1f5f9; border-color: #e2e8f0; color: #94a3b8; }
        .e8d-dot span { display: none; margin-top: 6px; font-size: 11px; font-weight: 600; color: #475569; line-height: 1.2; }
        .e8d-dot.on span { color: ${NAVY}; font-weight: 750; }
        @media (min-width: 900px) { .e8d-dot span { display: block; } }
        .e8d-origin { font-size: 11px; color: #94a3b8; margin: 4px 0 0; line-height: 1.35; }
        .e8d-origin span { color: #64748b; font-style: italic; }
        .e8d-origin em { font-style: normal; color: #94a3b8; }
        .e8d-layout { display: grid; grid-template-columns: minmax(0, 1fr) 280px; gap: 14px; align-items: start; }
        .e8d-layout.d8 { grid-template-columns: 1fr; }
        .e8d-card, .e8d-coach { background: #fff; border: 1px solid #e2e8f0; border-radius: 14px; padding: 18px 18px 16px; }
        .e8d-mission { margin: 0 0 14px; padding: 12px 14px; border-radius: 12px; background: #eef2ff; border: 1px solid #c7d2fe; }
        .e8d-mission h2 { margin: 0 0 4px; font-size: 18px; color: ${NAVY}; }
        .e8d-mission p { margin: 0; font-size: 13.5px; color: #334155; line-height: 1.45; }
        .e8d-label { display: block; font-size: 12px; font-weight: 700; color: #475569; margin: 12px 0 5px; }
        .e8d-input, .e8d-area { width: 100%; box-sizing: border-box; border: 1px solid #cbd5e1; border-radius: 9px; padding: 9px 11px; font-size: 14px; font-family: inherit; background: #fff; }
        .e8d-area { min-height: 84px; resize: vertical; }
        .e8d-alert { padding: 10px 12px; border-radius: 10px; margin-bottom: 12px; font-size: 13px; display: flex; gap: 8px; align-items: center; }
        .e8d-alert.err { background: #fef2f2; color: #b91c1c; border: 1px solid #fecaca; }
        .e8d-alert.ok { background: #ecfdf5; color: #047857; border: 1px solid #a7f3d0; }
        .e8d-hint { font-size: 13px; color: #64748b; margin: 0 0 10px; line-height: 1.45; }
        .e8d-chips { display: flex; flex-wrap: wrap; gap: 6px; margin: 6px 0 4px; }
        .e8d-chip { border: 1px dashed #cbd5e1; background: #f8fafc; border-radius: 999px; padding: 4px 10px; font-size: 12px; cursor: pointer; font-family: inherit; }
        .e8d-tool { display: flex; justify-content: space-between; gap: 10px; align-items: center; border: 1px solid #e2e8f0; border-radius: 12px; padding: 12px; margin-bottom: 8px; }
        .e8d-tool b { display: block; font-size: 14px; }
        .e8d-ok { color: #047857; font-size: 12px; font-weight: 700; }
        .e8d-wait { color: #9a3412; font-size: 12px; font-weight: 700; }
        .e8d-ica { border: 1px solid #e2e8f0; border-radius: 12px; margin-bottom: 8px; background: #fff; overflow: hidden; }
        .e8d-ica.done { border-color: #a7f3d0; background: #f0fdf4; }
        .e8d-ica.doing { border-color: #fde68a; background: #fffbeb; }
        .e8d-ica-head { width: 100%; display: flex; gap: 10px; align-items: center; padding: 11px 12px; border: none; background: transparent; text-align: left; cursor: pointer; font-family: inherit; }
        .e8d-ica-body { padding: 0 12px 12px; }
        .e8d-ica-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
        .e8d-status { border: 1px solid #cbd5e1; background: #fff; border-radius: 999px; padding: 4px 10px; font-size: 11px; font-weight: 700; cursor: pointer; font-family: inherit; flex-shrink: 0; }
        .e8d-check { display: flex; align-items: flex-start; gap: 8px; margin-top: 12px; font-size: 13.5px; line-height: 1.4; }
        .e8d-pdf { margin-top: 14px; border: 1px solid #c7d2fe; border-radius: 12px; padding: 14px; background: #f8fafc; }
        .e8d-pdf-frame { width: 100%; height: min(90dvh, 1200px); min-height: 760px; border: 1px solid #e2e8f0; border-radius: 8px; margin-top: 12px; background: #fff; }
        .e8d-pdf-empty { min-height: 220px; display: flex; align-items: center; justify-content: center; text-align: center; color: #64748b; font-size: 13px; padding: 20px; }
        .e8d-coach h3 { margin: 0 0 8px; font-size: 13px; color: ${NAVY}; }
        .e8d-coach p { margin: 0 0 10px; font-size: 13px; color: #475569; line-height: 1.5; }
        .e8d-blockers { margin: 14px 0 0; padding: 0; list-style: none; }
        .e8d-blockers li { font-size: 12.5px; color: #9a3412; padding: 6px 0; border-top: 1px solid #f1f5f9; }
        .e8d-foot { margin-top: 16px; background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px; padding: 12px 14px; }
        .e8d-foot-in { display: flex; justify-content: space-between; gap: 8px; flex-wrap: wrap; align-items: center; }
        .e8d-savestate { font-size: 12px; color: #64748b; }
        .e8d-savestate.dirty { color: #9a3412; }
        .e8d-need { margin: 0 0 10px; padding: 9px 12px; border-radius: 10px; background: #fff7ed; border: 1px solid #fed7aa; color: #9a3412; font-size: 12.5px; }
        .e8d-need ul { margin: 4px 0 0; padding-left: 18px; }
        .e8d-d4prog { margin-bottom: 10px; font-size: 12.5px; font-weight: 650; color: #475569; }
        .e8d-d4prog .e8d-progress { margin: 6px 0 8px; }
        .e8d-lockbox { padding: 16px; border-radius: 12px; background: #f8fafc; border: 1px dashed #cbd5e1; color: #475569; font-size: 14px; line-height: 1.5; }
        @media (max-width: 900px) {
          .e8d-layout { grid-template-columns: 1fr; }
          .e8d-ica-grid { grid-template-columns: 1fr; }
          .e8d-pdf-frame { height: 78dvh; min-height: 520px; }
        }
  `}</style>
);
