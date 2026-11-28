import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFonts } from "../story/LineupPan";

// Longsleeve-Video 3 (14,9 s, 25 fps wie die Quelle): "Das alles for free". Clean und dezent.
// Hook über den Köpfen (LONGSLEEVE, 39 € gestrichen, FOR FREE; Preis aus Shopify), ein Übergang nach dem Hook,
// Häkchen-Liste (schon bestellt, bestellst noch, Longsleeve gratis), schnelle Detailbilder, LIVE-Karte 19:15 mit "Erinnern".
// Bild ohne Farbkorrektur, Zoomsprünge aus einem 1440er Proxy. Ton: scripts/ls3_mix.py (Stimme unverändert).
export const LS3 = { fps: 25, width: 1080, height: 1920 };
const f = (s: number) => Math.round(s * LS3.fps);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const OUT = Easing.out(Easing.exp);
const IO = Easing.inOut(Easing.cubic);
const ease = (t: number, a: number, len = 0.25, e = OUT) => interpolate(t, [a, a + len], [0, 1], { ...clamp, easing: e });
const inOut = (t: number, a: number, e: number, len = 0.25) => ease(t, a, len) * (1 - interpolate(t, [e - 0.15, e], [0, 1], clamp));
const RED = "#E3262B";
const TT_RED = "#FE2C55";
export const LS3_TOTAL = 14.86;
export const LS3_FRAMES = f(LS3_TOTAL);

// ---------- Untertitel (iPhone-Stil) ----------
const CAP_SRC: [string, number][] = [
  ["ALLE DIE", 1.68], ["BESTELLT HABEN", 2.0], ["UND NOCH", 2.56], ["BESTELLEN WOLLEN", 2.9], ["AUFGEPASST", 3.74], ["WIR HABEN VORGESORGT", 4.22],
  ["WIR HABEN WIEDER", 5.42], ["REICHLICH LONGSLEEVES", 6.1], ["FÜR EUCH MIT", 6.72], ["DIE WIR IM", 7.32], ["LIVESTREAM VERPACKEN", 7.74],
  ["FÜR JEDEN", 9.1], ["GIBT ES WAS", 9.32], ["SEID AKTIV", 9.84], ["UM 19:15", 10.52], ["BLACK FRIDAY", 11.44],
  ["SUPPORT YOUNG BOYS", 12.7], ["WITH BIG DREAMS", 13.64],
];
const ENDS: Record<number, number> = { 4.22: 5.2, 7.74: 8.76, 11.44: 12.42 };
const CAPS = CAP_SRC.map(([text, a], i) => {
  const next = CAP_SRC[i + 1];
  return { a, e: ENDS[a] ?? (next ? Math.min(next[1], a + 1.4) : LS3_TOTAL), text };
});
const Captions: React.FC<{ t: number }> = ({ t }) => {
  if (t < 1.56) return null;
  const c = CAPS.find((x) => t >= x.a && t < x.e);
  if (!c) return null;
  return <div style={{ position: "absolute", left: 60, right: 140, top: 1418, textAlign: "center", fontFamily: "'Inter'", fontWeight: 600, fontSize: 54, color: "#FFFFFF", textShadow: "0 2px 10px rgba(0,0,0,0.5)", whiteSpace: "nowrap" }}>{c.text}</div>;
};

