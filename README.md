# Support Chat

Support Chat is a reusable AI assistant for answering questions from project-specific knowledge files. Point it at one or more knowledge folders and choose a project in the browser or API. It retrieves relevant content with typo-tolerant search, uses OpenAI to write a grounded answer with a source reference, and returns a handoff when the question needs human support.

## Run locally

Use Python 3.9 or later.

```bash
python3 -m venv venv
venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
./start.sh
```

Set `OPENAI_API_KEY` in `.env` or in the server environment for model-backed answers. `OPENAI_MODEL` is optional. Retrieval previews, greetings, and questions with no matching content work without a key.

Open the [Least Count Rush support chat](http://127.0.0.1:8001/), choose a project in the [project selector](http://127.0.0.1:8001/index.html), or explore the [API docs](http://127.0.0.1:8001/docs). For a quick example, choose `board-game-cafe` in the project selector and ask “How long is a table reservation?”

## Add your own knowledge

Create a folder for each project. The folder's name becomes its `project_id`. Put Markdown articles in its `knowledge` folder and use `##` headings to break longer articles into searchable sections.

```text
projects/
└── customer-support/
    └── knowledge/
        ├── getting-started.md
        └── returns.md
```

Start the server with the path to the project collection. The browser picker and API will use those project folders.

```bash
SUPPORT_CHAT_PROJECTS_DIR=/path/to/projects ./start.sh
```

Project folders are discovered at startup. You can edit articles in a registered project without restarting. To try retrieval directly with a single knowledge folder, run:

```bash
venv/bin/python search_knowledge.py "How do I return an item?" --knowledge /path/to/projects/customer-support/knowledge
```

## API

- `GET /projects` lists the project IDs.
- `POST /search` returns the best matching section or `null`, without calling OpenAI.
- `POST /answer` returns an answer with its source file and section, a short conversational reply, or a handoff decision. The caller handles any follow-up with human support.

Both POST endpoints accept the same JSON body.

```json
{
  "project_id": "board-game-cafe",
  "question": "How long is a table reservation?"
}
```

Send `project_id` explicitly in integrations. A custom collection with one project can omit it. For compatibility, requests that omit it with the bundled examples use the Least Count Rush knowledge base.

## Example projects

- [Board Game Café](examples/board-game-cafe/knowledge) answers questions about reservations and late arrivals.
- [Least Count Rush](examples/least-count-rush/knowledge) answers questions about a card game's rules and scoring. The [demo chat](http://127.0.0.1:8001/chat.html) also links to its app listings. The game demo is available when the bundled example projects are loaded.

### Publish the game demo on GitHub Pages

The included workflow builds the static demo from `chat.html` and its example knowledge files. It publishes the demo's game guide, download links, and common questions. Knowledge from a custom project collection stays on the API server.

1. In GitHub, open **Settings → Pages → Build and deployment → Source** and select **GitHub Actions**.
2. Open **Actions → Deploy support chat to GitHub Pages**, select **Run workflow**, and choose the default branch. Future pushes to the default `main` or `master` branch also trigger deployment.
3. Open the URL in the `github-pages` deployment when it succeeds.

To preview the static demo locally:

```bash
venv/bin/python scripts/build_pages.py dist
venv/bin/python -m http.server 8002 --directory dist
```

To add live answers, run the FastAPI service on a separate public HTTPS host. Give the API host its own `OPENAI_API_KEY` and set `SUPPORT_CHAT_ALLOWED_ORIGINS` to the Pages origin, such as `https://your-account.github.io` without a repository path. Separate multiple origins with commas. Set the repository's Actions variable `PAGES_SUPPORT_API_URL` to the public API base URL, then rerun the workflow. Keep the key on the API host and apply rate limits there for public model-backed requests.

See the [GitHub Pages publishing guide](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) for setup details.

## Deploy on Fly.io

From the repository root, run `fly deploy` to build from the included Dockerfile and deploy to the app in `fly.toml`. To target a different Fly app, update the `app` setting. The image starts Uvicorn on port 8000 and serves both the chat page and API. To replace a failing generated image, deploy from this checkout without passing the old image tag.

Set `OPENAI_API_KEY` in the Fly app's [secrets](https://docs.fly.io/apps/secrets) for model-backed answers. The `/projects` health check works without a model key.

## Run tests

```bash
venv/bin/python -m pip install -r requirements-dev.txt
venv/bin/python -m unittest discover -s tests -v
```
