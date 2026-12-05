# Deploy MoneyTrace to Cloud Run — laptop quickstart (~30 min)

Everything below runs on **your laptop** (the cloud sandbox has no Google login). Read each step before running it.

## 0. One-time tools
- Google Cloud CLI: https://cloud.google.com/sdk/docs/install → then `gcloud auth login`
- Neon CLI: `npm i -g neon@latest` → `neon login`
- Python 3.11+, and the repo on branch `claude/gifted-sagan-ls5pdr`

```bash
git clone https://github.com/hannielvinu/MoneyTrace && cd MoneyTrace && git checkout claude/gifted-sagan-ls5pdr
```

## 1. Neon connection strings (already provisioned: project `holy-bar-58757480`, branch `production`, Singapore)
```bash
neon init -y --org-id org-flat-mountain-63850279 --project-id holy-bar-58757480 --branch production --services postgres
```
This writes `.env.local` with `DATABASE_URL` (pooled) and `DATABASE_URL_UNPOOLED`. The corpus (49 docs / 1,106 chunks,
Gemini embeddings) is already loaded there.

## 2. Secrets file (never committed)
Create `backend/.env.cloud` with one `KEY=value` per line:
```
DATABASE_URL=<the pooled DATABASE_URL from .env.local>
GEMINI_API_KEY=<your AI Studio key>
JWT_SECRET=<output of: python -c "import secrets;print(secrets.token_urlsafe(48))">
SARVAM_API_KEY=<optional>
COGNEE_API_KEY=<optional>
N8N_WEBHOOK_URL=<optional>
```

## 3. Google Cloud (region next to the Neon database)
```bash
export PROJECT_ID=<your-project-id> REGION=asia-southeast1
gcloud config set project $PROJECT_ID
bash backend/scripts/deploy_cloudrun.sh check
bash backend/scripts/deploy_cloudrun.sh apis
bash backend/scripts/deploy_cloudrun.sh sa
bash backend/scripts/deploy_cloudrun.sh firestore
bash backend/scripts/deploy_cloudrun.sh secrets
bash backend/scripts/deploy_cloudrun.sh deploy
BILLING_ACCOUNT=<id from: gcloud billing accounts list> BUDGET_INR=500 bash backend/scripts/deploy_cloudrun.sh budget
```
`deploy` prints the service URL. Check https://cloud.google.com/run/pricing first: the service uses
`--no-cpu-throttling` (instance-based billing) with at most 1 instance.

## 4. Accounts (demo passwords never exist on the live service)
```bash
cd backend
DATABASE_URL="<pooled url>" python scripts/create_operator.py --email you@vitstudent.ac.in --name "Hanniel"
```
For the automated checks, deploy once with demo accounts that use private passwords, run the checks, then remove them:
```bash
gcloud run services update moneytrace --region $REGION \
  --update-env-vars SEED_DEMO_USERS=1,DEMO_VICTIM_PASSWORD=<private>,DEMO_OPERATOR_PASSWORD=<private>
export DEMO_VICTIM_PASSWORD=<private> DEMO_OPERATOR_PASSWORD=<private>
bash backend/scripts/deploy_cloudrun.sh verify                     # acceptance test against the live URL
python scripts/load_test.py --base-url <URL> --n 100 --concurrency 5   # resume numbers
gcloud run services update moneytrace --region $REGION --remove-env-vars SEED_DEMO_USERS,DEMO_VICTIM_PASSWORD,DEMO_OPERATOR_PASSWORD
```
(With the Gemini free tier, 100 load-test cases exceed the 500 requests/day/model quota: enable billing first or use `--n 24`.)

## 5. Cost per request (prices from the official page, not guessed)
```bash
PRICE_GEMINI_3_5_FLASH_LITE_IN=<from pricing page> PRICE_GEMINI_3_5_FLASH_LITE_OUT=<...> \
PRICES_CHECKED_ON=<date> USD_TO_INR=<RBI reference rate> USD_TO_INR_SOURCE="RBI reference rate <date>" \
DATABASE_URL="<pooled url>" python scripts/cost_from_calls.py results/load/<new LOAD_ dir>
python scripts/make_results.py    # regenerates RESULTS.md
```

## 6. Traces
Cloud console → Trace explorer → filter `service.name = moneytrace-api` → open a `POST /api/portal/reports` trace:
it shows coordinator → intake / investigation / guidance agents → tools. Paste its link into RESULTS.md §7.
