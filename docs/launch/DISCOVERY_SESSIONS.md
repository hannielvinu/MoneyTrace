# WhiteHats discovery sessions — facilitator guide (2 × 45 min)

Goal: learn which scams students actually face and what operators need, **before** launch. Record findings in
`docs/discovery/session-1.md` / `session-2.md` (templates ready) and turn each finding into a GitHub issue.
Never record victims' names, numbers or amounts — only patterns.

## Session 1 — "What actually happens to students" (club members as users)
| Time | Activity |
|---|---|
| 0-5 | Why: UPI scams on campus; MoneyTrace is a student help desk, **not** police/bank. |
| 5-20 | Round-robin: one scam each person or a friend faced in the last 6 months (type, channel, language, what they did first). Tally on a whiteboard: KYC / collect-request / OTP-screen-share / fake customer care / task-investment / loan app / digital arrest / other. |
| 20-30 | "First hour" walkthrough of 2 stories: where did they lose time? Did they know 1930 / cybercrime.gov.in? |
| 30-40 | Live demo: submit a report by text, voice (Hindi/Tamil) and screenshot on the portal. Ask: what confused you? |
| 40-45 | Language & channel: web form vs WhatsApp vs voice note; English / Hindi / Tamil / other? |

## Session 2 — "What operators need" (future operators)
| Time | Activity |
|---|---|
| 0-10 | Walk through Live Investigations → Case Workspace → Dashboard with a demo case. |
| 10-25 | Each pair reviews one demo case: is the severity justification convincing? Open 2 cited sources: do they say what the step says? Time it. |
| 25-35 | What is missing to resolve a case in < 5 minutes? (e.g. call scripts, bank helpline list, Tamil/Hindi templates) |
| 35-45 | Agree on rota, escalation (who to call for threats / sextortion / self-harm → 112), privacy rules (`docs/OPERATOR_GUIDE.md` §5). |

## Output checklist
- [ ] Scam-type tally and top 3 channels → compare with the eval set's fraud types (`backend/evaluation/rag_golden.jsonl`)
- [ ] Top 5 confusing moments in the portal → issues
- [ ] Operator wish-list → issues, ranked
- [ ] Language split → decide default UI language and which guidance languages to test first
