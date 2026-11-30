# FSU Citation Network

Task 6 application scaffold: a Flask backend and a Vite frontend using D3.
The network API and visualization will be implemented in the next tutorial steps.

## Backend

From the project root:

```sh
python3 -m venv ~/.venvs/fsu-citation-network
~/.venvs/fsu-citation-network/bin/python -m pip install -r backend/requirements.txt
~/.venvs/fsu-citation-network/bin/python backend/app.py
```

Health endpoint: http://127.0.0.1:5000/api/health

## Frontend

In a second terminal:

```sh
cd frontend
npm install
npm run dev
```

Open http://127.0.0.1:3000.

The backend data is in `backend/data/paper_citation_links_within_fsu.csv`.
Large raw exports are excluded from Git.

## Paper hover text

Hover over a node to see its paper display name and OpenAlex URL. Titles are
served from `backend/data/paper_metadata.json`, so viewing the graph does not
require live OpenAlex requests. If a title is missing, the tooltip shows
"Paper title unavailable" followed by the URL.

After replacing the citation CSV, refresh the local titles from the project root:

```sh
python3 backend/fetch_paper_metadata.py
```

This script requests OpenAlex metadata in batches and saves progress locally.
