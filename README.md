# News Topic Classification – ML Dashboard

An interactive dashboard around a TF-IDF + Logistic Regression news classifier. The original Python project (`src/`, `models/`, `data/`, `main.py`) is unchanged; a React dashboard and Vercel-compatible Python API were added around it.

**Dashboard pages:** Overview · Classify news · Live news (GNews) · Model performance · Dataset explorer · About project.
Every number shown (counts, accuracy, precision, recall, F1, confusion matrix) is computed by the existing Python code from the real dataset, model and held-out test set.

## Structure

```
src/            Original ML code (preprocessing, training, evaluation, prediction, GNews client)  [unchanged]
models/         Trained model + held-out test set (.joblib)                                        [unchanged]
data/           news_training_data.xlsx                                                            [unchanged]
main.py         Original terminal menu (still works: python main.py)                               [unchanged]
backend/        Service layer that calls src/* and returns JSON
api/            Vercel Python serverless functions: overview, classify, news, performance, dataset
dev_server.py   Local-only API server (same code as the functions)
web/            React + Vite frontend
vercel.json     Build, function and SPA-rewrite configuration
```

## Run locally

Requires Python 3.10+ and Node 18+.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
npm install
```

Optional, for the Live news page: copy `.env.example` to `.env` and set `NEWS_API_KEY` (free key from https://gnews.io/).

Start two terminals:

```bash
python dev_server.py     # API on http://127.0.0.1:8000
npm run dev              # dashboard on http://localhost:5173 (proxies /api to the API)
```

Production build check: `npm run build`.
Alternative: `npx vercel dev` runs the real serverless functions and the frontend together.

## Deploy on Vercel

1. Create a GitHub repository and push this folder. `.env` is git-ignored; never commit your key.
   `models/*.joblib` **must** be committed (Vercel cannot train the model).
2. On https://vercel.com choose **Add New → Project** and import the repository.
3. Leave the detected settings (Framework: Vite, build `npm run build`, output `dist`); `vercel.json` already sets them.
4. Under **Environment Variables** add `NEWS_API_KEY` with your GNews key (Production, Preview and Development).
5. Click **Deploy**. Your live URL is shown when the build finishes. Without the key, the app still works and the Live news page shows a configuration message.

To change the key later, update it in Project Settings → Environment Variables and redeploy.

## Deployment notes

- Vercel does not run a continuous Python server, so each endpoint in `api/` is a serverless function that loads the saved model on first request and reuses it while warm. The frontend only calls relative `/api/...` URLs.
- Python dependencies (pandas, scikit-learn, scipy, numpy) are about 240 MB unpacked. Vercel's Python function limit is 500 MB, so the full existing stack is kept. `scikit-learn` is pinned to `1.9.1`, the version the saved model was trained with.
- If you retrain (`python main.py` → option 1), commit the new `models/*.joblib` files and redeploy.
- The GNews key is read only by the backend (`src/news_api.py`) from the environment.

## Known limitations

- The training data is synthetic, so the reported accuracy applies to similar text; real news will usually score lower (see the About page).
- GNews free plans have daily request limits; the dashboard shows a clear message when the limit is reached.
- `.env` in your original ZIP contained a real API key, which is not included here. Consider rotating that key if the original ZIP was ever shared.
