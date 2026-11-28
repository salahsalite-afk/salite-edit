import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, OffthreadVideo, staticFile, useCurrentFrame } from "remotion";
import { loadFonts } from "../story/LineupPan";

// Trackie-Video 2 (Garage, 28,3 s): "Für jeden ein Longsleeve for free". Dynamisch: plakativer Hook mit Schlag,
// ein Übergang nach dem Hook, Zoomsprünge auf betonten Wörtern, Häkchen-Liste, "nur noch heute", zwei Schritte mit LIVE,
// Poster, 550 GSM, Winterjacke gestrichen, Puffprint und Glitzersteine, Preis unter 69 € (144 € gestrichen), Passwort, Folgen.
// Bild ohne Farbkorrektur, Zoom aus 1440er Proxy. Ton: scripts/tr2_mix.py (Stimme unverändert, Effekte nur an Spitzen begrenzt).
export const TR2 = { fps: 60, width: 1080, height: 1920 };
const f = (s: number) => Math.round(s * TR2.fps);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const OUT = Easing.out(Easing.exp);
const IO = Easing.inOut(Easing.cubic);
const ease = (t: number, a: number, len = 0.25, e = OUT) => interpolate(t, [a, a + len], [0, 1], { ...clamp, easing: e });
const inOut = (t: number, a: number, e: number, len = 0.25) => ease(t, a, len) * (1 - interpolate(t, [e - 0.15, e], [0, 1], clamp));
const RED = "#E3262B";
const TT_RED = "#FE2C55";
export const TR2_TOTAL = 28.3;
export const TR2_FRAMES = f(TR2_TOTAL);

// ---------- Untertitel ----------
const CAP_SRC: [string, number][] = [
  ["IHR HABT", 2.12], ["RICHTIG GEHÖRT", 2.3], ["JEDER DER", 3.18], ["BEI UNS", 3.4], ["BESTELLT HAT", 3.76], ["UND JEDER DER", 4.48], ["IM LIVESTREAM IST", 5.0], ["HAT WIRKLICH", 6.1], ["WAS BEKOMMEN", 6.64],
  ["JA DIESE AKTION", 7.44], ["GEHT NUR", 8.08], ["NOCH HEUTE", 8.4],
  ["ALLES WAS", 9.14], ["IHR MACHEN MÜSST", 9.48], ["IST JETZT HIER", 10.28], ["UNTER DEN KOMMENTAREN", 11.2], ["EURE ORDER-NUMMER", 12.0], ["REINKOMMENTIEREN", 13.04], ["UND DEN LIVESTREAM", 13.74], ["BEITRETEN", 14.68],
  ["IHR BEKOMMT DIE", 15.64], ["KRASSESTEN TRACKIES", 16.46], ["550 GSM", 18.22],
  ["IHR BRAUCHT", 19.22], ["KEINE WINTERJACKE", 19.48], ["PUFFPRINT", 20.72], ["GLITZERSTEINE", 21.2], ["DIE NICHT ABGEHEN", 21.64],
  ["UND DAS ALLES", 22.76], ["NUR FÜR UNTER", 23.38], ["69 EURO", 24.24],
  ["SICHERT EUCH JETZT", 25.8], ["NOCH EIN PASSWORT", 26.36], ["FÜR DEN TRACKIE", 26.88], ["MACHT DAS", 27.48], ["PLUS WEG", 27.86],
];
const ENDS: Record<number, number> = { 6.64: 7.3, 8.4: 8.95, 14.68: 15.45, 18.22: 19.1, 21.64: 22.4, 24.24: 25.7 };
const CAPS = CAP_SRC.map(([text, a], i) => {
  const next = CAP_SRC[i + 1];
  return { a, e: ENDS[a] ?? (next ? Math.min(next[1], a + 1.4) : TR2_TOTAL), text };
});
const Captions: React.FC<{ t: number }> = ({ t }) => {
  if (t < 1.95) return null;
  const c = CAPS.find((x) => t >= x.a && t < x.e);
  if (!c) return null;
  return <div style={{ position: "absolute", left: 60, right: 140, top: 1418, textAlign: "center", fontFamily: "'Inter'", fontWeight: 600, fontSize: 54, color: "#FFFFFF", textShadow: "0 2px 10px rgba(0,0,0,0.5)", whiteSpace: "nowrap" }}>{c.text}</div>;
};