// ---------- Kamera ----------
type Z = [number, number, number, number];
const SPK: [number, number] = [560, 700];
const ZK: Z[] = [
  [0, 1.06, 540, 700], [1.55, 1.02, 540, 700],
  [1.56, 1.25, 540, 760], [1.86, 1.0, 540, 760],
  [3.73, 1.0, 540, 760], [3.74, 1.12, ...SPK], [5.27, 1.13, ...SPK], [5.28, 1.0, 540, 760],
  [11.43, 1.0, 540, 760], [11.44, 1.08, 540, 720], [12.69, 1.08, 540, 720], [12.7, 1.0, 540, 760], [14.86, 1.06, 540, 740],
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

// ---------- Hook über den Köpfen: LONGSLEEVE, 39 € gestrichen, FOR FREE ----------
const Hook: React.FC<{ t: number }> = ({ t }) => {
  if (t >= 1.56) return null;
  const out = 1 - interpolate(t, [1.42, 1.56], [0, 1], clamp);
  const a = ease(t, 0.03, 0.22, Easing.out(Easing.back(1.5)));
  const price = ease(t, 0.38, 0.2);
  const st = interpolate(t, [0.7, 0.84], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const free = ease(t, 1.08, 0.16, Easing.out(Easing.back(1.8)));
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.42) 0%, rgba(0,0,0,0.25) 40%, rgba(0,0,0,0) 62%)" }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 270, textAlign: "center", fontFamily: "'Anton'", fontSize: 168, lineHeight: 1, color: "#FFFFFF", textShadow: "0 10px 40px rgba(0,0,0,0.45)", opacity: Math.min(1, a * 2), transform: `scale(${1.35 - 0.35 * a})` }}>LONGSLEEVE</div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 455, display: "flex", justifyContent: "center", alignItems: "center", gap: 30 }}>
        <span style={{ position: "relative", fontFamily: "'Anton'", fontSize: 96, color: "#FFFFFF", opacity: price * (t >= 1.08 ? 0.75 : 1), textShadow: "0 6px 20px rgba(0,0,0,0.5)" }}>
          39 €
          <div style={{ position: "absolute", left: -8, right: -8, top: "52%", height: 9, background: RED, borderRadius: 5, transform: `rotate(-8deg) scaleX(${st})`, transformOrigin: "left center" }} />
        </span>
        {t >= 1.05 && (
          <div style={{ background: RED, borderRadius: 18, padding: "10px 30px 4px", transform: `rotate(-4deg) scale(${1.5 - 0.5 * free})`, opacity: Math.min(1, free * 2), boxShadow: "0 18px 50px rgba(0,0,0,0.4)" }}>
            <span style={{ fontFamily: "'Anton'", fontSize: 112, lineHeight: 1, color: "#FFFFFF" }}>FOR FREE</span>
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

// ---------- Häkchen-Liste: wer bekommt den Longsleeve ----------
const Check: React.FC<{ on: boolean; red?: boolean }> = ({ on, red }) => (
  <div style={{ width: 40, height: 40, borderRadius: 20, background: red ? RED : on ? "#FFFFFF" : "rgba(255,255,255,0.25)", display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
    <svg width={24} height={24} viewBox="0 0 22 22"><path d="M5 11.5 L9.5 16 L17 6.5" stroke={red ? "#FFF" : "#111"} strokeWidth={3.2} fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
  </div>
);
const List: React.FC<{ t: number }> = ({ t }) => {
  if (t < 1.95 || t >= 5.24) return null;
  const o = 1 - interpolate(t, [5.1, 5.24], [0, 1], clamp);
  const rows: [string, number, boolean][] = [["SCHON BESTELLT", 2.0, false], ["BESTELLST NOCH", 2.9, false], ["LONGSLEEVE GRATIS", 4.6, true]];
  return (
    <div style={{ position: "absolute", left: 0, right: 80, top: 1080, display: "flex", justifyContent: "center", opacity: o }}>
      <div style={{ background: "rgba(14,14,14,0.8)", borderRadius: 26, padding: "16px 26px", display: "flex", flexDirection: "column", gap: 12, boxShadow: "0 16px 40px rgba(0,0,0,0.35)" }}>
        {rows.map(([label, at, red]) => {
          const q = ease(t, at, 0.25);
          if (t < at) return null;
          return (
            <div key={label} style={{ display: "flex", alignItems: "center", gap: 16, opacity: q, transform: `translateX(${(1 - q) * -16}px)` }}>
              <Check on red={red} />
              <span style={{ fontFamily: "'Inter'", fontWeight: 800, fontSize: 34, letterSpacing: "0.04em", color: red ? "#FFFFFF" : "rgba(255,255,255,0.92)" }}>{label}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
};

// ---------- Details: Flatlay, gesticktes S, Nacken-Patch (kurz nacheinander) ----------
const DET = [
  { a: 6.1, img: "ls_flat.jpg", pos: "50% 45%" },
  { a: 6.72, img: "ls_logo.jpg", pos: "62% 46%" },
  { a: 7.3, img: "ls_patch.jpg", pos: "45% 32%" },
];
const DET_E = 7.92;
const blurAt = (t: number) => interpolate(t, [DET[0].a - 0.02, DET[0].a + 0.16, DET_E - 0.12, DET_E + 0.02], [0, 1, 1, 0], clamp);
const Details: React.FC<{ t: number }> = ({ t }) => {
  if (t < DET[0].a || t >= DET_E) return null;
  const inP = ease(t, DET[0].a, 0.28);
  const outP = interpolate(t, [DET_E - 0.12, DET_E], [0, 1], clamp);
  const cur = [...DET].reverse().find((d) => t >= d.a)!;
  const sw = ease(t, cur.a, 0.16);
  return (
    <div style={{ position: "absolute", left: 540 - 290, top: 1110 - 280, width: 580, height: 560, borderRadius: 26, overflow: "hidden", background: "#111", boxShadow: "0 26px 70px rgba(0,0,0,0.45)", opacity: Math.min(1, inP * 2.5) * (1 - outP), transform: `translateY(${(1 - inP) * 36}px) scale(${(0.9 + 0.1 * inP) * (0.97 + 0.03 * sw)})` }}>
      <Img src={staticFile(`ls3/img/${cur.img}`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: cur.pos, opacity: cur === DET[0] ? 1 : 0.4 + 0.6 * sw, transform: `scale(${1 + 0.05 * ((t - cur.a) / 0.6)})` }} />
    </div>
  );
};

// ---------- LIVE: kleines Abzeichen bei "Livestream", dann Karte mit 19:15 und "Erinnern" ----------
const LivePill: React.FC<{ t: number }> = ({ t }) => {
  if (t < 7.74 || t >= 8.85) return null;
  const p = inOut(t, 7.74, 8.85);
  return (
    <div style={{ position: "absolute", left: 60, top: 260, display: "flex", alignItems: "center", gap: 10, opacity: p, transform: `scale(${0.9 + 0.1 * p})`, transformOrigin: "0 0" }}>
      <div style={{ background: TT_RED, borderRadius: 10, padding: "6px 14px", fontFamily: "'Inter'", fontWeight: 800, fontSize: 28, color: "#FFF", letterSpacing: "0.06em" }}>LIVE</div>
    </div>
  );
};
const TAP = 11.88;
const LiveCard: React.FC<{ t: number }> = ({ t }) => {
  if (t < 9.84 || t >= 12.62) return null;
  const p = inOut(t, 9.84, 12.62, 0.3);
  const time = ease(t, 10.6, 0.2, Easing.out(Easing.back(1.6)));
  const bf = ease(t, 11.44, 0.2);
  const on = t >= TAP;
  const press = interpolate(t, [TAP - 0.04, TAP, TAP + 0.08], [1, 0.9, 1], clamp);
  const k = ease(t, TAP - 0.03, 0.4, Easing.out(Easing.cubic));
  const dot = Math.floor(t * 2.5) % 2 === 0 ? 1 : 0.35;
  return (
    <div style={{ position: "absolute", left: 0, right: 80, top: 300, display: "flex", justifyContent: "center", opacity: p, transform: `translateY(${(1 - p) * -18}px)` }}>
      <div style={{ width: 700, background: "rgba(255,255,255,0.97)", borderRadius: 28, padding: "20px 24px", boxShadow: "0 18px 50px rgba(0,0,0,0.35)", display: "flex", alignItems: "center", gap: 20 }}>
        <div style={{ position: "relative", width: 96, height: 96, borderRadius: 48, background: "#1E1712", border: `5px solid ${TT_RED}`, boxSizing: "border-box", display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
          <img src={staticFile("brand/salite-s-light.svg")} style={{ height: 44 }} />
          <div style={{ position: "absolute", bottom: -12, left: "50%", transform: "translateX(-50%)", background: TT_RED, color: "#FFF", borderRadius: 6, padding: "1px 8px", fontFamily: "'Inter'", fontWeight: 800, fontSize: 16 }}>LIVE</div>
        </div>
        <div style={{ flex: 1, fontFamily: "'Inter'", lineHeight: 1.15 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8, fontWeight: 700, fontSize: 20, letterSpacing: "0.14em", color: "#6B6B70", whiteSpace: "nowrap" }}>
            <span style={{ width: 10, height: 10, borderRadius: 5, background: TT_RED, opacity: dot }} />
            LIVESTREAM
            <span style={{ color: TT_RED, opacity: bf, marginLeft: 6 }}>BLACK FRIDAY</span>
          </div>
          <div style={{ marginTop: 4 }}>
            <span style={{ fontFamily: "'Anton'", fontSize: 72, color: "#111", display: "inline-block", opacity: time, transform: `scale(${0.75 + 0.25 * time})`, transformOrigin: "left bottom" }}>19:15</span>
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

// V2 (Kunde): flüssigerer Take mit 30 fps, gleicher Schnitt; clip und fps kommen aus der Composition
export const LS3B = { fps: 30, frames: Math.round(14.86 * 30) };
export const LongsleeveTikTok3: React.FC<{ clip?: string }> = ({ clip = "ls3/clip.mp4" }) => {
  loadFonts();
  const fr = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = fr / fps;
  const [, k, fx, fy] = cam(t);
  const sh = t >= 1.08 && t < 1.3 ? (1 - (t - 1.08) / 0.22) * 10 : t < 0.2 ? (1 - t / 0.2) * 8 : 0;
  const fit = (v: number, size: number) => Math.min(0, Math.max(size - size * k, v));
  const x = fit(fx * (1 - k) + Math.sin(t * 90) * sh, 1080);
  const y = fit(fy * (1 - k) + Math.cos(t * 77) * sh, 1920);
  const trans = t >= 1.56 ? interpolate(t, [1.56, 1.86], [14, 0], clamp) : 0;
  const b = blurAt(t);
  const filt = [trans > 0.05 || b > 0.02 ? `blur(${trans + b * 7}px)` : "", b > 0.02 ? `brightness(${1 - 0.2 * b})` : ""].join(" ").trim();
  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      <div style={{ position: "absolute", inset: 0, filter: filt || undefined, transform: b > 0 || trans > 0 ? `scale(${1 + 0.02 * Math.max(b, trans / 14)})` : undefined }}>
        <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, transformOrigin: "0 0", transform: `translate(${x}px, ${y}px) scale(${k})` }}>
          <OffthreadVideo src={staticFile(clip)} muted style={{ width: 1080, height: 1920 }} />
        </div>
      </div>
      <Hook t={t} />
      <List t={t} />
      <Details t={t} />
      <LivePill t={t} />
      <LiveCard t={t} />
      <Captions t={t} />
    </AbsoluteFill>
  );
};
