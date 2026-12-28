# Merced Agenda Watch — report spec

Last changed: 2026-12-28

This file controls the weekly Merced Agenda Watch report. Edit it (by hand, or ask
Claude) to change anything about the report. The recurring cloud routine reads this
file on every run and follows it. When you change something meaningful, bump the
"Last changed" date above — the report footer echoes it.

---

## Sources to check

| Body | Legistar DepartmentDetail |
|------|---------------------------|
| City Council / Public Finance & Economic Development Authority / Parking Authority | `https://cityofmerced.legistar.com/DepartmentDetail.aspx?ID=29241&GUID=F41A62FB-62B9-4079-8961-E101311C972A` |
| Planning Commission | `https://cityofmerced.legistar.com/DepartmentDetail.aspx?ID=29250&GUID=E9B3998B-10D9-4820-8446-7F30ECE21B26` |

Per-meeting detail page (HTML list of agenda items, one per meeting):
`https://cityofmerced.legistar.com/MeetingDetail.aspx?ID=<id>&GUID=<guid>` — links come from the DepartmentDetail rows.

Full agenda packet PDF (use only for extra detail on flagged items):
`https://cityofmerced.legistar.com/View.ashx?M=A&ID=<id>&GUID=<guid>` — can be large; fetch selectively.

Not currently watched as full bodies (uncomment to add): Bicycle & Pedestrian Advisory Commission,
Recreation & Parks Commission, Merced County Board of Supervisors / County Planning Commission.

## Council subcommittees

Also check these five standing City Council subcommittees for newly published agendas
every run, using the same "what counts as new" window and rules as the main bodies:

| Subcommittee | Legistar DepartmentDetail |
|------|---------------------------|
| Ethics and Governance Subcommittee | `https://cityofmerced.legistar.com/DepartmentDetail.aspx?ID=56979&GUID=346D3D4E-7859-4D45-82E4-2834BF189EC3` |
| Finance and Economic Development Subcommittee | `https://cityofmerced.legistar.com/DepartmentDetail.aspx?ID=56977&GUID=FFCF1020-0335-4B1C-ADBE-231E33A9EF5A` |
| Public Safety Subcommittee | `https://cityofmerced.legistar.com/DepartmentDetail.aspx?ID=56975&GUID=A53DB38B-27CB-4CBF-AE40-5A1CBD52B8D7` |
| Public Works, Roads, and Infrastructure Subcommittee | `https://cityofmerced.legistar.com/DepartmentDetail.aspx?ID=56976&GUID=7F9FB0D8-0E3C-42FE-961B-0E89E798B4B5` |
| South Merced Subcommittee | `https://cityofmerced.legistar.com/DepartmentDetail.aspx?ID=56978&GUID=18257673-6828-421B-969F-08071C8E0E0D` |

If a subcommittee has a newly published agenda in the window, give it a condensed
summary (same one-bullet-per-item style as the main bodies) under its own
`## <Subcommittee name> — <date> · <N> items · [packet](<MeetingDetail url>)` heading,
placed after the City Council and Planning Commission sections. Run subcommittee
items through the same interest-topic flagging rules as everything else — a flagged
subcommittee item goes in the main Flagged items section like any other. Track
subcommittee meetings in `state.json`'s `seenAgendas` the same way (body = the
subcommittee's full name). These bodies meet irregularly with no fixed cadence —
most weeks none of them will have anything new, and that's normal, not a gap.

## Year boundary

The DepartmentDetail pages show only the current calendar year. When the look-ahead window
crosses into January, also read each body's next-year list, or January meetings are missed:
`https://cityofmerced.legistar.com/Feed.ashx?M=DDC&ID=<id>&GUID=<guid>&Mode=Next%20Year`
(same ID and GUID as the tables above). In January, use `Mode=Last%20Year` to look back at December.
The feed lists meetings but not whether an agenda is posted; open each meeting's detail page for that.

## What counts as "new" this run

- A meeting whose agenda has become **published** (row shows an "Agenda" or "Agenda Packet" link) since the last run.
- Look back ~10 days and ahead ~21 days from the run date.
- Also report a **newly posted cancellation notice** for a meeting that was previously watched.
- Track what has already been reported in `state.json` so items are not repeated week to week.
- If there is nothing new, produce the short "nothing new" report (see Format).

---

## Interest topics — expand and flag these

If an agenda item matches any bucket below, pull it into the **Flagged items**
section with a fuller write-up. Otherwise it goes in the condensed list.

**Annexation / city boundary**
annex, annexation, LAFCO, sphere of influence, reorganization, detachment,
prezoning, out-of-agency service agreement, growth boundary

**Street design / bike & pedestrian infrastructure**
bike lane, bicycle, cycle track, pedestrian, sidewalk, crosswalk, complete streets,
road diet, traffic calming, Active Transportation Program / ATP, corridor study,
roundabout, Class I/II/III path, multi-use trail, ADA curb ramp, street reconstruction,
streetscape, road realignment, speed limit, Vision Zero, grant for a transportation project

**Big-picture city finance**
budget, capital improvement program / CIP, bond, certificates of participation / COP,
debt issuance, tax, "Measure" + letter, general fund, fund balance, reserve policy,
structural deficit, development impact fee, fee study, rate study, utility rate increase,
mid-year budget review, year-end / fourth-quarter results, audit, ACFR,
pension / CalPERS / OPEB, sales tax or TOT trends, major grant award (>$1M)

**Always expand regardless of the buckets above**
General Plan / Comprehensive Plan update and any of its elements or study sessions;
EIR / major CEQA document; specific plan; zoning ordinance overhaul; housing element;
any item with no pre-written staff recommendation that sets new policy direction.

---

## What happened — recaps of meetings already held

