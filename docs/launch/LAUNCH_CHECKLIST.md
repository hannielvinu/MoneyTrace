# Help-desk launch — go / no-go checklist

Tick every line before announcing. Anything unticked = no launch.

## Platform
- [ ] Cloud Run service live (`bash backend/scripts/deploy_cloudrun.sh verify` passes: health, login isolation, 12 milestones)
- [ ] `JWT_SECRET` set in Secret Manager (the service refuses to start otherwise); demo accounts **not** seeded
- [ ] Neon `production` branch has the corpus (49 docs / 1,106 chunks — `backend/results/neon/neon_corpus_sync.log`)
- [ ] Gemini: paid tier enabled **or** accepted free-tier limits (15 req/min, 500 req/day per model ≈ 25 cases/day)
- [ ] Budget alert set (`deploy_cloudrun.sh budget`), Cloud Run max-instances 1
- [ ] Retention: daily `python backend/scripts/purge_old_reports.py` scheduled (Cloud Scheduler → Cloud Run job, or a weekly manual run)
- [ ] One test report per language (en / hi / ta / kn) end to end on the live URL; guidance cites sources

## People
- [ ] Discovery sessions 1 & 2 done, notes in `docs/discovery/`, issues opened
- [ ] Operator accounts created (`backend/scripts/create_operator.py --csv operators.csv`), passwords shared privately
- [ ] Every operator read `docs/OPERATOR_GUIDE.md` and did the training in `OPERATOR_TRAINING.md`
- [ ] Rota for the first 2 weeks; one lead per shift; escalation contact for threats / self-harm (112)
- [ ] Faculty / club coordinator informed that this is an independent student project (no official endorsement implied)

## Communication
- [ ] Announcement approved by the club (`ANNOUNCEMENT.md`) — always with 1930 + cybercrime.gov.in first
- [ ] Feedback form link ready (what helped / what didn't — no personal data)

## After launch (weekly)
- [ ] `python backend/scripts/usage_summary.py --days 7` → share counts (no personal data) with the club
- [ ] Review 5 random cases' guidance against their sources; open issues for any wrong step
