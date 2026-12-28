---
url: https://skillnest.dev/skills/spring-boot-skills/
title: "Spring Boot Skills for Claude Code: Version-Aware Conventions"
description: "spring-boot-skills stops Claude Code guessing in Spring Boot: version-aware skills for REST conventions, JPA, Flyway and more, for Spring Boot 3 and 4. Install."
h1: "Spring Boot Skills: Make Claude Code Follow Your Spring Conventions"
repo: "rrezartprebreza/spring-boot-skills"
---

# Spring Boot Skills: Make Claude Code Follow Your Spring Conventions

## The problem
The README puts it bluntly: AI coding agents are great at Python and hallucinate in Spring Boot. They use `@Autowired` field injection instead of constructor injection, return `ResponseEntity` where you have a standard response wrapper, ignore your exception hierarchy and invent a new one, write schema SQL by hand when you use Flyway, and emit pre-GA Spring AI artifact names that no longer exist in Maven Central.

## What it does
spring-boot-skills (rrezartprebreza) is a set of version-aware skills for Claude Code and Codex. Each skill is a Markdown file the agent reads before touching your code, describing your conventions, stack and gotchas rather than generic Spring Boot from years ago. When you ask "add an orders endpoint", the agent matches the request to skills such as `rest-api-conventions` or `spring-data-jpa` and codes with your response envelope, status mapping and pagination contract. You then verify the changes with your own tests.

## Install
```bash
claude plugin marketplace add rrezartprebreza/spring-boot-skills
claude plugin install spring-boot-4-skills@spring-boot-skills   # Spring Boot 4
claude plugin install spring-boot-3-skills@spring-boot-skills   # Spring Boot 3
```
Pick the plugin that matches your Spring Boot version.

## Tips
* Edit the skills to match your project: the value is in your conventions, not the defaults.
* Keep your test suite as the final check; skills reduce wrong guesses but do not prove the code works.
* The README includes before/after examples and a skill anatomy guide if you want to write your own.

Commands are copied from the project's README; check it for updates before you run them.
