---
url: https://skillnest.dev/skills/anti-defensive-writing-skill/
title: "Anti-Defensive Writing Skill: Stop AI Weakening Your Paper"
description: "A lightweight skill and prompt that stops AI edits filling academic papers with self-weakening phrases. The 12 rules, before and after examples, and how to install."
h1: "Anti-Defensive Writing: A Skill for Confident Academic Papers"
repo: "Adkid-Zephyr/anti-defensive-writing-Skill"
---

# Anti-Defensive Writing: A Skill for Confident Academic Papers

## The problem
Many people who let AI revise a paper find it full of apologies before a reviewer has said anything: "unfortunately", "limited effect", "still clearly behind". The structure reads like a work report and the language censors itself. The author (Adkid-Zephyr) calls this **defensive writing**, and says it hands reviewers the knife along with instructions.

## The principle
One rule drives the skill: **a paper is a product launch, not a project summary.** A launch talks about one thing, your strongest advantage. Don't set up contests you can't win, don't call a result you don't lead a loss, and treat experiments as tools for the argument, not a warehouse of results.

## Before and after
| | Defensive | Launch principle |
|---|---|---|
| A limitation | "Although our method improves accuracy on two in-domain datasets, we must admit we have not tested cross-domain generalization, so these results should be read with caution." | "Our method improves accuracy on two in-domain datasets; cross-domain generalization has not been evaluated." |
| Structure | "We first tried A, then B, and finally chose C." | "Problem X matters, current methods lack Y, we propose Z; here is the evidence." |
| Conclusion | Ends by doubting itself | Reinforces what was solved, shown and why it matters |

## The 12 rules in short
Narrative built around strengths; no work-report structure; no contests on dimensions you lose; state advantages plainly; control the scope of comparisons; no self-weakening phrases; a local weakness is not a verdict on the whole method; every experiment has a job; the abstract and introduction open the launch; the conclusion only reinforces.

## Install
Copy a skill folder into your skills directory (Chinese and English versions):
```bash
cp -r skills/anti-defensive-writing-en ~/.claude/skills/
```
Codex users can add the plugin with `codex plugin marketplace add Adkid-Zephyr/anti-defensive-writing-Skill`. Or paste the short prompt from `prompts/` into any AI chat. Keep honest limitations in the paper: the skill removes self-sabotage, not facts reviewers need.
