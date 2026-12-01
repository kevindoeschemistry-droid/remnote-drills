import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { usePlugin, QueueInteractionScore } from "@remnote/plugin-sdk";
import { generateFor } from "../drills/registry";
import { resolveTarget } from "../drills/target";
import { placeText, primaryPlace, resolveSkill, videosFor } from "../drills/skills";
import { anchorFor, openPlace } from "../drills/anchors";
import { getBindings } from "../drills/deck";
import { check, previewTex } from "../drills/check";
import { recurrencePreview } from "../drills/check-kinds";
import { getProgress, recordAttempt, resetProgress, SkillProgress, EMPTY } from "../drills/progress";
import type { Answer, CheckResult, Problem } from "../drills/types";
import { ago } from "../drills/warm";
import { play } from "../drills/sound";
import { recordTime } from "../drills/times";
import { tickMove } from "../drills/moves";
import { matchChoice } from "../drills/spoken";

/** Problems with checked steps walk through them until the skill has this many in a row;
 *  after that only the final answer is asked, and a miss drops back into the steps. */
const FADE_AT = 3;
type PartMark = "ok" | "miss" | "shown";
import { MathText, Tex } from "./MathText";

type Phase = "answering" | "correct" | "wrong" | "revealed";

const newSeed = () => (Date.now() ^ Math.floor(Math.random() * 0xffffffff)) >>> 0;

/** Keep typing inside the drill from triggering RemNote's queue shortcuts. */
const stop = (e: React.SyntheticEvent) => e.stopPropagation();

function inputHelp(a: Answer): { placeholder: string; hint: string } {
  switch (a.kind) {
    case "ode":
      return {
        placeholder: a.ic ? "y = …" : "y = …   (use C for the constant)",
        hint: "Type math like 2x, e^(3x), ln|x|, sqrt(x), sin(x). Implicit answers (y^2 = …) are fine.",
      };
    case "ode2":
      return {
        placeholder: a.ic || a.particular ? `y${a.particular ? "_p" : ""} = …   (in terms of ${a.v})` : "y = …   (use C1, C2)",
        hint: `Type math like 3cos(2${a.v}) - sin(2${a.v}), (C1 + C2 ${a.v})e^(-${a.v}) or ${a.v}^2 e^(3${a.v}).`,
      };
    case "expression":
      return {
        placeholder: `${a.label ?? "answer"} = …${a.unit ? `   (${a.unit})` : ""}`,
        hint: a.rel
          ? `A number${a.unit ? ` in ${a.unit}` : ""} — within 1% counts. 2.5e4 and 25000 both work.`
          : a.vars?.length === 0 ? "A number: 2, sqrt(5), 3/2 …" : "Type math like 2e^(3x), 1 + x - x^3/6.",
      };
    case "recurrence":
      return {
        placeholder: "a_{n+k} = …   (k as the recurrence needs)",
        hint: "Write coefficients as a_{n+2}, a_(n+2) or a_n; any index letter (n, k, m) works.",
      };
    case "roots":
      return { placeholder: `${a.label ?? "r"} = …, …`, hint: "Separate roots with commas, e.g. 1/2, -1." };
    case "indexed":
      return { placeholder: `${a.label} = …   (in terms of n)`, hint: "Use n, e.g. (n pi/2)^2 or n^2." };
    case "eigenfunctions":
      return { placeholder: "y_n = …   (in terms of n and x)", hint: "Use n and x, e.g. sin(n pi x/3). Any constant multiple is fine." };
    default:
      return { placeholder: "", hint: "" };
  }
}

