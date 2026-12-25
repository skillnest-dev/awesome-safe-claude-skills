---
name: humblebrag
description: Turns the project you just built into launch posts for Reddit, Show HN, Product Hunt and X that follow each community's rules and don't read like ads, plus a posting schedule and honest replies to comments. Use when the user wants to launch, announce, promote or share a project, write a Reddit, Hacker News, Product Hunt or X post about it, asks where to post it, or needs to reply to comments on a launch post.
---

# humblebrag

You built it. Now tell people, without getting removed, downvoted or ignored.

Most launch posts fail for boring reasons: a subreddit rule nobody read, a title that sounds like an ad, words that scream "AI wrote this", posting the same text everywhere on the same day, or a defensive reply to the first critical comment. This skill avoids all of them.

## 1. Understand the project

Read what exists before asking anything: README, package.json / pyproject / manifest.json, the landing page or store listing if there's a link, and the git log for what was built recently. Work out:

- What it is, in one plain sentence, and who it's for.
- The one or two things that make it different. Look for real decisions in the code, not adjectives.
- What it costs (free, open source, freemium, price) and the link people should use.
- Whether AI wrote much of it (assume yes if unclear and ask).

Then ask the user only what you couldn't infer, at most 3 questions, in one message. Typical gaps: target audience, the link to share, where they've already posted.

## 2. Pick channels

Recommend 2-4 places, in order, with one line each on why. Match the *users*, not just builders:

- Developer tool → Show HN (if it's substantial and tryable without signup), the subreddit of the ecosystem (r/ClaudeCode, r/vscode, r/rust...), r/SideProject.
- Consumer app or extension → the subreddit of the problem it solves, r/SideProject, Product Hunt.
- Anything visual → X thread with a GIF.

Say plainly when a channel is a bad fit (e.g. a small weekend AI-built tool on Show HN, whose rules exclude quickly generated one-off projects).

## 3. Get each community's rules

For every subreddit, fetch the live rules as described in [references/channels.md](references/channels.md) (`about/rules.json` and `about.json`). If fetching fails, ask the user to paste the sidebar rules. Note: required flair, self-promo limits, banned words or strings, and whether promo goes in a weekly thread only.

For HN, Product Hunt and X, use the defaults in references/channels.md.

## 4. Write the drafts

One draft per channel, each with a different angle, so the same people don't see the same post twice. Follow references/channels.md for format. Every draft:

- Title or hook that says what it is and the interesting angle in plain words. No hype, no ALL CAPS, no emoji walls, no revenue numbers.
- Body in three short parts: the problem from the builder's own experience, what was built plus the decisions that make it different, a specific question.
- First person, concrete, honest about AI help and about what's rough.
- One link, near the end.

Save each draft to a file and lint it before showing it:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/lint_post.py" draft-reddit.md --channel reddit --ban "/day"
```

Channels: `reddit`, `hn`, `producthunt`, `x`. Add one `--ban` per string the community forbids. If `${CLAUDE_SKILL_DIR}` isn't set (agents other than Claude Code), use the path of this skill's folder. Fix every error and every warning that applies, then lint again. If Python isn't available, apply the same checks by reading the draft against references/channels.md.

## 5. Plan the schedule

Give a short plan: which channel on which day, 2-3 days apart, the best posting window for each audience, which flair to choose, and a reminder to reply to comments during the first 1-2 hours. Include what to post in between (genuinely helpful comments in those communities, no links) if the account is new or has mostly self-promotion.

## 6. Write the launch kit

Write everything to `launch-kit.md` in the project root (or where the user asks):

1. Channel plan and schedule.
2. Each draft, ready to paste, with title, flair and rule notes.
3. A short reply playbook for the comments this project is likely to get (pricing, "AI could build this", competitor comparison, limitations), drafted from [references/reply-playbook.md](references/reply-playbook.md) with the project's real facts filled in.

Show the user the titles and the plan in chat, and point to the file for the full drafts.

## 7. When comments come in

If the user pastes a comment, draft a reply following references/reply-playbook.md: concede what's true first, be specific, keep it short, never argue or fake anything. Lint the reply with `--channel reddit` (or the right channel). If the user writes in a language other than the community's, give the reply in the community's language and explain it to the user in theirs.

## Never

- Invent users, numbers, testimonials or quotes.
- Suggest asking for upvotes, vote rings, sockpuppets or buying engagement.
- Hide that a post is about the user's own project.
- Post on the user's behalf without their explicit go-ahead for that specific post.
