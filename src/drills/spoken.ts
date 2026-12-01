// Answers given by voice. Dictation writes "three fourths", "negative five", "two point five", "B."
// or "the answer is twelve"; this turns such text into what the checker already reads. Text with none
// of these words comes back unchanged, so typed answers are not touched.
const ONES: Record<string, number> = {
  zero: 0, one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10,
  eleven: 11, twelve: 12, thirteen: 13, fourteen: 14, fifteen: 15, sixteen: 16, seventeen: 17, eighteen: 18, nineteen: 19,
};
const TENS: Record<string, number> = { twenty: 20, thirty: 30, forty: 40, fifty: 50, sixty: 60, seventy: 70, eighty: 80, ninety: 90 };
const SCALE: Record<string, number> = { thousand: 1e3, million: 1e6, billion: 1e9 };
const DENOM: Record<string, number> = {
  half: 2, halves: 2, third: 3, thirds: 3, quarter: 4, quarters: 4, fourth: 4, fourths: 4, fifth: 5, fifths: 5,
  sixth: 6, sixths: 6, seventh: 7, sevenths: 7, eighth: 8, eighths: 8, ninth: 9, ninths: 9, tenth: 10, tenths: 10,
  eleventh: 11, elevenths: 11, twelfth: 12, twelfths: 12, sixteenth: 16, sixteenths: 16, twentieth: 20, twentieths: 20,
  hundredth: 100, hundredths: 100, thousandth: 1000, thousandths: 1000,
};
// a whole answer that dictation heard as a word
const HOMOPHONE: Record<string, string> = { to: "2", too: "2", for: "4", fore: "4", ate: "8", won: "1" };
const isNum = (w: string) => w in ONES || w in TENS || w === "hundred" || w in SCALE;
const SPOKEN = /\b(zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|negative|minus|plus|times|over|point|squared|cubed|percent|equals|half|halves|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?|divided|multiplied|root|answer)\b/i;

/** number words from i: returns [value, next index] or undefined */
function readNumber(w: string[], i: number): [number, number] | undefined {
  let total = 0, cur = 0, seen = false, j = i;
  for (; j < w.length; j++) {
    const t = w[j];
    if (t in ONES) cur += ONES[t];
    else if (t in TENS) cur += TENS[t];
    else if (t === "hundred") cur = (cur || 1) * 100;
    else if (t in SCALE) { total += (cur || 1) * SCALE[t]; cur = 0; }
    else if (t === "and" && seen && j + 1 < w.length && isNum(w[j + 1]) && !(w[j + 2] in DENOM)) continue;
    else break;
    seen = true;
  }
  return seen ? [total + cur, j] : undefined;
}

export function spoken(raw: string): string {
  const whole = raw.trim().toLowerCase().replace(/[.!?,;]+$/, "");
  if (whole in HOMOPHONE) return HOMOPHONE[whole];
  if (!SPOKEN.test(raw)) return raw;
  let s = raw.toLowerCase().replace(/[.!?;]+\s*$/, "").replace(/-(?=[a-z])/g, " ");
  s = s
    .replace(/^\s*(?:the\s+)?answer\s+is\s+/, "").replace(/^\s*(?:it\s+is|it's|that's|that\s+is)\s+/, "")
    .replace(/\bsquare\s+root\s+of\b/g, " sqrt ").replace(/\bto\s+the\s+power\s+of\b/g, " ^ ")
    .replace(/\bdivided\s+by\b/g, " / ").replace(/\bmultiplied\s+by\b/g, " * ").replace(/\b(?:is\s+)?equals?(?:\s+to)?\b/g, " = ");
  const w = s.split(/\s+/).filter(Boolean);
  const out: string[] = [];
  for (let i = 0; i < w.length; ) {
    const t = w[i];
    const n = readNumber(w, i);
    if (n) {
      let [v, j] = n;
      let text = `${v}`;
      if (w[j] === "point") { // two point five, three point one four
        let d = "", k = j + 1;
        while (k < w.length && (w[k] in ONES && ONES[w[k]] < 10 || /^\d+$/.test(w[k]))) d += w[k] in ONES ? ONES[w[k]] : w[k], k++;
        if (d) text = `${v}.${d}`, j = k;
      }
      if (w[j] in DENOM) { text = `${text}/${DENOM[w[j]]}`; j++; } // three fourths
      else if (w[j] === "and" && (w[j + 1] === "a" || w[j + 1] === "one") && w[j + 2] in DENOM) { text = `(${text}+1/${DENOM[w[j + 2]]})`; j += 3; } // two and a half
      else if (w[j] === "and") { // two and three fourths
        const m = readNumber(w, j + 1);
        if (m && w[m[1]] in DENOM) { text = `(${text}+${m[0]}/${DENOM[w[m[1]]]})`; j = m[1] + 1; }
      }
      out.push(text); i = j; continue;
    }
    if ((t === "a" || t === "an") && w[i + 1] in DENOM) { out.push(`1/${DENOM[w[i + 1]]}`); i += 2; continue; }
    if (t === "point" && w[i + 1] in ONES) { out.push("0"); w[i] = "point"; // "point five" -> 0.5
      let d = "", k = i + 1; while (k < w.length && w[k] in ONES && ONES[w[k]] < 10) d += ONES[w[k]], k++;
      out[out.length - 1] = `0.${d}`; i = k; continue; }
    if (t === "negative" || t === "minus") out.push("-");
    else if (t === "plus") out.push("+");
    else if (t === "times") out.push("*");
    else if (t === "over") out.push("/");
    else if (t === "squared") out.push("^2");
    else if (t === "cubed") out.push("^3");
    else if (t === "percent") { /* the card states the unit */ }
    else out.push(t);
    i++;
  }
  return out.join(" ").replace(/-\s+(?=[\d(a-z])/g, "-").replace(/\s*\^\s*/g, "^").replace(/\s*\/\s*/g, "/").replace(/^\s*[a-z]\s*=\s*/, "").trim();
}

const LETTER: Record<string, number> = { a: 0, ay: 0, b: 1, be: 1, bee: 1, c: 2, see: 2, sea: 2, d: 3, dee: 3, e: 4, f: 5, g: 6, h: 7 };
const plain = (s: string) => s.toLowerCase().replace(/\$|\\[a-z]+|[{}]/g, "").replace(/[^a-z0-9./%+-]+/g, " ").trim();

/** The option a spoken or typed answer means: its text, its letter ("B", "option b"), or the only option containing every word said. */
export function matchChoice(raw: string, options: string[]): string | undefined {
  const said = plain(raw.replace(/[.!?]+\s*$/, ""));
  if (!said) return undefined;
  const texts = options.map(plain);
  let i = texts.indexOf(said);
  if (i >= 0) return options[i];
  i = texts.indexOf(plain(spoken(raw)));
  if (i >= 0) return options[i];
  const letter = said.replace(/^(?:letter|option|choice|answer)\s+/, "");
  if (letter in LETTER && LETTER[letter] < options.length) return options[LETTER[letter]];
  const words = said.split(" ");
  const hits = texts.map((t, k) => (words.every((x) => ` ${t} `.includes(` ${x} `)) ? k : -1)).filter((k) => k >= 0);
  if (hits.length === 1) return options[hits[0]];
  const starts = texts.map((t, k) => (t.startsWith(said) ? k : -1)).filter((k) => k >= 0);
  return starts.length === 1 ? options[starts[0]] : undefined;
}
