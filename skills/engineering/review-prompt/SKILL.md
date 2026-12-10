---
name: review-prompt
description: "Review a prompt written for an LLM. Use when writing or debugging a system prompt, tool description, agent instructions or LLM-judge rubric, or when a model keeps ignoring or over-applying an instruction."
---

# Review a prompt

Read the prompt as the model will: with no access to your head, your codebase or yesterday's conversation.

## 1. Get the evidence

Ask for, or find, real inputs and outputs where it misbehaves. Without them, say that the review is predictive.

## 2. Check each of these

| Check | Failure it causes |
| --- | --- |
| Purpose and audience of the output are stated | Generic, middle-of-the-road answers |
| Every term and reference resolves from inside the prompt | Confident guessing |
| Rules that look arbitrary carry their reason | Literal compliance that misses edge cases |
| Instructions say what to do, not only what to avoid | The avoided thing appears |
| No two instructions conflict | Behaviour that flips between runs |
| Emphasis (capitals, "CRITICAL") is rare | Over-application of the shouted rule |
| Examples vary in the ways real inputs vary | Output that clones the example |
| Output format is shown where code parses it | Parse failures |
| The model has a sanctioned way to say "I can't" or "not found" | Fabrication |
| Untrusted input is delimited and labelled as data | Prompt injection |
| Long documents come before the question | Weaker use of the material |

## 3. Report

For each finding: quote the line, predict the behaviour it causes, give the replacement text. Order by impact. Skip checks that pass.

## 4. Verify

If you can run the prompt, run old and new on the same inputs, several times each, and compare. Otherwise label the rewrite untested.
