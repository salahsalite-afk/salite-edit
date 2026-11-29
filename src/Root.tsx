import { Composition } from "remotion";
import { Main, OUTRO_FRAMES } from "./Main";
import { IG, IG_FRAMES, Instagram } from "./ig/Instagram";
import { Runway, RW } from "./ig/Runway";
import { RBF, RunwayBF } from "./ig/RunwayBF";
import { RC, RunwayClean } from "./ig/RunwayClean";
import { CARD, SafetyCard } from "./card/SafetyCard";
import { Mockup } from "./card/TracksuitMockup";
import { FIT_STORY, FIT_STORY_DEFAULT, FitStory, fitStoryFrames } from "./story/FitStory";
import { LINEUP, LINEUP_DEFAULT, LineupPan, lineupFrames } from "./story/LineupPan";
import { FIT_SINGLE, FIT_SINGLE_DEFAULT, FitSingle } from "./story/FitSingle";
import { FPS as NEWS_FPS, NEWS_FRAMES, SaliteNews } from "./bf/SaliteNews";
import { BlackWeekHotel, HOTEL, HOTEL_FRAMES } from "./bf/BlackWeekHotel";
import { GFPS, GTA_FRAMES, GtaBox } from "./bf/GtaBox";
import { WA, WA_FRAMES, WaChannel } from "./bf/WaChannel";
import { CB, CB_FRAMES, CutBeat } from "./bf/CutBeat";
import { MT, MT_FRAMES, MainTikTok } from "./bf/MainTikTok";
import { ST, ST_FRAMES, StoryTikTok } from "./bf/StoryTikTok";
import { WA2, WA2_FRAMES, WaChannel2 } from "./bf/WaChannel2";
import { LS, LS_FRAMES, LongsleeveTikTok } from "./bf/LongsleeveTikTok";
import { IGS, IGS_FRAMES, IgStoryShoot } from "./bf/IgStoryShoot";
import { LS2, LS2_FRAMES, LongsleeveTikTok2 } from "./bf/LongsleeveTikTok2";
import { MOD, MOD_FRAMES, ModelsTikTok } from "./bf/ModelsTikTok";
import { TR, TR_FRAMES, TrackieTikTok } from "./bf/TrackieTikTok";
import { TR2, TR2_FRAMES, TrackieTikTok2 } from "./bf/TrackieTikTok2";
import { LV, LV_FRAMES, LiveTikTok } from "./bf/LiveTikTok";
import { CO, CO_FRAMES, CouchTikTok } from "./bf/CouchTikTok";
import { LS3, LS3B, LS3_FRAMES, LongsleeveTikTok3 } from "./bf/LongsleeveTikTok3";
import { BEAMER, SafetyBeamer } from "./card/SafetyBeamer";
import { BEAMER_CLEAN, SafetyBeamerClean } from "./card/SafetyBeamerClean";
import { COMIC_CARD, COMIC_SLIDES, SafetyComicCard, SafetyComicSlides } from "./card/SafetyComic";

// Werte exakt aus ffprobe von public/video.mp4:
// HEVC 2160x3840 (9:16), 60 fps, 78,227 s, bt709 SDR
export const SOURCE = {
  width: 2160,
  height: 3840,
  fps: 60,
  durationInFrames: Math.floor(78.227007 * 60), // 4693
};

