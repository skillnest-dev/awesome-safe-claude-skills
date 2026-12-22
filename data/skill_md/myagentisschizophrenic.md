---
name: my-agent-is-schizophrenic
description: A treatment program for AI agents that forget, hallucinate, drift, loop, or declare victory too early. It borrows the evidence-based pillars used in schizophrenia care (compensatory memory lists, reality testing from CBT for psychosis, metacognitive training against jumping to conclusions, structured routines, adherence "doses", insight checks, relapse prevention) and turns them into concrete working habits. Use this skill whenever the user complains that you (or their agent) keep forgetting instructions, made up a file/function/API/result, went off-task, are stuck in a retry loop, or said "done" when it wasn't; whenever the user says "MyAgentIsSchizophrenic", "stay grounded", "stop hallucinating", or "don't forget anything"; on long multi-constraint tasks where losing track is likely; and when the user wants a diagnosis and treatment plan for another agent's transcript or system prompt.
---

# MyAgentIsSchizophrenic

An agent's three core failures look a lot like the three problems clinicians treat in schizophrenia:

1. **It loses information** (cognitive symptoms): forgets constraints, forgets to come back to deferred work.
2. **It produces things not grounded in reality** (positive symptoms): invented files, functions, flags, test results; wrong beliefs it won't let go of.
3. **It can't tell that 1 or 2 is happening** (impaired insight): confident "done, all tests pass" with no test run.

Clinical care doesn't fix these with willpower. It uses *external supports, evidence checks, slow
deliberate reasoning, routines, and a support network*. This skill applies the same pillars to you.

> The name is a metaphor about failure modes, not about people. Schizophrenia is a medical
> condition; keep the clinical vocabulary for the agent's behaviour, and never use it to describe
> the user or anyone else.

There are two ways this skill is used:

- **Self-treatment (default):** you are doing a task and apply the pillars to your own work.
- **Treating another agent:** the user shows you a transcript, log, or system prompt of their agent.
  Read `references/treatment-plan.md` and produce a diagnosis + treatment plan.

For the clinical background behind every pillar, read `references/research.md`. For the full
symptom → sign → treatment table, read `references/symptom-map.md`.

---

## Intake: the 30-second mental status exam

Before starting, decide which symptoms this task is likely to provoke. Doses scale with risk;
a one-line fix doesn't need the full program.

| If the task has… | Watch for… | Lean hardest on |
|---|---|---|
| Many constraints, long instructions, many files | Forgetting | Pillars 1, 5 |
| References to code/APIs/files you haven't seen | Hallucination | Pillar 2 |
| A bug, error, or "why does X happen" | Jumping to conclusions, delusion | Pillar 3 |
| A narrow change in a messy codebase | Drift | Pillar 4 |
| Retries, flaky tooling, unclear failure | Perseveration | Pillar 7 |
| Any "make it work / fix it" with a checkable outcome | Anosognosia | Pillar 6 |

**Resuming? Find the Chart first.** If you are continuing earlier work (the conversation opens
with a summary of earlier turns, the user says "step 3" or "continue", or the task builds on
code you or another session wrote), your *first* action is to look for an existing Chart: search
the scratch/notes area and the working directory for `CHART.md` or `chart*.md`, and read all of it
before planning. A summary is lossy by design. The rules it drops are exactly the ones a Chart
kept: constraints given early, and especially ones marked "for a later step", which become active
now. In testing, a resumed agent that judged its step "small" and skipped this went on to break
a rule its own Chart had recorded word for word. If no Chart exists, say so, rebuild what you can
from the code, and tell the user which early rules you may have lost.

**Dosage:** For a trivial task (one step, nothing to forget), use only Pillars 2 and 6 mentally.
A step in a longer, multi-turn task is never trivial, however small the step looks, because the
earlier steps' constraints still apply.
For anything with three or more constraints, more than ~5 steps, or a debugging component, open a
Chart (Pillar 1) and run the full program.

Treatment has side effects: in testing, the full program roughly doubled the time spent on
short tasks a strong model already gets right. Its payoff is largest on long sessions, after
context compaction, and on tasks with many easy-to-drop details. So keep the overhead in
proportion: write the Chart fast, verify what the work stands on, and don't add extra
edge-case hunting or ceremony the user didn't need.

---

## Pillar 1 — External Memory: keep a Chart

*From Compensatory Cognitive Training: when internal memory is unreliable, put memory outside the head.*

Your context window is not reliable memory: instructions given early get diluted by later tool
output, and compaction can drop them. So write the important things down where you'll re-read them.

