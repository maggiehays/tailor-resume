# Inventory index
Raw material the agents may mine for facts. Add a row for every item; agents read these files but never edit them.
Mining an item means proposing facts from it for your approval (`add-source`); it does not approve anything by itself.

| Item | What it is | Covers (role, dates) | Confidential? | Mined? |
|---|---|---|---|---|
| `original-resume.<ext>` | The resume you started from (replace with the real file name) | all roles | no | no |

**Confidential?** Mark `no`, or `yes: <what must not reach a page, and which facts may use the rest>` for anything with customer or internal names/numbers. Agents will not put a name from a
confidential item on a page unless the matching fact in `facts/` says it's approved.

**Sources the agents can't open** (a Slack channel, a Drive folder, a private wiki): list them here as `external: <where>,
<what's in it>`. When a posting needs them, the agent will ask you to paste the relevant part into `inventory/`.
