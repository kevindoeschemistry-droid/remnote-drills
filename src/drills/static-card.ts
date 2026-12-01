// Phone-ready drill cards. RemNote's mobile app doesn't run plugins, so a drill card can't be an
// empty shell that the plugin fills in. Instead every drill card carries one real generated
// problem as ordinary card text (front: the problem; back: the answer and the worked solution),
// plus the seed that made it. On the phone you review it like any flashcard; on desktop the
// widget rebuilds the very same problem from the seed and checks your answer.
//
// After you review a card it gets a new problem: right away on desktop (queue event), or at the
// next desktop start for reviews done on the phone (the card's review count went up).
import { BuiltInPowerupCodes } from "@remnote/plugin-sdk";
import type { RNPlugin, RichTextInterface } from "@remnote/plugin-sdk";
import { DRILL_POWERUP, DRILL_SLOT } from "./deck";
import { generateFor } from "./registry";
import { resolveTarget, Target } from "./target";
import type { Problem } from "./types";

export const SEED_SLOT = "seed";
const REPS_KEY = "drills.staticReps"; // remId -> review count when its problem was written
// Bump when the written form of a card changes, so every card is rewritten once (2: options on the front;
// 3: the back is the bare answer and the explanation is an Extra Card Detail child).
const FORMAT = "3";
const FORMAT_KEY = "drills.staticFormat";

export const newSeed = () => (Date.now() ^ Math.floor(Math.random() * 0xffffffff)) >>> 0;

/** "$x^2$ and $$\int$$" -> RemNote rich text with LaTeX elements */
export function richFromMd(text: string): RichTextInterface {
  const out: any[] = [];
  const re = /\$\$([\s\S]+?)\$\$|\$([^$]+?)\$/g;
  let last = 0;
  let m: RegExpExecArray | null;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(text.slice(last, m.index));
    out.push(m[1] !== undefined ? { i: "x", text: m[1].trim(), block: true } : { i: "x", text: m[2].trim() });
    last = re.lastIndex;
  }
  if (last < text.length) out.push(text.slice(last));
  return out;
}

const tex = (t: string): any => ({ i: "x", text: t });
const LETTERS = "ABCDEFGH";

/** An answer as plain words where it has them ("7/36", "36000", "Negative"), so it can be said aloud or typed and
 *  compared with the back of the card; anything that needs notation stays LaTeX. */
export function plainAnswer(a: Problem["answer"], answerTex: string): string | undefined {
  if (a.kind === "choice") return a.correct.replace(/\$/g, "").trim();
  if (a.kind === "self") return undefined;
  let s = answerTex.trim();
  // one "label = value" loses its label; several (a tuple) keep theirs, or the fields could not be told apart
  if ((s.match(/=/g) ?? []).length === 1) s = s.slice(s.indexOf("=") + 1).trim();
  s = s.replace(/\\q?quad/g, " ");
  s = s.replace(/\\[,;!]|\\ /g, "").replace(/\\(?:text|mathrm)\{([^{}]*)\}/g, " $1").replace(/\^\\circ/g, "°").trim();
  const frac = s.match(/^(-?)\\[dt]?frac\{(\d+)\}\{(\d+)\}(.*)$/);
  if (frac) s = `${frac[1]}${frac[2]}/${frac[3]}${frac[4]}`;
  const sci = s.match(/^(-?[\d.]+) ?\\times ?10\^\{(-?\d+)\}(.*)$/);
  if (sci) s = `${sci[1]} × 10^${sci[2]}${sci[3]}`;
  return /[\\{}_]/.test(s) || !/\d/.test(s) ? undefined : s.replace(/\s+/g, " ");
}

function answerRich(a: Problem["answer"], answerTex: string): any[] {
  // a drawing to compare with: the picture is the answer
  if (a.kind === "self") return a.figure ? [{ i: "i", url: `data:image/svg+xml;base64,${toBase64(a.figure)}`, percent: 50 }] : ["Compare with the description: "];
  const said = plainAnswer(a, answerTex);
  return said !== undefined ? [said] : [tex(answerTex)];
}

/** card front: the problem as you'd see it on paper */
export function frontOf(p: Problem, header: string): RichTextInterface {
  const out: any[] = [`${header} · `, ...richFromMd(p.prompt.replace(/\s*\n+\s*/g, " "))];
  if (p.figure) out.push({ i: "i", url: `data:image/svg+xml;base64,${toBase64(p.figure)}`, percent: 50 });
  if (p.parts?.length)
    p.parts.forEach((pt, i) => {
      // one question needs no number, and a bare "Answer" label says nothing
      const single = p.parts!.length === 1;
      if (!single || !/^(answer|pick|choose|which)\??$/i.test(pt.ask.trim())) out.push(single ? "  " : `  (${i + 1}) `, ...richFromMd(pt.ask));
      // a choice is only answerable if its options are on the front
      if (pt.answer.kind === "choice") pt.answer.options.forEach((o, j) => out.push(`  (${LETTERS[j]}) `, ...richFromMd(o)));
    });
  else if (p.answer.kind === "choice") p.answer.options.forEach((o, i) => out.push(`  (${LETTERS[i]}) `, ...richFromMd(o)));
  else if (p.answer.kind === "tuple") out.push("  Give ", ...p.answer.fields.flatMap((f, i) => [...(i ? [", "] : []), tex(f.tex || f.label)]), ".");
  return out;
}