export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="Main"
      component={Main}
      fps={SOURCE.fps}
      width={SOURCE.width}
      height={SOURCE.height}
      durationInFrames={SOURCE.durationInFrames + OUTRO_FRAMES}
    />
    {/* Instagram-Post Black Friday: RED-Runway-Film im 4:5 Rahmen */}
    <Composition id="Instagram" component={Instagram} fps={IG.fps} width={IG.width} height={IG.height} durationInFrames={IG_FRAMES} />
    {/* Runway-Film Vollbild 16:9 ohne Tanktop-Look, Musik ungeschnitten */}
    <Composition id="RunwayPlain" component={Runway} defaultProps={{ variant: "plain" as const }} fps={RW.fps} width={RW.width} height={RW.height} durationInFrames={RW.frames} />
    <Composition id="RunwayInsta" component={Runway} defaultProps={{ variant: "insta" as const }} fps={RW.fps} width={RW.width} height={RW.height} durationInFrames={RW.frames} />
    <Composition id="RunwayTikTok" component={Runway} defaultProps={{ variant: "tiktok" as const }} fps={RW.fps} width={RW.width} height={RW.height} durationInFrames={RW.frames} />
    {/* Runway-Film mit BLACK FRIDAY hinter dem Model am Anfang, ohne Titel */}
    <Composition id="RunwayBF" component={RunwayBF} defaultProps={{ glass: false, outro: false }} fps={RBF.fps} width={RBF.width} height={RBF.height} durationInFrames={RBF.frames} />
    {/* gleiche Version mit Glas-Schrift */}
    <Composition id="RunwayBFGlass" component={RunwayBF} defaultProps={{ glass: true, outro: true }} fps={RBF.fps} width={RBF.width} height={RBF.height} durationInFrames={RBF.frames} />
    {/* Version 1 clean (Geschäftspartner) und Version 2 mit Standbild-Preisen */}
    <Composition id="RunwayClean" component={RunwayClean} defaultProps={{ freeze: false, track: false }} fps={RC.fps} width={RC.width} height={RC.height} durationInFrames={RC.frames} />
    <Composition id="RunwayFreeze" component={RunwayClean} defaultProps={{ freeze: true, track: false }} fps={RC.fps} width={RC.width} height={RC.height} durationInFrames={RC.frames} />
    <Composition id="RunwayTrack" component={RunwayClean} defaultProps={{ freeze: false, track: true, drone: true, ramp: false }} fps={RC.fps} width={RC.width} height={RC.height} durationInFrames={RC.frames} />
    {/* markierte V3 ohne Drohne: Scan-Sound und Zeitlupen-Rampe */}
    <Composition id="RunwayTrackRamp" component={RunwayClean} defaultProps={{ freeze: false, track: true, drone: false, ramp: true }} fps={RC.fps} width={RC.width} height={RC.height} durationInFrames={RC.frames} />
    {/* V4: Drohnen-Einschub beim grauen Look mit Standbild von oben */}
    <Composition id="RunwayDrone" component={RunwayClean} defaultProps={{ freeze: true, track: false, drone: false, ramp: false, droneCut: true }} fps={RC.fps} width={RC.width} height={RC.height} durationInFrames={RC.frames} />
    {/* Sicherheitskarte Fahrschule (Satire) */}
    <Composition id="SafetyCard" component={SafetyCard} fps={CARD.fps} width={CARD.width} height={CARD.height} durationInFrames={CARD.frames} />
    {/* Sicherheitskarte für den Beamer (16:9), Fahrlehrer erklärt Feld für Feld */}
    <Composition id="SafetyBeamer" component={SafetyBeamer} fps={BEAMER.fps} width={BEAMER.width} height={BEAMER.height} durationInFrames={BEAMER.frames} />
    {/* reduzierte Beamer-Karte: nur ein paar Sekunden im Bild */}
    <Composition id="SafetyBeamerClean" component={SafetyBeamerClean} fps={BEAMER_CLEAN.fps} width={BEAMER_CLEAN.width} height={BEAMER_CLEAN.height} durationInFrames={BEAMER_CLEAN.frames} />
    {/* Comic-Sicherheitskarte: dezente Karte und Slideshow */}
    <Composition id="SafetyComicCard" component={SafetyComicCard} fps={COMIC_CARD.fps} width={COMIC_CARD.width} height={COMIC_CARD.height} durationInFrames={COMIC_CARD.frames} />
    <Composition id="SafetyComicSlides" component={SafetyComicSlides} fps={COMIC_SLIDES.fps} width={COMIC_SLIDES.width} height={COMIC_SLIDES.height} durationInFrames={COMIC_SLIDES.frames} />
    {/* Fit-Story: ein Look aus allen Perspektiven in einer Instagram Story */}
    <Composition id="FitStory" component={FitStory} defaultProps={FIT_STORY_DEFAULT} fps={FIT_STORY.fps} width={FIT_STORY.width} height={FIT_STORY.height} durationInFrames={1} />
    <Composition id="FitStoryVideo" component={FitStory} defaultProps={{ ...FIT_STORY_DEFAULT, animate: true }} fps={FIT_STORY.fps} width={FIT_STORY.width} height={FIT_STORY.height} durationInFrames={fitStoryFrames(FIT_STORY_DEFAULT.figures.length)} />
    {/* Lookbook-Line-up: Kamera gleitet von Figur zu Figur, Black-Friday-Preise, Leoparden-Läufer */}
    <Composition id="LineupPan" component={LineupPan} defaultProps={LINEUP_DEFAULT} fps={LINEUP.fps} width={LINEUP.width} height={LINEUP.height} durationInFrames={lineupFrames(LINEUP_DEFAULT.figures.length)} />
    {/* Story mit einem Look auf kleinem Leoparden-Teppich */}
    <Composition id="FitSingle" component={FitSingle} defaultProps={FIT_SINGLE_DEFAULT} fps={FIT_SINGLE.fps} width={FIT_SINGLE.width} height={FIT_SINGLE.height} durationInFrames={FIT_SINGLE.frames} />
    <Composition id="FitSingleCurtain" component={FitSingle} defaultProps={{ ...FIT_SINGLE_DEFAULT, backdrop: "curtain" as const }} fps={FIT_SINGLE.fps} width={FIT_SINGLE.width} height={FIT_SINGLE.height} durationInFrames={FIT_SINGLE.frames} />
    <Composition id="FitSingleSilver" component={FitSingle} defaultProps={{ ...FIT_SINGLE_DEFAULT, backdrop: "silver" as const }} fps={FIT_SINGLE.fps} width={FIT_SINGLE.width} height={FIT_SINGLE.height} durationInFrames={FIT_SINGLE.frames} />
    {/* SALITE News: Pink Trackie als Nachrichtenbeitrag, TikTok 1080x1920, 60 fps wie die Quelle */}
    <Composition id="SaliteNews" component={SaliteNews} defaultProps={{}} fps={NEWS_FPS} width={1080} height={1920} durationInFrames={NEWS_FRAMES} />
    {/* Black-Week-Teaser vor der Hotel-Einfahrt (19.11.) */}
    <Composition id="BlackWeekHotel" component={BlackWeekHotel} defaultProps={{}} fps={HOTEL.fps} width={HOTEL.width} height={HOTEL.height} durationInFrames={HOTEL_FRAMES} />
    {/* Boxkampf im Open-World-Game-Look (HUD, Zeitlupe, Charakterwechsel) */}
    <Composition id="GtaBox" component={GtaBox} defaultProps={{}} fps={GFPS} width={1080} height={1920} durationInFrames={GTA_FRAMES} />
    {/* WhatsApp-Kanal-Aufruf mit Passwort speichern */}
    <Composition id="WaChannel" component={WaChannel} defaultProps={{}} fps={WA.fps} width={WA.width} height={WA.height} durationInFrames={WA_FRAMES} />
    {/* Longsleeve-Video 3: for free, 39 € gestrichen, Häkchen-Liste, Details, LIVE 19:15 */}
    <Composition id="LongsleeveTikTok3" component={LongsleeveTikTok3} defaultProps={{}} fps={LS3.fps} width={LS3.width} height={LS3.height} durationInFrames={LS3_FRAMES} />
    {/* Longsleeve-Video 3, flüssigerer Take (30 fps), gleicher Schnitt */}
    <Composition id="LongsleeveTikTok3B" component={LongsleeveTikTok3} defaultProps={{ clip: "ls4/clip.mp4" }} fps={LS3B.fps} width={LS3.width} height={LS3.height} durationInFrames={LS3B.frames} />
    {/* Couch-Dialog: Detail aus 4K, Passwort, Insta, 80 % weg, Jogger 30 €, Black Friday */}
    <Composition id="CouchTikTok" component={CouchTikTok} defaultProps={{}} fps={CO.fps} width={CO.width} height={CO.height} durationInFrames={CO_FRAMES} />
    {/* LIVE 17:30: heute live, Longsleeves, letzte Chance */}
    <Composition id="LiveTikTok" component={LiveTikTok} defaultProps={{}} fps={LV.fps} width={LV.width} height={LV.height} durationInFrames={LV_FRAMES} />
    {/* Trackie-Video 2 (Garage): Longsleeve for free, Liste, heute, Schritte, 550 GSM, Details, 69 €, Folgen */}
    <Composition id="TrackieTikTok2" component={TrackieTikTok2} defaultProps={{}} fps={TR2.fps} width={TR2.width} height={TR2.height} durationInFrames={TR2_FRAMES} />
    {/* Trackie-Video: Hook 69 €, Shopify-Mitteilungen, Kommentar, 550 GSM, Details, Folgen */}
    <Composition id="TrackieTikTok" component={TrackieTikTok} defaultProps={{}} fps={TR.fps} width={TR.width} height={TR.height} durationInFrames={TR_FRAMES} />
    {/* Model-Casting: ohne Zooms, Karten unter den Gesichtern, Plus weg, speichern, Kommentar, Instagram */}
    <Composition id="ModelsTikTok" component={ModelsTikTok} defaultProps={{}} fps={MOD.fps} width={MOD.width} height={MOD.height} durationInFrames={MOD_FRAMES} />
    {/* Longsleeve-Video 2: Hook for free, Ibos Kommentar, Ablauf, Preise, Kassen-Sound */}
    <Composition id="LongsleeveTikTok2" component={LongsleeveTikTok2} defaultProps={{}} fps={LS2.fps} width={LS2.width} height={LS2.height} durationInFrames={LS2_FRAMES} />
    {/* Instagram-Story vom Shooting: Preis, keine Winterjacke, Passwörter laufen aus, Link */}
    <Composition id="IgStoryShoot" component={IgStoryShoot} defaultProps={{}} fps={IGS.fps} width={IGS.width} height={IGS.height} durationInFrames={IGS_FRAMES} />
    {/* Longsleeve-Video: 0 €, 550 GSM, 69 €, Details, Instagram */}
    <Composition id="LongsleeveTikTok" component={LongsleeveTikTok} defaultProps={{}} fps={LS.fps} width={LS.width} height={LS.height} durationInFrames={LS_FRAMES} />
    {/* WhatsApp-Kanal V2: Satz ungeschnitten, Kanal 1.761 Follower, echte Kommentare, Passwort-Mitteilung */}
    <Composition id="WaChannel2" component={WaChannel2} defaultProps={{}} fps={WA2.fps} width={WA2.width} height={WA2.height} durationInFrames={WA2_FRAMES} />
    {/* Story-TikTok: Freundin fremdgegangen (iMessage-Beweis, Wendung Trackie) */}
    <Composition id="StoryTikTok" component={StoryTikTok} defaultProps={{}} fps={ST.fps} width={ST.width} height={ST.height} durationInFrames={ST_FRAMES} />
    {/* Main-TikTok Black Week: Animationen, Klick-Karten, Zahlen hinter den Personen */}
    <Composition id="MainTikTok" component={MainTikTok} defaultProps={{}} fps={MT.fps} width={MT.width} height={MT.height} durationInFrames={MT_FRAMES} />
    {/* Beat-Schnitt der 6 Clips (Drop, Zooms, Effekte) */}
    <Composition id="CutBeat" component={CutBeat} defaultProps={{}} fps={CB.fps} width={CB.width} height={CB.height} durationInFrames={CB_FRAMES} />
    {/* Digitales Tracksuit-Mockup (transparent), je Farbe */}
    {(["grey", "black", "bordeaux", "pink"] as const).map((c) => (
      <Composition key={c} id={`Mockup-${c}`} component={Mockup} defaultProps={{ color: c }} fps={30} width={1200} height={1800} durationInFrames={1} />
    ))}
  </>
);
