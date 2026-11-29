import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, OffthreadVideo, staticFile, useCurrentFrame } from "remotion";
import { loadFonts } from "../story/LineupPan";

// LIVE-Video (9,7 s): "Heute mit dem ganzen Team um 17:30 live, reichlich Longsleeves, letzte Chance".
// Hook HEUTE LIVE mit Schlag über den fliegenden Tüten, ein Übergang, LIVE-Karte 17:30 mit "Erinnern",
// Longsleeves dezent als kurze Bildkarte mit leisem Whoosh, LETZTE CHANCE als Stempel, Trackie + Free Longsleeve.
// Bild ohne Farbkorrektur, Zoom aus 1440er Proxy. Ton: scripts/live_mix.py (Stimme unverändert).
export const LV = { fps: 60, width: 1080, height: 1920 };
const f = (s: number) => Math.round(s * LV.fps);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const OUT = Easing.out(Easing.exp);
const IO = Easing.inOut(Easing.cubic);
const ease = (t: number, a: number, len = 0.25, e = OUT) => interpolate(t, [a, a + len], [0, 1], { ...clamp, easing: e });
const inOut = (t: number, a: number, e: number, len = 0.25) => ease(t, a, len) * (1 - interpolate(t, [e - 0.15, e], [0, 1], clamp));
const RED = "#E3262B";
const TT_RED = "#FE2C55";
export const LV_TOTAL = 9.72;
export const LV_FRAMES = f(LV_TOTAL);

const CAP_SRC: [string, number][] = [
  ["MIT DEM", 1.54], ["GANZEN TEAM", 1.84], ["UM 17:30 UHR", 2.28], ["LIVE", 3.24], ["UND WIR HABEN", 3.56], ["REICHLICH LONGSLEEVES", 4.16],
  ["SEID AKTIV", 5.86], ["DAS IST DIE", 6.6], ["LETZTE CHANCE", 6.88], ["DASS JEDER", 7.4], ["EINEN TRACKIE", 7.48], ["UND EINEN", 8.0], ["FREE LONGSLEEVE", 8.34], ["DAZUBEKOMMT", 8.92],
];
const ENDS: Record<number, number> = { 4.16: 5.37, 8.92: 9.7 };
const CAPS = CAP_SRC.map(([text, a], i) => {
  const next = CAP_SRC[i + 1];
  return { a, e: ENDS[a] ?? (next ? Math.min(next[1], a + 1.4) : LV_TOTAL), text };
});
const Captions: React.FC<{ t: number }> = ({ t }) => {
  if (t < 1.4) return null;
  const c = CAPS.find((x) => t >= x.a && t < x.e);
  if (!c) return null;
  return <div style={{ position: "absolute", left: 60, right: 140, top: 1418, textAlign: "center", fontFamily: "'Inter'", fontWeight: 600, fontSize: 54, color: "#FFFFFF", textShadow: "0 2px 10px rgba(0,0,0,0.5)", whiteSpace: "nowrap" }}>{c.text}</div>;
};

type Z = [number, number, number, number];
const ZK: Z[] = [
  [0, 1.08, 540, 800], [1.12, 1.03, 540, 800],
  [1.13, 1.25, 540, 760], [1.43, 1.0, 540, 760],
  [2.45, 1.0, 540, 760], [2.46, 1.08, 520, 640], [3.55, 1.08, 520, 640], [3.56, 1.0, 540, 760],
  [5.36, 1.0, 540, 760], [5.37, 1.0, 420, 700],
  [7.11, 1.0, 420, 700], [7.12, 1.12, 420, 520], [7.65, 1.12, 420, 520], [7.66, 1.0, 420, 700], [9.72, 1.05, 420, 640],
];
const cam = (t: number) => {
  if (t <= ZK[0][0]) return ZK[0];
  for (let i = 1; i < ZK.length; i++) {
    if (t <= ZK[i][0]) {
      const a = ZK[i - 1];
      const c = ZK[i];
      const p = IO((t - a[0]) / Math.max(0.001, c[0] - a[0]));
      return [t, a[1] + (c[1] - a[1]) * p, a[2] + (c[2] - a[2]) * p, a[3] + (c[3] - a[3]) * p] as Z;
    }
  }
  return ZK[ZK.length - 1];
};

