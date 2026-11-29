# Support Bot

Run the standalone API from this directory with Python 3.9 or later.

Set up the virtual environment once.

```bash
python3 -m venv venv
venv/bin/python -m pip install -r requirements.txt
```

Start the service with `./start.sh`.

Open the [Least Count Game Support Chat](http://127.0.0.1:8001/) to ask game questions, read the game overview, or follow the official download links.

## Publish the chat on GitHub Pages

1. Push this repository to GitHub and choose **Settings → Pages → Build and deployment → Source → GitHub Actions**.
2. Open **Actions → Deploy support chat to GitHub Pages → Run workflow** and select the default branch. Future pushes to the default `main` or `master` branch also publish the page.
3. Open the URL shown in the `github-pages` deployment. With the configured `origin`, the expected URL is `https://vinayvarma2412.github.io/least-count-rush-support-bot/`.

The Pages workflow builds `dist/index.html` from `chat.html` and the Markdown in `knowledge/`. The static chat handles common rules questions, platform-specific downloads, and support email links. Preview it locally with `python3 scripts/build_pages.py dist`, then `python3 -m http.server 8002 --directory dist`.

### Connect the optional live answer API

GitHub Pages serves the static page. To enable live model-backed answers, run the FastAPI service on a separate public HTTPS host. Set `OPENAI_API_KEY` in the API host's environment and set `SUPPORT_CHAT_ALLOWED_ORIGINS` to the site's browser origin, for example `https://vinayvarma2412.github.io` without the repository path. Separate multiple origins with commas. Apply rate limits at the API host for public model-backed requests.

In the GitHub repository, go to **Settings → Secrets and variables → Actions → Variables** and set `PAGES_SUPPORT_API_URL` to the API's public HTTPS base URL, for example `https://support-api.example.com`. Run the Pages workflow again. This URL is public. Keep API keys on the API host.

See [GitHub's Pages publishing guide](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) for repository and plan requirements.

## API and tests

Open [Swagger UI](http://127.0.0.1:8001/docs). Expand an endpoint, select **Try it out**, and press **Execute**.

- **GET /projects** lists the available knowledge folders.
- **POST /search** shows the selected file, heading, and passage. It returns `null` when no passage matches and works without a model key.
- **POST /answer** handles short messages like “Hi,” “Okay,” and “Thanks” without calling OpenAI. Game questions with a matching passage require `OPENAI_API_KEY` in this directory’s `.env` and return an answer with its source or a handoff. Questions with no match return a handoff without calling OpenAI.

Start with this request body for either POST endpoint.

```json
{
  "project_id": "least-count-rush",
  "question": "Do my points reset after each round?"
}
```

Try “Why are my points missing from last night’s match?” to check the model’s handoff behavior. Try `board-game-cafe` and “How long is a table reservation?” to check the second project.

To add or correct game knowledge, edit the Markdown files under `knowledge/`. The service reads these files on each request. Use `##` headings to break longer articles into searchable sections.

Install test dependencies with `venv/bin/python -m pip install -r requirements-dev.txt`, then run `venv/bin/python -m unittest discover -s tests -v` from this directory.