// ---------- Kamera: Zoomsprünge auf betonten Wörtern ----------
type Z = [number, number, number, number];
const ZK: Z[] = [
  [0, 1.08, 540, 700], [1.94, 1.03, 540, 700],
  [1.95, 1.25, 600, 700], [2.25, 1.0, 600, 700],
  [2.65, 1.0, 600, 700], [2.66, 1.1, 700, 560], [3.17, 1.1, 700, 560], [3.18, 1.0, 600, 700],
  [8.59, 1.0, 600, 700], [8.6, 1.12, 640, 600], [8.94, 1.12, 640, 600], [8.95, 1.0, 600, 700],
  [16.45, 1.0, 540, 700], [16.46, 1.1, 600, 640], [17.2, 1.1, 600, 640], [17.21, 1.0, 540, 700],
  [25.74, 1.0, 540, 760], [25.75, 1.0, 540, 820], [28.3, 1.08, 520, 820],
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

// ---------- Hook: FÜR JEDEN, LONGSLEEVE, 39 € gestrichen, FOR FREE ----------
const Hook: React.FC<{ t: number }> = ({ t }) => {
  if (t >= 1.95) return null;
  const out = 1 - interpolate(t, [1.82, 1.95], [0, 1], clamp);
  const a = ease(t, 0.02, 0.2, Easing.out(Easing.back(1.5)));
  const ls = ease(t, 0.98, 0.18, Easing.out(Easing.back(1.6)));
  const st = interpolate(t, [1.32, 1.44], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const free = ease(t, 1.66, 0.14, Easing.out(Easing.back(1.8)));
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <AbsoluteFill style={{ background: "rgba(0,0,0,0.32)" }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 760, textAlign: "center", fontFamily: "'Anton'", fontSize: 120, lineHeight: 1, color: "#FFFFFF", textShadow: "0 8px 30px rgba(0,0,0,0.5)", opacity: Math.min(1, a * 2), transform: `scale(${1.3 - 0.3 * a})` }}>FÜR JEDEN</div>
      {t >= 0.95 && (
        <div style={{ position: "absolute", left: 0, right: 0, top: 900, display: "flex", justifyContent: "center", alignItems: "center", gap: 24 }}>
          <span style={{ fontFamily: "'Anton'", fontSize: 150, lineHeight: 1, color: "#FFFFFF", textShadow: "0 10px 40px rgba(0,0,0,0.5)", opacity: Math.min(1, ls * 2), transform: `scale(${1.3 - 0.3 * ls})`, display: "inline-block" }}>LONGSLEEVE</span>
        </div>
      )}
      {t >= 1.2 && (
        <div style={{ position: "absolute", left: 0, right: 0, top: 1080, display: "flex", justifyContent: "center", alignItems: "center", gap: 28 }}>
          <span style={{ position: "relative", fontFamily: "'Anton'", fontSize: 92, color: "#FFFFFF", opacity: ease(t, 1.2, 0.15) * (t >= 1.66 ? 0.75 : 1), textShadow: "0 6px 20px rgba(0,0,0,0.5)" }}>
            39 €
            <div style={{ position: "absolute", left: -8, right: -8, top: "52%", height: 9, background: RED, borderRadius: 5, transform: `rotate(-8deg) scaleX(${st})`, transformOrigin: "left center" }} />
          </span>
          {t >= 1.63 && (
            <div style={{ background: RED, borderRadius: 18, padding: "10px 30px 4px", transform: `rotate(-4deg) scale(${1.5 - 0.5 * free})`, opacity: Math.min(1, free * 2), boxShadow: "0 18px 50px rgba(0,0,0,0.4)" }}>
              <span style={{ fontFamily: "'Anton'", fontSize: 112, lineHeight: 1, color: "#FFFFFF" }}>FOR FREE</span>
            </div>
          )}
        </div>
      )}
    </AbsoluteFill>
  );
};