// ---------- Hook: HEUTE LIVE ----------
const Hook: React.FC<{ t: number }> = ({ t }) => {
  if (t >= 1.13) return null;
  const out = 1 - interpolate(t, [1.0, 1.13], [0, 1], clamp);
  const a = ease(t, 0.02, 0.2, Easing.out(Easing.back(1.5)));
  const b = ease(t, 0.3, 0.16, Easing.out(Easing.back(1.8)));
  const dot = Math.floor(t * 3) % 2 === 0 ? 1 : 0.35;
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <AbsoluteFill style={{ background: "rgba(0,0,0,0.3)" }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 820, textAlign: "center", fontFamily: "'Anton'", fontSize: 190, lineHeight: 1, color: "#FFFFFF", textShadow: "0 10px 40px rgba(0,0,0,0.5)", opacity: Math.min(1, a * 2), transform: `scale(${1.35 - 0.35 * a})` }}>HEUTE</div>
      {t >= 0.28 && (
        <div style={{ position: "absolute", left: 0, right: 0, top: 1040, display: "flex", justifyContent: "center" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 18, background: TT_RED, borderRadius: 20, padding: "8px 34px 2px", transform: `rotate(-4deg) scale(${1.5 - 0.5 * b})`, opacity: Math.min(1, b * 2), boxShadow: "0 18px 50px rgba(0,0,0,0.4)" }}>
            <span style={{ width: 30, height: 30, borderRadius: 15, background: "#FFF", opacity: dot, marginBottom: 8 }} />
            <span style={{ fontFamily: "'Anton'", fontSize: 140, lineHeight: 1, color: "#FFFFFF" }}>LIVE</span>
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

// ---------- LIVE-Karte oben: 17:30, ganzes Team, Erinnern ----------
const TAP = 3.24;
const LiveCard: React.FC<{ t: number }> = ({ t }) => {
  if (t < 1.5 || t >= 5.37) return null;
  const p = inOut(t, 1.5, 5.37, 0.3);
  const time = ease(t, 2.46, 0.2, Easing.out(Easing.back(1.6)));
  const team = ease(t, 2.0, 0.2);
  const on = t >= TAP;
  const press = interpolate(t, [TAP - 0.04, TAP, TAP + 0.08], [1, 0.9, 1], clamp);
  const k = ease(t, TAP - 0.03, 0.4, Easing.out(Easing.cubic));
  const dot = Math.floor(t * 2.5) % 2 === 0 ? 1 : 0.35;
  return (
    <div style={{ position: "absolute", left: 0, right: 80, top: 260, display: "flex", justifyContent: "center", opacity: p, transform: `translateY(${(1 - p) * -18}px)` }}>
      <div style={{ width: 720, background: "rgba(255,255,255,0.97)", borderRadius: 28, padding: "20px 24px", boxShadow: "0 18px 50px rgba(0,0,0,0.35)", display: "flex", alignItems: "center", gap: 20 }}>
        <div style={{ position: "relative", width: 96, height: 96, borderRadius: 48, background: "#1E1712", border: `5px solid ${TT_RED}`, boxSizing: "border-box", display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
          <img src={staticFile("brand/salite-s-light.svg")} style={{ height: 44 }} />
          <div style={{ position: "absolute", bottom: -12, left: "50%", transform: "translateX(-50%)", background: TT_RED, color: "#FFF", borderRadius: 6, padding: "1px 8px", fontFamily: "'Inter'", fontWeight: 800, fontSize: 16 }}>LIVE</div>
        </div>
        <div style={{ flex: 1, fontFamily: "'Inter'", lineHeight: 1.15 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8, fontWeight: 700, fontSize: 20, letterSpacing: "0.14em", color: "#6B6B70", whiteSpace: "nowrap" }}>
            <span style={{ width: 10, height: 10, borderRadius: 5, background: TT_RED, opacity: dot }} />
            HEUTE LIVE
            <span style={{ color: "#111", opacity: team, marginLeft: 6 }}>GANZES TEAM</span>
          </div>
          <div style={{ marginTop: 4 }}>
            <span style={{ fontFamily: "'Anton'", fontSize: 72, color: "#111", display: "inline-block", opacity: time, transform: `scale(${0.75 + 0.25 * time})`, transformOrigin: "left bottom" }}>17:30</span>
          </div>
        </div>
        <div style={{ position: "relative", background: on ? "#EFEFEF" : TT_RED, color: on ? "#111" : "#FFF", borderRadius: 14, padding: "14px 18px", fontFamily: "'Inter'", fontWeight: 800, fontSize: 21, whiteSpace: "nowrap", display: "flex", alignItems: "center", gap: 8, flexShrink: 0, transform: `scale(${press})` }}>
          <svg width={22} height={22} viewBox="0 0 24 24"><path d="M12 3 a6 6 0 0 1 6 6 v4 l2 3 H4 l2 -3 V9 a6 6 0 0 1 6 -6 Z M9.5 19 a2.5 2.5 0 0 0 5 0" fill={on ? "#111" : "#FFF"} /></svg>
          {on ? "Erinnerung an" : "Erinnern"}
          {t >= TAP - 0.03 && t < TAP + 0.4 && (
            <div style={{ position: "absolute", left: "50%", top: "50%", width: 2 * (18 + 46 * k), height: 2 * (18 + 46 * k), marginLeft: -(18 + 46 * k), marginTop: -(18 + 46 * k), borderRadius: "50%", border: "3px solid rgba(17,17,17,0.6)", boxSizing: "border-box", opacity: 0.8 * (1 - k) }} />
          )}
        </div>
      </div>
    </div>
  );
};

// ---------- Longsleeves dezent: kurze Bildkarte unten ----------
const DET = [
  { a: 4.16, img: "ls_flat.jpg", pos: "50% 45%" },
  { a: 4.62, img: "ls_logo.jpg", pos: "62% 46%" },
  { a: 5.0, img: "ls_patch.jpg", pos: "45% 32%" },
];
const DET_E = 5.36;
const Longsleeves: React.FC<{ t: number }> = ({ t }) => {
  if (t < DET[0].a || t >= DET_E) return null;
  const inP = ease(t, DET[0].a, 0.28);
  const outP = interpolate(t, [DET_E - 0.12, DET_E], [0, 1], clamp);
  const cur = [...DET].reverse().find((d) => t >= d.a)!;
  const sw = ease(t, cur.a, 0.16);
  return (
    <div style={{ position: "absolute", left: 540 - 270, top: 1110 - 260, width: 540, height: 520, borderRadius: 26, overflow: "hidden", background: "#111", boxShadow: "0 26px 70px rgba(0,0,0,0.45)", opacity: Math.min(1, inP * 2.5) * (1 - outP), transform: `translateY(${(1 - inP) * 36}px) scale(${(0.9 + 0.1 * inP) * (0.97 + 0.03 * sw)})` }}>
      <Img src={staticFile(`lv/img/${cur.img}`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: cur.pos, opacity: cur === DET[0] ? 1 : 0.4 + 0.6 * sw, transform: `scale(${1 + 0.05 * ((t - cur.a) / 0.5)})` }} />
      <div style={{ position: "absolute", left: 16, top: 16, background: "rgba(14,14,14,0.8)", color: "#FFF", borderRadius: 12, padding: "6px 14px", fontFamily: "'Inter'", fontWeight: 800, fontSize: 22, letterSpacing: "0.14em" }}>LONGSLEEVE</div>
    </div>
  );
};
const blurAt = (t: number) => interpolate(t, [DET[0].a - 0.02, DET[0].a + 0.16, DET_E - 0.12, DET_E + 0.02], [0, 1, 1, 0], clamp);

// ---------- Letzte Chance und was jeder bekommt ----------
const Last: React.FC<{ t: number }> = ({ t }) => {
  if (t < 6.85 || t >= 7.62) return null;
  const p = inOut(t, 6.85, 7.62, 0.2);
  const pop = interpolate(t, [7.12, 7.2, 7.32], [1, 1.12, 1], clamp);
  return (
    <div style={{ position: "absolute", left: 0, right: 80, top: 1160, display: "flex", justifyContent: "center", opacity: p }}>
      <div style={{ background: RED, borderRadius: 22, padding: "14px 30px 8px", transform: `rotate(-3deg) scale(${pop})`, boxShadow: "0 16px 40px rgba(0,0,0,0.35)" }}>
        <span style={{ fontFamily: "'Anton'", fontSize: 78, lineHeight: 1, color: "#FFF" }}>LETZTE CHANCE</span>
      </div>
    </div>
  );
};
const Get: React.FC<{ t: number }> = ({ t }) => {
  if (t < 7.62) return null;
  const o = 1;
  const row = (label: string, at: number, red: boolean, plus: boolean) => {
    if (t < at) return null;
    const q = ease(t, at, 0.25);
    return (
      <div style={{ display: "flex", alignItems: "center", gap: 16, opacity: q, transform: `translateX(${(1 - q) * -16}px)` }}>
        <div style={{ width: 40, height: 40, borderRadius: 20, background: red ? RED : "#FFFFFF", display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
          {plus ? (
            <svg width={22} height={22} viewBox="0 0 20 20"><path d="M10 3 V17 M3 10 H17" stroke="#FFF" strokeWidth={3.4} strokeLinecap="round" /></svg>
          ) : (
            <svg width={24} height={24} viewBox="0 0 22 22"><path d="M5 11.5 L9.5 16 L17 6.5" stroke="#111" strokeWidth={3.2} fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
          )}
        </div>
        <span style={{ fontFamily: "'Inter'", fontWeight: 800, fontSize: 36, letterSpacing: "0.04em", color: "#FFFFFF", whiteSpace: "nowrap" }}>{label}</span>
      </div>
    );
  };
  return (
    <div style={{ position: "absolute", left: 0, right: 80, top: 1140, display: "flex", justifyContent: "center", opacity: o }}>
      <div style={{ background: "rgba(14,14,14,0.82)", borderRadius: 26, padding: "16px 26px", display: "flex", flexDirection: "column", gap: 12, boxShadow: "0 16px 40px rgba(0,0,0,0.35)" }}>
        {row("TRACKIE", 7.66, false, false)}
        {row("FREE LONGSLEEVE", 8.34, true, true)}
      </div>
    </div>
  );
};

export const LiveTikTok: React.FC = () => {
  loadFonts();
  const fr = useCurrentFrame();
  const t = fr / LV.fps;
  const [, k, fx, fy] = cam(t);
  const sh = (t >= 0.3 && t < 0.5 ? (1 - (t - 0.3) / 0.2) * 10 : 0) + (t < 0.2 ? (1 - t / 0.2) * 8 : 0);
  const fit = (v: number, size: number) => Math.min(0, Math.max(size - size * k, v));
  const x = fit(fx * (1 - k) + Math.sin(t * 90) * sh, 1080);
  const y = fit(fy * (1 - k) + Math.cos(t * 77) * sh, 1920);
  const trans = t >= 1.13 ? interpolate(t, [1.13, 1.43], [14, 0], clamp) : 0;
  const b = blurAt(t);
  const filt = [trans > 0.05 || b > 0.02 ? `blur(${trans + b * 7}px)` : "", b > 0.02 ? `brightness(${1 - 0.2 * b})` : ""].join(" ").trim();
  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      <div style={{ position: "absolute", inset: 0, filter: filt || undefined, transform: b > 0 || trans > 0 ? `scale(${1 + 0.02 * Math.max(b, trans / 14)})` : undefined }}>
        <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, transformOrigin: "0 0", transform: `translate(${x}px, ${y}px) scale(${k})` }}>
          <OffthreadVideo src={staticFile("lv/clip.mp4")} muted style={{ width: 1080, height: 1920 }} />
        </div>
      </div>
      <Hook t={t} />
      <LiveCard t={t} />
      <Longsleeves t={t} />
      <Last t={t} />
      <Get t={t} />
      <Captions t={t} />
    </AbsoluteFill>
  );
};