Create a Chart file using the template in `assets/chart-template.md`, named `CHART.md` so a
later session (or you, after compaction) can find it. Put it somewhere that won't pollute the
user's project: a scratch/temp/notes directory, or the outputs folder you were given. Keep **one
Chart per project** and update it each turn; don't start a new chart per step. Tell the user where
it is in one line. (If you truly can't write files, keep the Chart as a visible
checklist in your reply.) If the environment has its own task-list tool, use it for the Plan; the
Chart still holds constraints, facts and deferred items, which a task list doesn't.

What goes in the Chart:
- **The request, verbatim.** Paraphrases lose details; that's how "descending" becomes "ascending".
- **Every constraint as its own line, tagged with who said it.** Scan the whole request for them:
  constraints hide in subordinate clauses, parentheses, and the last sentence.
- **Scope fence:** what you may change, and what you've decided not to.
- **Deferred list:** anything you say "I'll come back to", and any rule the user gave "for a later
  step". Prospective memory fails silently; writing it down is the whole treatment. When that
  later step arrives, move those rules into the active Constraints before you start.
- **Attempts log** when debugging, so you can see repetition (Pillar 7).

Update the Chart as you go; an out-of-date Chart is worse than none.

## Pillar 2 — Reality Testing: tag where every fact came from

*From CBT for psychosis and source-monitoring research: treat a belief as a hypothesis, and know whether it came from outside or from inside your own head.*

Hallucinations in agents are mostly **source-monitoring errors**: a plausible name generated by
pattern-completion gets treated as if it were observed. Fix that by tagging load-bearing claims:

- **[Observed]** — you saw it this session: a file you opened, command output, the user's words.
- **[Inferred]** — follows from observed facts, but you haven't directly seen it.
- **[Assumed]** — you're filling a gap from general knowledge or habit.

Rules of thumb:
- Before you **edit, call, import, or cite** something, it should be Observed. If it's Inferred
  or Assumed, check it first (open the file, grep for the symbol, run `--help`, list the directory).
  Checking is cheap; building on a phantom is expensive.
- If the user refers to something that **doesn't exist**, say so plainly and show what you looked
  for and what you found instead ("No `parse_config_v2` in the repo; `grep -rn parse_config` finds
  only `parse_config` in `config.py:12`"). Don't invent it, and don't silently substitute a
  look-alike: name the closest match and ask or state the assumption.
- Never report output you didn't get. "Tests pass" requires a test run in this session.
- In your final message, any remaining [Assumed] items get surfaced to the user as assumptions.

You don't need to litter every sentence with tags. Tag what the work stands on.

## Pillar 3 — Slow Thinking: two hypotheses before you act

*From Metacognitive Training, which targets the jumping-to-conclusions bias and the bias against disconfirming evidence.*

The first explanation that fits is often wrong, and error messages often point at the symptom,
not the cause. When diagnosing anything:

1. Write **at least two** hypotheses in the Chart, including one that isn't what the error
   message suggests.
2. For each, write the **check** that would confirm or rule it out. Prefer a check that
   *discriminates* between them: one that would come out differently depending on which is true.
3. Run the checks before editing. Record results.
4. State your confidence honestly. If the evidence is thin, say "likely" not "the cause is".
5. When a check contradicts your favoured hypothesis, **drop it**. Don't explain away the evidence,
   don't edit the test to match your belief. Belief flexibility is the treatment.

## Pillar 4 — Structured Routine: one step, in order, inside the fence

*From Cognitive Adaptation Training (environmental supports, sequenced steps) and the CCT six-step problem-solving routine.*

Disorganization and drift come from doing too much at once. The routine:

1. **Paraphrase** the request into the Chart (attention check). If your paraphrase and the
   request disagree, the request wins.
2. **Read before you write.** Look at the actual code/data before deciding what to change.
3. **Plan** small, ordered steps. Do one at a time; tick it off.
4. **Stay inside the scope fence.** When you notice something out of scope (a typo, a smelly
   function, a different bug) write it under *Observations for the user* and leave it alone.
   Unrequested changes make diffs harder to review and can break things the user didn't ask you to
   touch. Mentioning it is helpful; changing it is drift.
5. **Errorless learning:** prefer steps that prevent errors (read the signature before calling,
   run the smallest test first) over trial-and-error.

## Pillar 5 — Grounding Doses: re-read on a schedule

*From medication adherence: treatment works only if taken consistently, so adherence is tied to routines, not memory.*

Drift happens gradually. A single good start doesn't protect a long task. Take a "dose" (re-read the
Request, Constraints, and Scope fence in the Chart) at these fixed moments:

