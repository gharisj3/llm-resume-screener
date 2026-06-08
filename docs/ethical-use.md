# Ethical Use

This tool is a human-assistive screening aid. It should not be used as the sole basis for hiring decisions, automated rejection, or final candidate ranking.

## Human In The Loop

A qualified reviewer should inspect the original resume, job description, extracted structured data, and final report. The tool can summarize job-relevant evidence, but it cannot determine fairness, context, or candidate potential on its own.

## Protected Attributes

Do not score, infer, collect, or act on protected attributes such as age, gender, religion, ethnicity, nationality, marital status, disability, political views, or health status. If such information appears in source text, it should not be used for scoring.

## Fairness Review

Before using the tool in a real workflow, validate that scoring criteria are directly related to the role. Remove criteria that are vague, unnecessary, or likely to create unfair barriers.

## Job Relevance

Only job-relevant technical evidence should influence scores. Avoid personality judgments, culture-fit assumptions, employment-gap speculation, or other non-technical inferences.

## Auditability

Keep scoring weights, prompt behavior, and report outputs reviewable. If weights or extraction prompts change, update the scoring version and documentation.

## Limitations

LLM extraction can be incomplete or incorrect. PDF text extraction can miss content in scanned or poorly encoded documents. Human review is required to catch these errors.

Automated rejection is discouraged because extraction errors, vague job descriptions, and incomplete resumes can create misleading scores.
