---
title: StudentFlow API
emoji: 🎓
colorFrom: indigo
colorTo: blue
sdk: docker
pinned: false
---

# StudentFlow FastAPI Backend

Permanent cloud backend for the StudentFlow Flutter app.

## Deploy Permanently for Free (Hugging Face Spaces — Recommended)

1. Go to [https://huggingface.co/new-space](https://huggingface.co/new-space).
2. Enter a Space name (e.g. `studentflow-api`), select **Docker** as the Space SDK, and click **Create Space**.
3. Upload all files from this `studentflow_backend` folder (including `Dockerfile`, `requirements.txt`, `app/`, and `artifacts/`) to the Space (via **Files → Add file → Upload files** or `git push`).
4. Wait ~2–3 minutes for the Docker build to finish. Your permanent URL will be:
   `https://<your-username>-studentflow-api.hf.space`
5. Test it in your browser: `https://<your-username>-studentflow-api.hf.space/health` should return `{"status":"ok"}`.

## Connect Your Flutter APK Permanently

In your Flutter project folder (`studentflow_flutter_app`), rebuild the APK with your live URL:

```powershell
flutter build apk --release --dart-define=API_BASE_URL=https://<your-username>-studentflow-api.hf.space
```

Install the new `build\app\outputs\flutter-apk\app-release.apk` on your phone—it will connect automatically every time you open the app.
