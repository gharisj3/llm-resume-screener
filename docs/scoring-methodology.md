# Scoring Methodology

The scoring engine estimates job-relevant technical fit from structured job and resume data. It is intentionally transparent and simple enough to audit.

## Default Weights

| Category | Weight |
| --- | ---: |
| Required skills match | 40% |
| Preferred skills match | 15% |
| Experience match | 20% |
| Domain relevance | 10% |
| Education alignment | 5% |
| Certifications | 5% |
| Project relevance | 5% |

## Skill Matching

Skills are normalized to lowercase job-relevant tokens. A skill counts as matched when the resume skill evidence contains the requested skill token. Required and preferred skills are scored separately because missing required skills should be more visible in review.

## Experience Evaluation

Experience is scored as a ratio of extracted resume years against the job description minimum. Meeting or exceeding the minimum receives full experience credit. The score does not infer seniority, compensation, age, or personal traits.

## Gap Detection

The scorer reports gaps for missing required skills, below-minimum experience, domain keywords not evidenced, education requirements not evidenced, and certifications not evidenced. Risk flags are limited to job-relevant technical concerns.

## Not A Hiring Decision

The score is not a hiring decision. It is a technical fit estimate intended to help a human reviewer inspect evidence more consistently. Users should review the original resume, the job description, and the extracted structured data before taking action.

## Customizing Weights

Weights live in `resume_screener/scorer.py` as the `WEIGHTS` dictionary. If you change the model, update `SCORING_VERSION`, tests, examples, and this document so reports remain auditable.