export function DrillPanel({
  skill,
  mode,
  onNext,
  onResult,
  seed: startSeed,
  hidePrompt,
}: {
  skill: string;
  mode: "card" | "session";
  onNext?: () => void;
  /** called once per problem when it's settled: right first time, or not */
  onResult?: (correct: boolean) => void;
  /** start on this problem (the one written on the card) */
  seed?: number;
  /** the card already shows the problem text */
  hidePrompt?: boolean;
}) {
  const plugin = usePlugin();
  const target = resolveTarget(skill)!;
  const meta = { ...resolveSkill(target.skillId)!, id: target.key, title: target.title };
  const placeSkill = target.skillId;
  const [seed, setSeed] = useState(() => startSeed ?? newSeed());
  const showPrompt = !hidePrompt || seed !== startSeed;
  const problem: Problem = useMemo(() => generateFor(target, seed), [target.key, seed]);
  const parts = problem.parts;
  const [guided, setGuided] = useState(true);
  const [partIdx, setPartIdx] = useState(0);
  const [marks, setMarks] = useState<PartMark[]>([]);
  const [partMissed, setPartMissed] = useState(false);
  const stepping = !!parts && guided;
  // the answer being asked right now: the current step's, or the final one
  const a: Answer = stepping ? parts![partIdx].answer : problem.answer;
  const nFields = a.kind === "tuple" ? a.fields.length : 1;
  const [inputs, setInputs] = useState<string[]>([""]);
  const [chosen, setChosen] = useState<string | null>(null);
  // a "draw it" answer: has the solution been uncovered yet?
  const [shown, setShown] = useState(false);
  const [phase, setPhase] = useState<Phase>("answering");
  const [result, setResult] = useState<CheckResult | null>(null);
  const [progress, setProgress] = useState<SkillProgress>(EMPTY);
  const soundOn = useRef(true);
  // when this problem was put in front of you; a first-try right answer is timed from here
  const shownAt = useRef(Date.now());
  useEffect(() => {
    shownAt.current = Date.now();
  }, [target.key, seed]);
  const timeIt = useCallback(() => {
    if (problem.template) void recordTime(plugin, problem.template, (Date.now() - shownAt.current) / 1000);
  }, [plugin, problem.template]);
  // the sound for a right answer, played straight from the click: the flourish when this answer completes the streak
  const cheer = useCallback(
    (countsForStreak: boolean, at: number) => {
      if (soundOn.current) play(countsForStreak && !progress.cleared && progress.consecutive + 1 >= at ? "clear" : "correct");
    },
    [progress.cleared, progress.consecutive],
  );
  const [clearAt, setClearAt] = useState(5);
  const [prefSource, setPrefSource] = useState<string | undefined>();
  const [missedOnce, setMissedOnce] = useState(false);
  const [showMethod, setShowMethod] = useState(false);
  const firstRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    let live = true;
    (async () => {
      const ca = (await plugin.settings.getSetting<number>("drill-clear-at")) || 5;
      soundOn.current = (await plugin.settings.getSetting<boolean>("drill-sound")) ?? true;
      const pref = (await plugin.settings.getSetting<string>("drill-label-source")) || undefined;
      const p = await getProgress(plugin, meta.id);
      if (live) {
        setClearAt(ca);
        setPrefSource(pref);
        setProgress(p);
      }
    })();
    return () => {
      live = false;
    };
  }, [plugin, meta.id]);

  const progressRef = useRef(progress);
  progressRef.current = progress;
  useEffect(() => {
    setInputs(Array(nFields).fill(""));
    setChosen(null);
    setShown(false);
    setPhase("answering");
    setResult(null);
    setMissedOnce(false);
    setGuided(progressRef.current.consecutive < FADE_AT);
    setPartIdx(0);
    setMarks([]);
    setPartMissed(false);
    firstRef.current?.focus();
  }, [problem]);
  useEffect(() => {
    setInputs(Array(nFields).fill(""));
    setChosen(null);
    setShown(false);
  }, [partIdx, guided, nFields]);

  const done = phase === "correct" || phase === "revealed";
  const reported = useRef<Problem | null>(null);
  useEffect(() => {
    if (!done || !onResult || reported.current === problem) return;
    reported.current = problem;
    onResult(phase === "correct" && !missedOnce);
  }, [done, phase, missedOnce, problem, onResult]);
  // a movement break: counted once per settled problem, whoever is listening
  const [move, setMove] = useState<string | null>(null);
  const counted = useRef<Problem | null>(null);
  useEffect(() => {
    if (!done || counted.current === problem) return;
    counted.current = problem;
    let live = true;
    void tickMove(plugin).then((m) => {
      if (live && m) setMove(m);
    });
    return () => {
      live = false;
    };
  }, [done, problem, plugin]);

  const miss = useCallback(
    async (kind: "wrong" | "revealed") => {
      if (missedOnce) return;
      setMissedOnce(true);
      setProgress(await recordAttempt(plugin, meta.id, kind, clearAt));
    },
    [missedOnce, plugin, meta.id, clearAt]
  );

  /** a step is settled (right, missed, or shown): mark it and move on, or finish */
  const settleStep = useCallback(
    async (mark: PartMark, missedSoFar: boolean) => {
      setMarks((ms) => {
        const out = [...ms];
        out[partIdx] = mark;
        return out;
      });
      setPartMissed(false);
      if (partIdx < parts!.length - 1) {
        setPartIdx(partIdx + 1);
        setPhase("answering");
        return;
      }
      if (missedSoFar) setPhase("revealed");
      else {
        setPhase("correct");
        if (mark === "ok") cheer(true, clearAt);
        timeIt();
        setProgress(await recordAttempt(plugin, meta.id, "correct", clearAt));
      }
    },
    [partIdx, parts, plugin, meta.id, clearAt, cheer, timeIt]
  );

  const submit = useCallback(
    async (answer: string | string[]) => {
      if (done) return;
      const r = check({ ...problem, answer: a }, answer);
      setResult(r);
      if (r.status === "syntax" || r.status === "needs-constant" || r.status === "has-constant") return;
      if (stepping) {
        if (r.status === "correct") {
          setResult({ status: "correct", message: partIdx < parts!.length - 1 ? `Step ${partIdx + 1} ✓` : r.message });
          if (soundOn.current && partIdx < parts!.length - 1) play("step");
          return settleStep(partMissed ? "miss" : "ok", missedOnce);
        }
        await miss("wrong");
        if (a.kind === "choice" || a.kind === "self") return settleStep("miss", true);
        setPartMissed(true);
        setPhase("wrong");
        return;
      }
      if (parts && r.status !== "correct") {
        // final answer only, and it's off: find the step that broke
        await miss("wrong");
        setGuided(true);
        setPartIdx(0);
        setPhase("answering");
        setResult({ status: "wrong", message: "Not quite. Let's find the step: work it one piece at a time." });
        return;
      }
      if (r.status === "correct") {
        setPhase("correct");
        // a miss earlier on this problem already broke the streak
        cheer(!missedOnce, clearAt);
        if (!missedOnce) {
          timeIt();
          setProgress(await recordAttempt(plugin, meta.id, "correct", clearAt));
        }
      } else {
        setPhase(a.kind === "choice" || a.kind === "self" ? "revealed" : "wrong");
        if (!missedOnce) {
          setMissedOnce(true);
          setProgress(await recordAttempt(plugin, meta.id, "wrong", clearAt));
        }
      }
    },
    [done, problem, a, stepping, partIdx, parts, partMissed, settleStep, miss, missedOnce, plugin, meta.id, clearAt, cheer, timeIt]
  );

  const doCheck = useCallback(() => submit(a.kind === "tuple" ? inputs : inputs[0]), [submit, inputs, a.kind]);

  const reveal = useCallback(async () => {
    setPhase("revealed");
    if (parts) setMarks((ms) => parts.map((_, i) => ms[i] ?? "shown"));
    await miss("revealed");
  }, [miss, parts]);

  const showStep = useCallback(async () => {
    await miss("revealed");
    setResult(null);
    await settleStep("shown", true);
  }, [miss, settleStep]);

  const next = useCallback(() => (onNext ? onNext() : setSeed(newSeed())), [onNext]);

  const rate = useCallback(
    async (score: QueueInteractionScore) => {
      try {
        await plugin.queue.rateCurrentCard(score);
      } catch {
        await plugin.app.toast("Use the queue's rating buttons for this card.");
      }
    },
    [plugin]
  );

  const onKey = (e: React.KeyboardEvent, i: number) => {
    e.stopPropagation();
    if (e.key !== "Enter") return;
    e.preventDefault();
    if (done) return next();
    if (a.kind === "tuple" && i < nFields - 1 && !inputs[i + 1]) {
      (e.currentTarget.parentElement?.parentElement?.querySelectorAll("input")[i + 1] as HTMLInputElement)?.focus();
      return;
    }
    doCheck();
  };

  const setInput = (i: number, v: string) => {
    setInputs((xs) => xs.map((x, k) => (k === i ? v : x)));
    if (phase === "wrong") setPhase("answering");
  };

  const help = inputHelp(a);
  const place = primaryPlace(placeSkill, prefSource);
  // where the label goes: "anchor" (your PDF at the section), "pdf" (your PDF), or the wiki
  const [bookTarget, setBookTarget] = useState<"anchor" | "pdf" | "wiki">("wiki");
  useEffect(() => {
    let live = true;
    (async () => {
      if (!place) return;
      const t = (await anchorFor(plugin, place)) ? "anchor" : (await getBindings(plugin))[place.source.id] ? "pdf" : "wiki";
      if (live) setBookTarget(t);
    })();
    return () => {
      live = false;
    };
  }, [plugin, place?.source.id, place?.ref]);
  const videos = videosFor(place);
  const [showVideos, setShowVideos] = useState(false);
  const openBook = async () => {
    if (!place) return;
    const r = await openPlace(plugin, place);
    if (r !== "none") return setBookTarget((t) => (t === "wiki" ? "pdf" : t));
    await plugin.app.toast(
        `No ${place.source.short} PDF found in RemNote. Upload it, or open it and run “Drills: Anchor this section”.`
      );
  };
  const preview = useMemo(() => {
    const s = inputs[0] ?? "";
    if (!s.trim()) return null;
    return a.kind === "recurrence" ? recurrencePreview(s) : previewTex(s);
  }, [inputs, a.kind]);

  return (
    <div className="odd-panel" onKeyDown={stop} onKeyUp={stop} onKeyPress={stop}>
      {move && (
        <div className="odd-move">
          <span>
            <b>Movement break:</b> {move}
          </span>
          <button className="odd-source odd-source-btn" onClick={() => setMove(null)}>
            Done
          </button>
        </div>
      )}
      <div className="odd-header">
        <span className="odd-skill">
          {place && (
            <>
              {bookTarget !== "wiki" ? (
                <button
                  className="odd-source odd-source-btn"
                  onClick={openBook}
                  title={bookTarget === "anchor" ? "Open your PDF at this section" : "Open your PDF (anchor this section to jump straight to it)"}
                >
                  📖 {placeText(place)}
                </button>
              ) : (
                <button className="odd-source odd-source-btn" onClick={openBook} title="Open this section in your PDF (finds and links the book's PDF if it's in RemNote)">
                  {placeText(place)}
                </button>
              )}
              {videos.length > 0 && " "}
              {videos.length > 0 && (
                <button
                  className="odd-source odd-source-btn"
                  onClick={() => setShowVideos((v) => !v)}
                  title="Videos that teach this section"
                >
                  🎬{videos.length > 1 ? ` ${videos.length}` : ""}
                </button>
              )}
              {" · "}
            </>
          )}
          {meta.title}
        </span>
        <span className="odd-pips" title={`${progress.consecutive} in a row`}>
          {Array.from({ length: clearAt }, (_, i) => (
            <span key={i} className={"odd-pip" + (i < Math.min(progress.consecutive, clearAt) ? " on" : "")} />
          ))}
        </span>
        <span className="odd-count">
          {progress.cleared ? (
            <span title="Five in a row at some point. It stays warm; keep doing it as often as you like.">
              Warm ✓ · {progress.correct} rep{progress.correct === 1 ? "" : "s"}
              {progress.lastPracticed ? ` · last ${ago(progress.lastPracticed)}` : ""}
            </span>
          ) : (
            <>{Math.min(progress.consecutive, clearAt)} / {clearAt}</>
          )}
        </span>
      </div>

      {showVideos && videos.length > 0 && (
        <div className="odd-videos">
          {videos.map((v) => (
            <a key={v.url} className="odd-video" href={v.url} target="_blank" rel="noopener noreferrer">
              🎬 {v.title}
            </a>
          ))}
        </div>
      )}

      {showPrompt ? (
        <div className="odd-prompt">
          <MathText text={problem.prompt} />
        </div>
      ) : (
        <div className="odd-hint">Answer the problem on this card:</div>
      )}
      {problem.figure && showPrompt && <div className="odd-figure" dangerouslySetInnerHTML={{ __html: problem.figure }} />}

      {parts && (stepping || done) && (
        <ol className="odd-parts">
          {parts.map((pt, i) => {
            const settled = done || i < partIdx;
            const mk = marks[i];
            return (
              <li key={i} className={"odd-part" + (settled ? ` done ${mk ?? ""}` : i === partIdx ? " now" : " todo")}>
                <span className="odd-part-mark">
                  {settled ? (mk === "ok" ? "✓" : mk === "shown" ? "👁" : mk === "miss" ? "✗" : "•") : i === partIdx ? "→" : i + 1}
                </span>
                <span className="odd-part-body">
                  <MathText text={pt.ask} />
                  {settled && (
                    <span className="odd-part-answer">
                      {pt.answer.kind === "self" ? (
                        // a drawing stays on screen after you grade it, so a miss can be studied
                        pt.answer.figure && <span className="odd-figure" dangerouslySetInnerHTML={{ __html: pt.answer.figure }} />
                      ) : (
                        <Tex tex={pt.answerTex} />
                      )}
                      {pt.explain && (
                        <span className="odd-part-explain">
                          <MathText text={pt.explain} />
                        </span>
                      )}
                    </span>
                  )}
                </span>
              </li>
            );
          })}
        </ol>
      )}
      {parts && !stepping && !done && (
        <div className="odd-hint odd-fade">
          Final answer only ({progress.consecutive} in a row).{" "}
          <button className="odd-linkbtn" onClick={() => setGuided(true)}>
            Walk me through it
          </button>
        </div>
      )}

      {parts && done ? null : a.kind === "self" ? (
        <div className="odd-self">
          {!shown && !done ? (
            <button className="odd-btn primary" onClick={() => setShown(true)}>
              I've drawn it: show the answer
            </button>
          ) : (
            <>
              {a.figure && <div className="odd-figure" dangerouslySetInnerHTML={{ __html: a.figure }} />}
              {!done && (
                <div className="odd-row">
                  <button className="odd-btn primary" onClick={() => submit("ok")}>
                    Mine matches
                  </button>
                  <button className="odd-btn" onClick={() => submit("no")}>
                    Not yet
                  </button>
                </div>
              )}
            </>
          )}
        </div>
      ) : a.kind === "choice" ? (
        <div className="odd-choices">
          {a.options.map((opt, oi) => {
            const cls =
              "odd-choice" +
              (done && opt === a.correct ? " right" : "") +
              (done && chosen === opt && opt !== a.correct ? " missed" : "");
            return (
              <button
                key={opt}
                className={cls}
                disabled={done}
                onClick={() => {
                  setChosen(opt);
                  submit(opt);
                }}
              >
                <span className="odd-choice-letter">{"ABCDEFGH"[oi]}</span> {opt}
              </button>
            );
          })}
          {!done && (
            <input
              ref={firstRef}
              className="odd-input odd-choice-say"
              value={inputs[0] ?? ""}
              placeholder="or say it: the letter or the answer, then Enter"
              spellCheck={false}
              autoComplete="off"
              onChange={(e) => setInput(0, e.target.value)}
              onKeyDown={(e) => {
                if (e.key !== "Enter") return;
                const opt = matchChoice(inputs[0] ?? "", a.options);
                if (!opt) return setInput(0, "");
                setChosen(opt);
                submit(opt);
              }}
            />
          )}
        </div>
      ) : a.kind === "tuple" ? (
        <div className="odd-fields">
          {a.fields.map((f, i) => (
            <label key={f.label} className="odd-field">
              <span className="odd-field-label">
                <Tex tex={f.tex} /> =
              </span>
              <input
                ref={i === 0 ? firstRef : undefined}
                className="odd-input"
                value={inputs[i] ?? ""}
                spellCheck={false}
                autoCapitalize="off"
                autoComplete="off"
                onChange={(e) => setInput(i, e.target.value)}
                onKeyDown={(e) => onKey(e, i)}
                readOnly={done}
              />
              <span className="odd-field-preview">
                {inputs[i]?.trim() && previewTex(inputs[i]) ? <Tex tex={previewTex(inputs[i])!} /> : null}
              </span>
            </label>
          ))}
          {!done && (
            <button className="odd-btn primary odd-fields-check" onClick={doCheck}>
              Check
            </button>
          )}
        </div>
      ) : (
        <>
          <div className="odd-row">
            <input
              ref={firstRef}
              className="odd-input"
              value={inputs[0] ?? ""}
              placeholder={help.placeholder}
              spellCheck={false}
              autoCapitalize="off"
              autoComplete="off"
              onChange={(e) => setInput(0, e.target.value)}
              onKeyDown={(e) => onKey(e, 0)}
              readOnly={done}
            />
            {!done && (
              <button className="odd-btn primary" onClick={doCheck}>
                Check
              </button>
            )}
          </div>
          <div className="odd-preview">
            {preview ? (
              <>
                reads as <Tex tex={preview} />
              </>
            ) : (
              <span className="odd-hint">{help.hint}</span>
            )}
          </div>
        </>
      )}

      {result && (
        <div className={"odd-result " + (phase === "correct" ? "ok" : result.status === "wrong" ? "bad" : "warn")}>
          {result.message}
        </div>
      )}

      {done && !parts && (
        <div className="odd-solution">
          <div className="odd-answer">
            <Tex tex={problem.answerTex} />
          </div>
          <ol className="odd-steps">
            {problem.steps.map((s, i) => (
              <li key={i}>
                <MathText text={s} />
              </li>
            ))}
          </ol>
        </div>
      )}

      {showMethod && meta.method && (
        <div className="odd-method">
          <div className="odd-method-title">Method · {meta.short}</div>
          <ul>
            {meta.method.map((line, i) => (
              <li key={i}>
                <MathText text={line} />
              </li>
            ))}
          </ul>
        </div>
      )}

      <div className="odd-actions">
        {stepping && !done && (
          <button className="odd-btn" onClick={showStep} title="See this step's answer and why, then carry on (breaks the streak)">
            Show this step
          </button>
        )}
        {!done && (
          <button className="odd-btn" onClick={reveal}>
            Show solution
          </button>
        )}
        {meta.method && (
          <button
            className={"odd-btn" + (phase === "wrong" && !showMethod ? " nudge" : "")}
            onClick={() => setShowMethod((v) => !v)}
            title="Formulas, when to use them, and the usual traps"
          >
            {showMethod ? "Hide method" : "Method"}
          </button>
        )}
        {done && (
          <button className="odd-btn primary" onClick={next}>
            Next problem ↵
          </button>
        )}
        {mode === "card" && done && (
          <>
            {phase === "correct" && !missedOnce ? (
              <button className="odd-btn good" onClick={() => rate(QueueInteractionScore.GOOD)}>
                Rate Good → next card
              </button>
            ) : (
              <button className="odd-btn again" onClick={() => rate(QueueInteractionScore.AGAIN)}>
                Rate Again → next card
              </button>
            )}
          </>
        )}
        {mode === "session" && (
          <button
            className="odd-btn subtle"
            onClick={async () => {
              await resetProgress(plugin, meta.id);
              setProgress(await getProgress(plugin, meta.id));
            }}
          >
            reset streak
          </button>
        )}
      </div>
    </div>
  );
}
