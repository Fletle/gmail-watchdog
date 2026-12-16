# Gmail Watchdog

Lightweight unread-email watchdog script for cron/scheduled notifications.

Tracks seen Gmail message IDs in a local `state.json` file and prints a formatted summary only when genuinely new unread messages arrive.

## Configuration

Set `HERMES_HOME` if your Google Workspace CLI helper lives outside `~/.hermes`:

```bash
HERMES_HOME=/path/to/hermes python gmail_watchdog.py
```

## License

[MIT](LICENSE)