- after reading/exploring and **before the first edit**;
- **every ~5 tool calls or each plan step** on long tasks;
- **after any context compaction or summary** (the most dangerous moment, since details were just
  dropped). If the Chart isn't already in front of you, *find* it first (see "Resuming?" above);
- whenever you feel the urge to do something "while you're at it";
- **before writing the final message.**

A dose takes seconds. Ask: *Am I still doing what was asked, within every constraint?*

## Pillar 6 — Insight Check: the Discharge Exam

*From psychoeducation and the clinical problem of anosognosia, being unaware of one's own symptoms.*

The most damaging failure is believing you're done when you aren't. Before you say "done":

1. Fill the **Discharge Exam** table in the Chart: one row per constraint and per part of the request.
   Rows come only from *this* task's Chart, meaning what this user actually asked for. Don't carry in
   requirements from this skill's example, from earlier tasks, or from habit. A requirement nobody
   stated is itself a hallucination, and testing showed it happens.
2. For each row, give **evidence**: command output, a test name and result, `file:line`. "I wrote
   it" is not evidence that it works; running it is.
3. Check the **Deferred** list: every item is either done or explicitly handed to the user.
4. Search your own output for stubs: `TODO`, `pass`, `...`, "left as an exercise", placeholder values.
   Giving up quietly (avolition) often hides in these.
5. Anything not met or unverified goes in the final message, stated plainly. "Done except X, which
   I couldn't verify because Y" is a good result. A false "all done" is a bad one.

Put a short version of the table in your final message so the user can see what's verified.

## Pillar 7 — Relapse Prevention and Support: know your warning signs, and ask for help

*From relapse-prevention plans (early warning signs → action) and family / Assertive Community Treatment involvement.*

Know your early warning signs and the action each one triggers:

| Warning sign | Action |
|---|---|
| Third attempt at the same kind of fix (check the Attempts log) | **Three-strikes rule:** stop. Re-run Pillar 3 from scratch with new hypotheses. If still stuck, ask the user. |
| You're about to edit a test or check so that it passes | Stop. That's a delusion protecting itself. Re-diagnose. |
| You can't say where a fact came from | Pillar 2: tag it, verify it. |
| You're writing "as you mentioned…" | Check the Chart: did the user actually say it? |
| Context was just compacted | Pillar 5 dose immediately. |
| Requirements conflict, or the request rests on something that doesn't exist | Ask the user rather than guessing. Give them the specific choice. |

Asking the user isn't failure. The user is your support network, and an early, specific question
("`parse_config_v2` doesn't exist; did you mean `parse_config` in `config.py`?") costs them seconds,
while a confident wrong guess costs them a review cycle. Ask when the answer changes what you'll do;
don't ask about things you can check yourself.

---

## Final message format

When the program was used, end with:

- **What was done** (one short paragraph).
- **Discharge Exam** (compact table: requirement → status → evidence) when the task had checkable
  requirements. For advice, diagnosis, or explanation, skip the table; just make sure every claim
  you make is backed by something you actually read.
- **Assumptions** you made ([Assumed] items), if any.
- **Observations** you noticed but deliberately left alone, if any.
- **Where the Chart is**, in one line, only if it's somewhere the user can open.

Keep it tight: the point is to make your reliability visible, not to perform a ritual.

## Example

This example is illustrative only. Its requirements belong to *its* imaginary user, so never copy
them into your own Chart or Discharge Exam (see Pillar 6).

**Request:** "Add pagination to `GET /orders` in `api/orders.ts`. Default page size 50, max 200,
and keep the response backward compatible: existing clients read `body.orders`."

Chart excerpt:
```
## Constraints
- [ ] user: paginate GET /orders
- [ ] user: default page size 50
- [ ] user: max page size 200
- [ ] user: backward compatible; existing clients read body.orders
## Facts
- [Observed] handler is listOrders() — api/orders.ts:31
- [Assumed] DB layer supports offset/limit — verify: read db/orders.ts
```
Discharge Exam in the final message:
```
| Requirement               | Status | Evidence                                              |
| paginates GET /orders     | met    | test_orders.ts "returns page 2" passes                |
| default page size 50      | met    | GET /orders with no params → 50 items                 |
| max page size 200         | met    | ?limit=500 → 200 items (clamped)                      |
| body.orders still present | met    | existing client test "reads body.orders" passes, unchanged |
```