// ---------- Häkchen-Liste ----------
const Check: React.FC<{ red?: boolean }> = ({ red }) => (
  <div style={{ width: 40, height: 40, borderRadius: 20, background: red ? RED : "#FFFFFF", display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
    <svg width={24} height={24} viewBox="0 0 22 22"><path d="M5 11.5 L9.5 16 L17 6.5" stroke={red ? "#FFF" : "#111"} strokeWidth={3.2} fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
  </div>
);
const Card: React.FC<{ o: number; children: React.ReactNode; top?: number }> = ({ o, children, top = 1100 }) => (
  <div style={{ position: "absolute", left: 0, right: 80, top, display: "flex", justifyContent: "center", opacity: o }}>
    <div style={{ background: "rgba(14,14,14,0.82)", borderRadius: 26, padding: "16px 26px", display: "flex", flexDirection: "column", gap: 12, boxShadow: "0 16px 40px rgba(0,0,0,0.35)" }}>{children}</div>
  </div>
);
const Row: React.FC<{ t: number; at: number; red?: boolean; label: string; num?: number }> = ({ t, at, red, label, num }) => {
  if (t < at) return null;
  const q = ease(t, at, 0.25);
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 16, opacity: q, transform: `translateX(${(1 - q) * -16}px)` }}>
      {num ? (
        <div style={{ width: 40, height: 40, borderRadius: 20, background: red ? RED : "#FFFFFF", color: red ? "#FFF" : "#111", fontFamily: "'Inter'", fontWeight: 800, fontSize: 20, display: "flex", alignItems: "center", justifyContent: "center" }}>{num}</div>
      ) : (
        <Check red={red} />
      )}
      <span style={{ fontFamily: "'Inter'", fontWeight: 800, fontSize: 34, letterSpacing: "0.04em", color: "#FFFFFF", whiteSpace: "nowrap" }}>{label}</span>
    </div>
  );
};
const Who: React.FC<{ t: number }> = ({ t }) => {
  if (t < 3.7 || t >= 7.25) return null;
  return (
    <Card o={1 - interpolate(t, [7.1, 7.25], [0, 1], clamp)}>
      <Row t={t} at={3.76} label="BEI UNS BESTELLT" />
      <Row t={t} at={5.26} label="IM LIVESTREAM" />
      <Row t={t} at={6.64} red label="LONGSLEEVE GRATIS" />
    </Card>
  );
};
const Steps: React.FC<{ t: number }> = ({ t }) => {
  if (t < 11.5 || t >= 15.45) return null;
  const live = t >= 14.1;
  const dot = Math.floor(t * 2.5) % 2 === 0 ? 1 : 0.35;
  return (
    <Card o={1 - interpolate(t, [15.3, 15.45], [0, 1], clamp)}>
      <Row t={t} at={11.56} num={1} label="ORDER-NUMMER KOMMENTIEREN" />
      {t >= 14.1 && (
        <div style={{ display: "flex", alignItems: "center", gap: 16, opacity: ease(t, 14.1, 0.25) }}>
          <div style={{ width: 40, height: 40, borderRadius: 20, background: RED, color: "#FFF", fontFamily: "'Inter'", fontWeight: 800, fontSize: 20, display: "flex", alignItems: "center", justifyContent: "center" }}>2</div>
          <span style={{ fontFamily: "'Inter'", fontWeight: 800, fontSize: 34, letterSpacing: "0.04em", color: "#FFFFFF" }}>LIVESTREAM BEITRETEN</span>
          {live && <span style={{ background: TT_RED, color: "#FFF", borderRadius: 8, padding: "3px 10px", fontFamily: "'Inter'", fontWeight: 800, fontSize: 20, opacity: dot }}>LIVE</span>}
        </div>
      )}
    </Card>
  );
};

// ---------- Nur noch heute ----------
const Today: React.FC<{ t: number }> = ({ t }) => {
  if (t < 7.7 || t >= 8.95) return null;
  const p = inOut(t, 7.7, 8.95);
  const pop = interpolate(t, [8.6, 8.68, 8.8], [1, 1.12, 1], clamp);
  return (
    <div style={{ position: "absolute", left: 0, right: 80, top: 1180, display: "flex", justifyContent: "center", opacity: p }}>
      <div style={{ display: "flex", alignItems: "center", gap: 14, background: RED, borderRadius: 22, padding: "14px 28px", transform: `rotate(-3deg) scale(${pop})`, boxShadow: "0 16px 40px rgba(0,0,0,0.35)" }}>
        <svg width={40} height={40} viewBox="0 0 24 24"><circle cx={12} cy={13} r={8} fill="none" stroke="#FFF" strokeWidth={2.4} /><path d="M12 9 V13 L15 15 M9 3 H15" stroke="#FFF" strokeWidth={2.4} fill="none" strokeLinecap="round" /></svg>
        <span style={{ fontFamily: "'Anton'", fontSize: 64, lineHeight: 1, color: "#FFF" }}>NUR NOCH HEUTE</span>
      </div>
    </div>
  );
};

