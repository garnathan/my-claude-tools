---
name: github-status-check
description: "Use the moment anything GitHub-related behaves in a way you cannot explain - a push or a label that creates no workflow run, a job failing on \"could not read ... from the GitHub API\", a merge queue that will not move, checks stuck pending, gh CLI errors, a PR view that disagrees with what you just did. Check https://www.githubstatus.com/ BEFORE spending time diagnosing your own change, then correlate the incident's start time against your failure's timestamp before blaming it. Litmus - you are about to say 'that is odd' about GitHub, so run the check first; it costs five seconds."
---

# Check GitHub's status before diagnosing GitHub

Unexplained GitHub behaviour has two possible causes: your change, or the
platform. The platform is free to rule in or out and takes one command. Do it
first.

Not about API rate limits when fetching repo content — that is
`github-api-discipline`.

## The check

```bash
curl -sS --max-time 15 https://www.githubstatus.com/api/v2/summary.json \
| python3 -c "
import json,sys
d=json.load(sys.stdin)
print('overall:', d['status']['description'])
for c in d['components']:
    if c['status'] != 'operational' and not c.get('group'):
        print(f\"  {c['name']}: {c['status']}\")
for i in d.get('incidents', []):
    print(f\"  INCIDENT: {i['name']} [{i['status']}] since {i['created_at']}\")
    if i.get('incident_updates'):
        print('    latest:', i['incident_updates'][0]['body'][:200])
"
```

Use the JSON endpoint, not the HTML page: it is structured, it carries exact
component states, and it gives each incident's `created_at` — which is the field
that matters most, for the reason below.

## Reading the answer

**Which components are down tells you what to expect.** They fail
independently, and the combination explains otherwise baffling behaviour. The
one that catches people: *Actions* in a major outage while *API Requests*,
*Webhooks* and *Pull Requests* stay operational. Every `gh pr` command answers
normally, the PR page looks healthy, events land in the timeline — and no
workflow run is ever created. It reads exactly like a broken trigger condition
in your own workflow file.

**Correlate the timestamps, and do not stretch them.** An incident that started
at 15:11 does not explain a job that failed at 13:53. It is tempting to fold
every recent oddity into one cause once a real incident appears — resist it.
Say which symptoms the incident covers and which it does not, and leave the
rest unexplained rather than mis-attributed. "This one predates the incident
window, so I cannot pin it on this" is a better answer than a tidy story.

**An outage does not make your failure innocent.** A real test failure can land
in the same minute as an unrelated platform incident. The test that fails
*because of your change* still fails when you run it locally. Reproduce
locally before deciding a red check is somebody else's problem — the outage is
a hypothesis to test, not a verdict to reach for.

## What to do once it is confirmed

- **Stop polling hard.** Tight loops against a degraded service add load and
  tell you nothing. Back off to minutes, or stop and wait for recovery.
- **Do not react to spurious results.** Runs cancelled or failed mid-incident
  are not signal. Re-run them after recovery rather than chasing them.
- **Check for zombie runs before waiting on anything.** An incident can leave a
  run that no amount of patience will finish, and it does not look broken from
  the pull request. The tell is in the runs API, not the checks API: `status`
  still `queued`, `run_attempt` still 1, and an EMPTY jobs list. Such a run
  cannot be revived — `gh run rerun` updates its timestamp and produces no jobs,
  and `gh run cancel` refuses it as already completed, which is the API
  contradicting itself. Meanwhile `gh pr checks` reports a cheerful "pending"
  and the runners sit idle. The fix is to create NEW runs rather than resurrect
  the dead one: close and reopen the pull request, or push again. Look at
  `.../actions/runs?branch=...` and compare it against `gh pr checks` — when the
  two disagree, the runs API is the one telling the truth.
- **Do not start forcing things.** Closing and reopening a pull request,
  retriggering with labels, force-pushing to nudge a build — during an outage
  these produce more unexplained results, not fewer, and they leave noise on
  the record.
- **Say so plainly** in your next message, with the component, the status, and
  the start time, so the person reading knows the wait is external and how long
  it has been going.

## Why this is a skill

On 2026-08-26 an Actions major outage (database primary failover, 15:11 UTC)
produced a push that created no workflow runs. That symptom is identical to a
workflow trigger bug, and it followed a genuine test failure and two real
API-read failures earlier the same afternoon — so the natural reading was one
escalating problem with one pull request. It was three separate things, and
several minutes went into diagnosing the platform's share of it before anyone
thought to look at the status page. The check would have separated them
immediately.
