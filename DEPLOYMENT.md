# Deploying APEX to Railway

The quickest way to share a link with your client is to deploy the full stack (Frontend + Backend + DB + Redis) to [Railway](https://railway.app).

## Prerequisites

1. A GitHub account.
2. A Railway account (log in with GitHub).

## Step 1: Push Code to GitHub

Since this is a new repository, you need to push it to your GitHub account first.

1. Create a new **empty** repository on GitHub (e.g., named `apex-app`).
2. Run the following commands in your terminal (Active Workspace):

```powershell
git remote add origin https://github.com/DINGZTRADER/apex.git
git branch -M main
git push -u origin main
```

*(Replace `YOUR_USERNAME` with your actual GitHub username)*

## Step 2: Deploy on Railway

1. Go to your [Railway Dashboard](https://railway.app/dashboard).
2. Click **"New Project"** > **"Deploy from GitHub repo"**.
3. Select the `apex-app` repository you just created.
4. **Important**: Railway will detect the `docker-compose.yml` file and automatically ask if you want to deploy using it.
   - **Confirm** that you want to deploy based on the Docker Compose file.
5. Railway will spin up:
   - Postgres
   - Redis
   - Backend
   - Frontend
   - Nginx (Optional, Railway might expose services directly too, but `docker-compose` ensures they talk to each other).

## Step 3: Configuration (Environment Variables)

Once the project is created, go to the **Variables** tab for the backend service in Railway and ensure the `SECRET_KEY` is set.

- Postgres and Redis variables usually get auto-configured by Railway's service linking, but since we are using a specific `docker-compose` setup with internal networking, Railway's Docker Compose support should handle the internal DNS (`postgres`, `redis`).

## Step 4: Access the Link

Railway will generate a public domain for your frontend service (e.g., `frontend-production-xxxx.up.railway.app` or similar).

- Open that link to test.
- Share that link with your client.