// ---------- Bildkarten: Poster, Puffprint, Glitzersteine ----------
type Pic = { a: number; e: number; img: string; pos: string; w: number; h: number };
const PICS: Pic[] = [
  { a: 16.46, e: 17.9, img: "poster.jpg", pos: "50% 62%", w: 600, h: 560 },
  { a: 20.72, e: 21.2, img: "puff.jpg", pos: "40% 45%", w: 600, h: 560 },
  { a: 21.2, e: 22.35, img: "glitzer.jpg", pos: "50% 55%", w: 600, h: 560 },
];
const blurAt = (t: number) => {
  const groups: [number, number][] = [[16.46, 17.9], [20.72, 22.35]];
  return groups.reduce((m, [a, e]) => Math.max(m, interpolate(t, [a - 0.02, a + 0.16, e - 0.12, e + 0.02], [0, 1, 1, 0], clamp)), 0);
};
const Pics: React.FC<{ t: number }> = ({ t }) => {
  const c = PICS.find((p) => t >= p.a && t < p.e);
  if (!c) return null;
  const chained = PICS.some((p) => Math.abs(p.e - c.a) < 0.05);
  const inP = chained ? 1 : ease(t, c.a, 0.28);
  const sw = chained ? ease(t, c.a, 0.16) : 1;
  const last = !PICS.some((p) => Math.abs(p.a - c.e) < 0.05);
  const outP = last ? interpolate(t, [c.e - 0.12, c.e], [0, 1], clamp) : 0;
  return (
    <div style={{ position: "absolute", left: 540 - c.w / 2, top: 1120 - c.h / 2, width: c.w, height: c.h, borderRadius: 26, overflow: "hidden", background: "#111", boxShadow: "0 26px 70px rgba(0,0,0,0.45)", opacity: Math.min(1, inP * 2.5) * (1 - outP), transform: `translateY(${(1 - inP) * 36}px) scale(${(0.9 + 0.1 * inP) * (0.97 + 0.03 * sw)})` }}>
      <Img src={staticFile(`rv/img/${c.img}`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: c.pos, opacity: 0.4 + 0.6 * sw, transform: `scale(${1 + 0.04 * ((t - c.a) / (c.e - c.a))})` }} />
    </div>
  );
};