/** card back: the answer and nothing else, so RemNote's own answer box (typed or spoken) has one thing to match */
export function backOf(p: Problem): RichTextInterface {
  if (p.parts?.length) return p.parts.flatMap((pt, i) => [p.parts!.length === 1 ? "" : `${i ? "  " : ""}(${i + 1}) `, ...answerRich(pt.answer, pt.answerTex)]).filter((x) => x !== "");
  return answerRich(p.answer, p.answerTex);
}

/** shown under the back as extra detail: which letter it was, and why */
export function detailOf(p: Problem): RichTextInterface {
  const out: any[] = [];
  const letter = (a: Problem["answer"]) => (a.kind === "choice" ? `(${LETTERS[Math.max(0, a.options.indexOf(a.correct))]}) ` : "");
  if (p.parts?.length)
    p.parts.forEach((pt, i) => {
      const bits = [letter(pt.answer), ...(pt.explain ? richFromMd(pt.explain) : [])].filter((x) => x !== "");
      if (bits.length) out.push(p.parts!.length === 1 ? "" : `${out.length ? "  " : ""}(${i + 1}) `, ...bits);
    });
  else {
    if (letter(p.answer)) out.push(letter(p.answer));
    if (p.steps.length) out.push(...p.steps.flatMap((s, i) => [...(i ? [" → "] : []), ...richFromMd(s)]));
  }
  return out.filter((x) => x !== "");
}

function toBase64(s: string): string {
  const bytes = new TextEncoder().encode(s);
  let bin = "";
  bytes.forEach((b) => (bin += String.fromCharCode(b)));
  return btoa(bin);
}

const headerFor = (t: Target) => (t.code ? `Drill ${t.code}` : `Drill · ${t.title}`);

async function reviewCount(rem: any): Promise<number> {
  try {
    const cards = await rem.getCards();
    return cards.reduce((n: number, c: any) => n + (c.repetitionHistory?.length ?? 0), 0);
  } catch {
    return 0;
  }
}

/** The explanation lives in one child marked Extra Card Detail: RemNote shows it after the flip, and it is not part
 *  of the answer that a typed or spoken response is compared with. */
async function writeDetail(plugin: RNPlugin, rem: any, detail: RichTextInterface) {
  try {
    let d: any;
    for (const c of await rem.getChildrenRem()) if (await c.hasPowerup(BuiltInPowerupCodes.ExtraCardDetail)) { d = c; break; }
    if (!detail.length) { if (d) await d.remove(); return; }
    if (!d) {
      d = await plugin.rem.createRem();
      if (!d) return;
      await d.setParent(rem);
      await d.addPowerup(BuiltInPowerupCodes.ExtraCardDetail);
    }
    await d.setText(detail);
  } catch (e) {
    console.error("[Drills] could not write the card's detail line", e);
  }
}

/** Put a new problem on the card. */
export async function writeProblem(plugin: RNPlugin, rem: any, targetName: string, reps?: Record<string, number>) {
  const target = resolveTarget(targetName);
  if (!target) return false;
  const seed = newSeed();
  const p = generateFor(target, seed);
  await rem.setText(frontOf(p, headerFor(target)));
  await rem.setBackText(backOf(p));
  await writeDetail(plugin, rem, detailOf(p));
  await rem.setPowerupProperty(DRILL_POWERUP, SEED_SLOT, [String(seed)]);
  if (reps) reps[rem._id] = await reviewCount(rem);
  return true;
}

/**
 * Give every drill card a written-out problem, and a fresh one to any card reviewed since its
 * problem was written. Returns how many cards changed.
 */
export async function refreshStaticCards(plugin: RNPlugin): Promise<number> {
  const pu = await plugin.powerup.getPowerupByCode(DRILL_POWERUP);
  const rems = (await pu?.taggedRem()) ?? [];
  const reps = (await plugin.storage.getSynced<Record<string, number>>(REPS_KEY)) ?? {};
  const reformat = (await plugin.storage.getSynced<string>(FORMAT_KEY)) !== FORMAT;
  let changed = 0;
  for (const rem of rems) {
    const target = (await rem.getPowerupProperty(DRILL_POWERUP, DRILL_SLOT))?.trim();
    if (!target || !resolveTarget(target)) continue;
    const seed = (await rem.getPowerupProperty(DRILL_POWERUP, SEED_SLOT))?.trim();
    const n = await reviewCount(rem);
    if (!reformat && seed && reps[rem._id] !== undefined && n <= reps[rem._id]) continue;
    try {
      if (await writeProblem(plugin, rem, target, reps)) changed++;
    } catch (e) {
      console.error("[Drills] could not write a problem for", target, e);
    }
    if (changed % 25 === 0) await plugin.storage.setSynced(REPS_KEY, reps);
  }
  await plugin.storage.setSynced(REPS_KEY, reps);
  await plugin.storage.setSynced(FORMAT_KEY, FORMAT);
  return changed;
}

/** After a review on desktop: the card gets its next problem right away. */
export async function reseedAfterReview(plugin: RNPlugin, cardId: string | undefined) {
  if (!cardId) return;
  const card = await plugin.card.findOne(cardId);
  const rem = card ? await plugin.rem.findOne(card.remId) : undefined;
  if (!rem || !(await rem.hasPowerup(DRILL_POWERUP))) return;
  const target = (await rem.getPowerupProperty(DRILL_POWERUP, DRILL_SLOT))?.trim();
  if (!target) return;
  const reps = (await plugin.storage.getSynced<Record<string, number>>(REPS_KEY)) ?? {};
  await writeProblem(plugin, rem, target, reps);
  await plugin.storage.setSynced(REPS_KEY, reps);
}
