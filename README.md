# Personal Workbench

GitHub Pages: https://easonsun799.github.io/personal-workbench/

## Features

- Status Kanban, dedicated 2×2 Eisenhower quadrant view, and list view.
- Drag tasks between status columns and between P0/P1/P2/P3 quadrants.
- Work / Personal / Growth workspaces, MIT marker, priority filters, WIP limit, Pomodoro, daily / weekly / annual reports.
- JSON export/import for offline backup.
- Screenshot-inspired news drawer: external JSON feed, GitHub Gist reader, manual items, read/unread and favorites.
- Optional private GitHub repository sync for personal task data (no Supabase runtime dependency).

## GitHub-only private task sync

1. Create a dedicated **Private** repository, e.g. `personal-workbench-data`.
2. Create a Fine-grained Personal Access Token limited to that one repository.
3. Grant **Contents: Read and write**. Metadata read is used to check the repository.
4. In the workbench open **GitHub Sync**, enter owner/repository/branch/path and the token.
5. Repeat on each device. The token is saved in that device's browser local storage, not in this public website or JSON export.
6. Updates are pushed after local edits and other devices poll about every 60 seconds. This is periodic GitHub API sync, not database-native real-time sync.

Keep the data repository private. Revoke the token if a device is lost or you suspect it was exposed.

## News feed and mobile push

- The **External JSON URL** accepts an array, or an object containing `items`, `news`, or `articles`. The host must allow browser CORS requests.
- The **Gist ID** reader looks for a file named `flowboard-news.json`.
- The copied phone script is a JavaScript example for Scriptable / JSBox-style environments. Replace `YOUR_GITHUB_TOKEN` and replace the sample `newsItems` array with the output from your digest job.
- A GitHub Gist is suitable for public news only. A Secret Gist is not private; anyone who obtains its URL can view it. Never store private tasks, passwords, or sensitive data in a Gist.

## Data handling

- The task data stays local until you configure the private-repository sync.
- Export JSON before browser cleanup or device migration.
- API tokens are stored separately in browser local storage and are not included in data exports.
