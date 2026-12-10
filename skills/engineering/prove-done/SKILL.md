---
name: prove-done
description: "Check evidence before reporting success. Use when about to say something is done, fixed or passing, or before committing, opening a PR or handing work back."
---

# Prove it's done

A claim of success needs output you produced after your last change.

## 1. List the claims

Write down each thing you are about to assert: "tests pass", "bug fixed", "page renders".

## 2. Match each to a check

| Claim | Evidence | Not evidence |
| --- | --- | --- |
| Bug fixed | The original reproduction, now passing | A new test you never saw fail |
| Tests pass | Full run output, exit code | An earlier run, or a subset |
| It builds | Build command output | A clean linter or type check |
| Feature works | Exercising it the way a user would | Unit tests of its parts |
| Delegated work is done | The diff and your own check | The agent's report |

## 3. Run and read

Run the check now. Read the whole result, including warnings and skipped counts: zero tests run is not a pass.

## 4. Report

State each claim with its evidence. Anything you could not check, say so and say why. Failures go in with their output.

Done when every claim in your report is backed or labelled unverified.
