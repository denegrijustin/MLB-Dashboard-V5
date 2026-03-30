
# MLB Dashboard for Streamlit

This is the working multi-file version.

## Files in this folder
- `app.py` = the main Streamlit file
- `api/` = MLB and Statcast API calls
- `services/` = calculations and models
- `components/` = charts, tables, heat maps
- `models/` = constants
- `utils/` = formatting helpers
- `requirements.txt` = packages Streamlit installs

## What to upload to GitHub
Upload **the whole folder structure**, not just `app.py`.

Keep these folders and files exactly as they are:

```text
mlb_dashboard_working/
  app.py
  requirements.txt
  README.md
  api/
  components/
  models/
  services/
  utils/
```

## Super simple deployment steps

### 1. Create a GitHub repo
- Go to GitHub
- Click **New repository**
- Name it something like `mlb-dashboard`
- Click **Create repository**

### 2. Upload the files
- Open the new repo
- Click **Add file**
- Click **Upload files**
- Drag **everything from this folder** into GitHub
- Click **Commit changes**

### 3. Deploy to Streamlit Community Cloud
- Go to Streamlit Community Cloud
- Sign in with GitHub
- Click **Create app**
- Choose your repo
- Branch: `main`
- Main file path: `app.py`
- Click **Deploy**

## Important note
This app is built to keep loading even if the first MLB team lookup fails. It uses a fallback team list so startup is more reliable.

## Local test
```bash
pip install -r requirements.txt
streamlit run app.py
```
