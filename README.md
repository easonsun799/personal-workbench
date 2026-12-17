# Personal Workbench

GitHub Pages: https://easonsun799.github.io/personal-workbench/

## Features

- Status Kanban, Eisenhower quadrant view, and list view.
- Work / Personal / Growth workspaces, priority filters, MIT marker, WIP limit, Pomodoro, and daily / weekly / annual reviews.
- JSON export/import for offline backup.
- Daily AI Digest reader with latest issue, original Markdown formatting, read/unread and favorite state.
- Optional private GitHub repository sync for tasks and settings.

## Daily AI Digest integration

The news drawer reads only the latest digest produced by the existing private repository `easonsun799/daily-ai-digest`.

- The original repository remains responsible for Gemini generation, Bark delivery, and historical `history/YYYY-MM-DD.txt` archive.
- Only the latest issue is mirrored to `personal-workbench-data/daily-ai-digest/latest.json`.
- Historical digest files remain only in the original `daily-ai-digest` repository; they are not duplicated in the workbench data repository.
- No separate RSS aggregator, Google News feed, Gist feed, or manual news-entry system is used.

## Private task sync

1. Create a dedicated **Private** repository, e.g. `personal-workbench-data`.
2. Create a Fine-grained Personal Access Token limited to that repository.
3. Grant **Contents: Read and write**. Metadata read is used to check the repository.
4. In the workbench open **GitHub Sync**, enter owner/repository/branch/path and the token.
5. Repeat on each device. The token is saved in that device's browser local storage, not in this public website or JSON export.
6. Updates are pushed after local edits and other devices poll about every 60 seconds. This is periodic GitHub API sync, not database-native real-time sync.

Keep the data repository private. Revoke the token if a device is lost or you suspect it was exposed.

## Automatic digest sync

The `daily-ai-digest` Actions workflow can copy the latest issue to the private workbench data repository. It uses a separate Fine-grained Personal Access Token stored as the `WORKBENCH_DATA_TOKEN` Actions secret in `daily-ai-digest`.

That token should be limited to `personal-workbench-data` with **Contents: Read and write**. The source repository continues to keep the full history; the workbench repository stores only one latest digest JSON file.

## Data handling

- Personal tasks, reviews, focus sessions and settings are stored in the private data repository after sync is configured.
- Export JSON before browser cleanup or device migration.
- Browser-side API tokens are stored in local storage and are not included in data exports.
