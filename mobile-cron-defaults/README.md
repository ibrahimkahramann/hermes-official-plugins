# Mobile cron defaults

This community plugin adds mobile push delivery to new scheduled tasks requested in a Hermes Mobile chat. It uses the `pre_tool_call` hook on `cronjob_manage`. Tested with Hermes 1.0.6.

## Setup

Pair the official Hermes Mobile connector and confirm its test notification reaches your device. Copy this directory to `~/.hermes/plugins/mobile-cron-defaults`, run `hermes plugins enable mobile-cron-defaults`, then reload the gateway if prompted.

## Routing

| Requested destination | Saved destination |
| --- | --- |
| Omitted or `origin` | Current chat plus `push:device` |
| A specific `local:local-…` chat | That chat plus `push:device` |
| Bare `local` | Save only |
| Other channels or multiple destinations | Unchanged |

Push notifications can include task previews on paired devices. Silent runs stay silent. The plugin leaves existing jobs, manual scheduler edits and non-mobile requests alone. The app's **Send to** picker can replace the combined route when editing a job.

To stop adding push to future tasks, run `hermes plugins disable mobile-cron-defaults`. Previously saved routes remain in place.

Run `python -m unittest discover -s tests` from this directory to check routing.