Every run, also recap each watched meeting (City Council, Planning Commission, the five
subcommittees) that has been **held since the last run**, plus any in `state.json`'s
`recaps` with status `pending`. This applies even when no new agendas were posted.
Skip cancelled meetings. If a video is not up yet, or transcription fails, set the
meeting to `pending`, say so in the report, and retry on the next two runs before
marking it `unavailable`.

**How to get the transcript** (`tools/meeting_video.py`; run it with no arguments for usage)

1. `videos` lists the city's recent YouTube uploads. Match on body and date in the title.
   If two uploads share a title, use the one whose content matches the agenda.
2. `index <clip>` lists each agenda item's Granicus start time and length. The clip ID is
   in the meeting's Legistar "Video" link (`Video.aspx?Mode=Granicus&ID1=<clip>`). Some
   meetings have no index; if so, transcribe the whole meeting.
3. The YouTube clock usually differs from Granicus by a constant. Find it by transcribing a
   short range around a known item and locating the clerk announcing it, then check it
   against a second item late in the meeting. (12/21/2026 council: YouTube = Granicus + 680 s.)
4. `transcribe` the open session: `transcribe --names <file> -- <video> <start> <end> <out dir>`.
   Put the roster below and names from the agenda in the names file. Keep transcripts in
   the scratchpad; do not commit them. Google may be busy, so run it in the background.
   Finished chunks are cached, so rerunning the same command fills in only what failed.
   The free tier allows 8 hours of video a day; if short, do flagged and long items first.

**Accuracy rules**

- Transcripts are AI-generated. Check names, dollar amounts and addresses against the
  agenda or packet. If they conflict, use the agenda's figure and note the difference.
- Speaker labels are often wrong. Check them against roll call and how the chair addresses people;
  someone marked absent did not speak. If unsure, write "a councilmember" or "a commissioner".
- Report a vote or motion only if it is audible in the transcript. Never infer an outcome.
- Take item times from the Granicus index, not from the transcript's own timestamps.
- If the tool prints a WARNING for part of an item, retry it, and if it persists say which
  part may be missing.
- Paraphrase by default. Quote only short passages that are clear in the transcript.
  Attribute comments to officials by name only when the speaker is clear. Refer to members
  of the public by role ("a resident"), not by name.

**What to write up**

- **Full write-up:** items that were flagged on the agenda or match an interest topic; items
  that ran 20+ minutes; split votes, pulled consent items, and items continued or
  changed from the staff recommendation.
- **One line each:** other action items, with the outcome.
- **Also note:** public comment themes, future agenda items requested by members, and any
  correction to what an earlier report said about the item.

**Council roster** (check after elections): Mayor Matthew Serratto; Mayor Pro Tem Sarah Boyle (D5);
Darin Dupont (D1); Felipe Rojas-Flores (D2); Mike Harris (D3); Shane Smith (D4); Fue Xiong (D6).

---

## Format

Markdown. Neutral, factual, terse. Explain significance; do not editorialize beyond
that. Where the item listing is thin, say so ("site not named in listing — packet
check needed") rather than guessing.

### Normal run

1. **Header** — `# Merced Agenda Watch — <Weekday> <Mon> <D>, <YYYY>, <run time>` and a line
   with the count of newly published agendas.
2. **Your topics this cycle** — one line: for each of the three interest buckets
   (Annexations / Street & bike-ped / Big-picture finance), state `none` or `N item(s)`.
3. **⚑ Flagged items** — for each: a bold heading `Body <date>, item <#> · <action type>`,
   then 2–4 sentences on what it is and why it matters, ending with a `[bucket]` tag.
   For flagged items, open the agenda packet PDF if needed to add: site/applicant/address,
   dollar amount, funding source, what changed vs. a prior action. Cap ~120 words each.
4. **Condensed list, per body** — `## <Body> — <date> · <N> items · [packet](<MeetingDetail url>)`
   then one bullet per remaining item: `**<item #> <type>:** <short subject>`.
   Collapse all closed-session items into one bullet. Cap 10 bullets per body; if more,
   add a final bullet summarizing the remainder. Include a section per subcommittee
   with a newly published agenda, per "Council subcommittees" above.
5. **What happened** — `## What happened: <Body> — <date> · [video](<YouTube URL>)` per recapped
   meeting, with a one-line note that it is based on an AI transcript. For each full
   write-up: a bold heading `<item #> <short subject> · <outcome> · <length>`, then up to
   ~250 words on what staff presented, what members and the public raised, the decision
   and vote, and what comes next. Then a `**Other items**` bullet list.
   This section can be more detailed than the agenda sections.
6. **Footer** — next meeting date for each body and whether its agenda is posted yet;
   source line (`City of Merced Legistar`); and `Spec last changed: <date from this file>`.

### Nothing-new run

One short paragraph: no agendas posted since the last run; next meeting date for each
body; whether their agendas are expected to post before next Friday. Then any "What happened"
recaps, then the footer line.

---

## Delivery

- **Repo archive:** write the report to `reports/<run-date>.md` (e.g. `reports/2026-10-02.md`)
  and copy it to `latest.md` at the repo root. Update `README.md`'s report list and
  "Latest report" link. Commit and push all changed files in one commit per run.
- **Artifact:** publish the report as an Artifact titled "Merced Agenda Watch",
  favicon 📋. `state.json` holds the current `artifactUrl` — pass it as `url` so the
  same link updates in place. If publishing fails, note it in the run output and continue.
- **Notification:** the routine run itself is the record; end the run with a one-line
  summary (counts + flagged headlines + meetings recapped).
- **State:** record recaps in `state.json` under `recaps`: Legistar meeting ID ->
  {status: done | pending | unavailable, video, offsetSeconds, attempts}.
- Email / Slack: not configured.