// ---------- 550 GSM und Winterjacke gestrichen ----------
const Gsm: React.FC<{ t: number }> = ({ t }) => {
  if (t < 18.15 || t >= 20.65) return null;
  const p = inOut(t, 18.15, 20.65, 0.3);
  const n = Math.round(550 * interpolate(t, [18.22, 18.8], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) }));
  const layers = interpolate(t, [18.22, 19.0], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const jacket = ease(t, 19.4, 0.25);
  const st = interpolate(t, [19.9, 20.06], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  return (
    <div style={{ position: "absolute", left: 110, right: 190, top: 960, opacity: p, transform: `translateY(${(1 - p) * 24}px)` }}>
      <div style={{ background: "rgba(14,14,14,0.86)", borderRadius: 30, padding: "24px 32px", boxShadow: "0 20px 50px rgba(0,0,0,0.45)" }}>
        <div style={{ display: "flex", alignItems: "flex-end", gap: 16 }}>
          <span style={{ fontFamily: "'Anton'", fontSize: 120, lineHeight: 0.9, color: "#FFFFFF" }}>{n}</span>
          <span style={{ fontFamily: "'Anton'", fontSize: 56, lineHeight: 1, color: "#FFFFFF", opacity: ease(t, 18.54, 0.2) }}>GSM</span>
        </div>
        <div style={{ marginTop: 16, display: "flex", flexDirection: "column", gap: 5 }}>
          {[0, 1, 2, 3, 4].map((i) => {
            const q = interpolate(layers, [i * 0.15, i * 0.15 + 0.4], [0, 1], clamp);
            return <div key={i} style={{ height: 11, borderRadius: 6, width: `${q * 100}%`, background: `rgba(255,255,255,${0.9 - i * 0.12})` }} />;
          })}
        </div>
        <div style={{ marginTop: 20, display: "flex", alignItems: "center", gap: 16, opacity: jacket }}>
          <svg width={42} height={42} viewBox="-12 -12 24 24">
            {[0, 60, 120].map((r) => (
              <g key={r} transform={`rotate(${r})`}><path d="M0 -10 V10 M-3 -7 L0 -4 L3 -7 M-3 7 L0 4 L3 7" stroke="#9FD3FF" strokeWidth={1.8} fill="none" strokeLinecap="round" /></g>
            ))}
          </svg>
          <div style={{ position: "relative", fontFamily: "'Inter'", fontWeight: 700, fontSize: 44, color: st > 0.5 ? "rgba(255,255,255,0.55)" : "#FFFFFF", letterSpacing: "0.04em" }}>
            WINTERJACKE
            <div style={{ position: "absolute", left: -8, right: -8, top: "52%", height: 9, borderRadius: 5, background: RED, transform: `scaleX(${st})`, transformOrigin: "left center" }} />
          </div>
        </div>
      </div>
    </div>
  );
};

// ---------- Preis: unter 69 € (Poster: 144 € statt 69 €) ----------
const Price: React.FC<{ t: number }> = ({ t }) => {
  if (t < 22.76 || t >= 25.7) return null;
  const p = inOut(t, 22.76, 25.7);
  const pr = ease(t, 24.24, 0.22, Easing.out(Easing.back(1.6)));
  const st = interpolate(t, [23.9, 24.05], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  return (
    <div style={{ position: "absolute", left: 0, right: 80, top: 1060, display: "flex", justifyContent: "center", opacity: p, transform: `translateY(${(1 - p) * 20}px)` }}>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", background: "rgba(255,255,255,0.97)", borderRadius: 28, padding: "16px 36px 18px", boxShadow: "0 18px 46px rgba(0,0,0,0.35)" }}>
        <span style={{ fontFamily: "'Inter'", fontWeight: 800, fontSize: 26, letterSpacing: "0.18em", color: "#111" }}>550 GSM TRACKIE</span>
        <div style={{ display: "flex", alignItems: "baseline", gap: 22, marginTop: 4 }}>
          <span style={{ position: "relative", fontFamily: "'Anton'", fontSize: 56, color: "#9A9A9A" }}>
            144 €
            <div style={{ position: "absolute", left: -6, right: -6, top: "52%", height: 6, background: RED, borderRadius: 3, transform: `rotate(-8deg) scaleX(${st})`, transformOrigin: "left center" }} />
          </span>
          <span style={{ fontFamily: "'Anton'", fontSize: 110, lineHeight: 1, color: RED, display: "inline-block", opacity: pr, transform: `scale(${0.7 + 0.3 * pr})` }}>69 €</span>
        </div>
      </div>
    </div>
  );
};

// ---------- Passwort sichern und Folgen ----------
const Pw: React.FC<{ t: number }> = ({ t }) => {
  if (t < 26.5 || t >= 27.5) return null;
  const p = inOut(t, 26.5, 27.5);
  return (
    <div style={{ position: "absolute", left: 0, right: 80, top: 1200, display: "flex", justifyContent: "center", opacity: p, transform: `translateY(${(1 - p) * 16}px)` }}>
      <div style={{ display: "flex", alignItems: "center", gap: 14, background: "#FFFFFF", borderRadius: 22, padding: "12px 24px", boxShadow: "0 14px 36px rgba(0,0,0,0.3)" }}>
        <svg width={26} height={30} viewBox="0 0 20 24"><rect x={2} y={10} width={16} height={12} rx={3} fill="#111" /><path d="M5.5 10 V7 a4.5 4.5 0 0 1 9 0 V10" stroke="#111" strokeWidth={2.4} fill="none" /></svg>
        <span style={{ fontFamily: "'Inter'", fontWeight: 800, fontSize: 32, letterSpacing: "0.04em", color: "#111" }}>PASSWORT SICHERN</span>
      </div>
    </div>
  );
};
const FOLLOW = { a: 27.3, check: 27.86 };
const Follow: React.FC<{ t: number }> = ({ t }) => {
  if (t < FOLLOW.a) return null;
  const p = ease(t, FOLLOW.a, 0.25);
  const done = t >= FOLLOW.check;
  const pop = interpolate(t, [FOLLOW.check, FOLLOW.check + 0.08, FOLLOW.check + 0.2], [1, 1.25, 1], clamp);
  const k = ease(t, FOLLOW.check - 0.03, 0.4, Easing.out(Easing.cubic));
  return (
    <>
      <div style={{ position: "absolute", left: 60, top: 260, width: 130, height: 160, opacity: p, transform: `scale(${0.88 + 0.12 * p})`, transformOrigin: "0 0" }}>
        <div style={{ width: 130, height: 130, borderRadius: 65, background: "#1E1712", border: "4px solid #FFFFFF", boxSizing: "border-box", display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 8px 24px rgba(0,0,0,0.35)" }}>
          <img src={staticFile("brand/salite-s-light.svg")} style={{ height: 66 }} />
        </div>
        <div style={{ position: "absolute", left: 39, top: 104, width: 52, height: 52, borderRadius: 26, background: done ? "#FFFFFF" : TT_RED, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${pop})` }}>
          {done ? (
            <svg width={30} height={30} viewBox="0 0 22 22"><path d="M5 11.5 L9.5 16 L17 6.5" stroke={TT_RED} strokeWidth={3.4} fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
          ) : (
            <svg width={28} height={28} viewBox="0 0 20 20"><path d="M10 3 V17 M3 10 H17" stroke="#FFF" strokeWidth={3.4} strokeLinecap="round" /></svg>
          )}
        </div>
      </div>
      {t >= FOLLOW.check - 0.03 && t < FOLLOW.check + 0.4 && (
        <div style={{ position: "absolute", left: 125, top: 390 }}>
          <div style={{ position: "absolute", left: -(18 + 46 * k), top: -(18 + 46 * k), width: 2 * (18 + 46 * k), height: 2 * (18 + 46 * k), borderRadius: "50%", border: "3px solid rgba(255,255,255,0.9)", boxSizing: "border-box", opacity: 0.8 * (1 - k) }} />
        </div>
      )}
    </>
  );
};

export const TrackieTikTok2: React.FC = () => {
  loadFonts();
  const fr = useCurrentFrame();
  const t = fr / TR2.fps;
  const [, k, fx, fy] = cam(t);
  const sh = (t >= 1.66 && t < 1.88 ? (1 - (t - 1.66) / 0.22) * 10 : 0) + (t < 0.2 ? (1 - t / 0.2) * 8 : 0);
  const fit = (v: number, size: number) => Math.min(0, Math.max(size - size * k, v));
  const x = fit(fx * (1 - k) + Math.sin(t * 90) * sh, 1080);
  const y = fit(fy * (1 - k) + Math.cos(t * 77) * sh, 1920);
  const trans = t >= 1.95 ? interpolate(t, [1.95, 2.25], [14, 0], clamp) : 0;
  const b = blurAt(t);
  const filt = [trans > 0.05 || b > 0.02 ? `blur(${trans + b * 7}px)` : "", b > 0.02 ? `brightness(${1 - 0.2 * b})` : ""].join(" ").trim();
  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      <div style={{ position: "absolute", inset: 0, filter: filt || undefined, transform: b > 0 || trans > 0 ? `scale(${1 + 0.02 * Math.max(b, trans / 14)})` : undefined }}>
        <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, transformOrigin: "0 0", transform: `translate(${x}px, ${y}px) scale(${k})` }}>
          <OffthreadVideo src={staticFile("rv/clip.mp4")} muted style={{ width: 1080, height: 1920 }} />
        </div>
      </div>
      <Hook t={t} />
      <Who t={t} />
      <Today t={t} />
      <Steps t={t} />
      <Pics t={t} />
      <Gsm t={t} />
      <Price t={t} />
      <Pw t={t} />
      <Follow t={t} />
      <Captions t={t} />
    </AbsoluteFill>
  );
};
