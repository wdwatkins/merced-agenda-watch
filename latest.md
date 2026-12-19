# Merced Agenda Watch — Friday Dec 18, 2026

No agenda data could be retrieved this run — see gap below.

## Your topics this cycle

Annexations: unknown (fetch failed) · Street & bike-ped: unknown (fetch failed) · Big-picture finance: unknown (fetch failed)

## Condensed list, per body

Not available this run. Every fetch to the City's Legistar site
(`cityofmerced.legistar.com`) returned HTTP 403 Forbidden this week, for both
the City Council/PFA/Parking Authority DepartmentDetail page and the Planning
Commission DepartmentDetail page, on both the initial attempt and a retry with
a more specific prompt. This is the **second consecutive run** blocked this
way — the prior run (2026-12-12) hit the identical HTTP 403 on the same two
URLs, after the 2026-12-05 run had fetched them successfully. That rules out
a one-off glitch; the site (or something between this routine and the site)
now appears to be blocking these requests consistently. The five
subcommittee pages were not attempted since the same blocking would apply.

As a result, this run cannot confirm whether any new agendas were published,
whether any previously-watched meeting was cancelled, or whether the known
unpublished meetings below have since posted. `state.json` is left unchanged
except for the run date, so the next run's "since last run" comparison still
starts from the 2026-12-05 baseline — nothing from this gap period will be
missed, but it may all land in one larger digest once fetches work again.

## Footer

- Known as of the last successful check (2026-12-05): next City Council meeting **12/21/2026** (agenda not yet posted then); Planning Commission meetings **12/9**, **12/16**, **12/23/2026** (none yet posted then — PC frequently cancels).
- Gap: all Legistar fetches this run returned HTTP 403 Forbidden, for the second run in a row (also blocked on 2026-12-12). No agenda content could be checked. Worth a look by the user — this may need a different fetch approach.
- Source: City of Merced Legistar (cityofmerced.legistar.com) — unreachable this run.
- Spec last changed: 2026-09-25.
