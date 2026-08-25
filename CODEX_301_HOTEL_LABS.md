# Codex 301 Practice Labs: Hotel Reservation Support App

This guide turns the hotel reservation app into a practical training environment for Codex 301 advanced workflow patterns.

The app is intentionally small: static hotel data is loaded into SQLite, users can search availability, and reservations are stored in the database. That makes it a good support app for practicing planning, safe investigation, sub-agents, sandboxing, review, automation, and repeatable workflows.

## Before You Start

### App You Will Use

The local app is:

```text
http://127.0.0.1:8765
```

The main files are:

```text
server.py
data/hotels.json
data/hotel_reservations.db
public/index.html
public/styles.css
public/app.js
```

### How To Run The App

From the `hotel-reservation-app` folder:

```bash
python3 server.py
```

Open:

```text
http://127.0.0.1:8765
```

### What The App Does

- Loads hotels and rooms from `data/hotels.json`.
- Creates a SQLite database at `data/hotel_reservations.db`.
- Lets users search hotels by city, dates, and number of guests.
- Lets users reserve an available room.
- Prevents reservations when a room is full for an overlapping date range.

### Learning Rule

For each exercise, do not jump directly into coding. Practice the Codex workflow:

1. State the goal.
2. Give app context.
3. Add constraints.
4. Define done-when.
5. Ask Codex to plan when the task is complex.
6. Let Codex implement only after the plan is clear.
7. Verify the result.
8. Ask Codex to review the work.

---

# Module 1: Strong Prompting For A Support Task

## Learning Goal

Learn how to give Codex a clear, bounded task using goal, context, constraints, and done-when.

## Scenario

A hotel support agent reports:

```text
Guests sometimes do not understand why no rooms are shown after searching.
```

You want Codex to improve the empty-state message without touching reservation logic.

## Exercise

Ask Codex to improve the empty search result message in the UI.

## Step-By-Step Operations

1. Open the app in the browser.
2. Search for:
   - City: `Paris`
   - Guests: `2`
   - Any valid future check-in and check-out dates.
3. Observe the empty-state message.
4. Ask Codex with this prompt:

```text
Goal:
Improve the empty search result message in the hotel reservation app.

Context:
The user can search hotels by city, dates, and guest count. If no hotel matches, the app currently shows a short empty-state message.

Constraints:
Only change the front-end empty-state text.
Do not change reservation logic, database schema, seed data, or API behavior.
Keep the tone helpful and concise.

Done when:
Searching for a city with no matches shows a clearer message that tells the user what to try next.
```

5. Let Codex inspect the relevant UI file.
6. Let Codex make the smallest change.
7. Refresh the browser.
8. Search for `Paris` again.
9. Confirm the message is clearer.

## Expected Outcome

The empty state should explain that no stays match the filters and suggest changing the city, dates, or guest count.

## What You Practiced

- Clear task framing.
- Small scope.
- UI-only change.
- Done-when criteria.

## Reflection Questions

- Did Codex stay within the requested files?
- Did the prompt prevent unnecessary backend changes?
- Was the result easy to verify manually?

---

# Module 2: Plan Mode Before Implementation

## Learning Goal

Learn when to ask Codex to plan before editing.

## Scenario

The app currently has one booking flow. You want to add a reservation history panel showing the latest bookings.

This touches backend data, API behavior, and UI layout. It is more complex than a text change, so you should plan first.

## Exercise

Ask Codex to create a plan for a reservation history feature before implementing it.

## Step-By-Step Operations

1. Open the app.
2. Create one reservation.
3. Think about where reservation history should appear.
4. Ask Codex:

```text
Plan first. Do not edit files yet.

Goal:
Add a reservation history panel to the hotel reservation app.

Context:
The backend already has a GET /api/reservations endpoint. The UI currently has hotel search results and a reservation form.

Constraints:
Keep the app simple.
Show only the latest reservations.
Do not add authentication.
Do not change the database schema unless truly needed.
Keep the page usable on mobile.

Done when:
The plan explains which files need changes, what data will be loaded, where the panel appears, and how we will verify it.
```

5. Read the plan.
6. Check whether it is too broad.
7. If needed, respond with:

```text
Narrow the plan. Keep the first version to a simple latest reservations list with hotel, room, guest, dates, and booking id.
```

8. Once the plan looks reasonable, ask:

```text
Implement the plan. Keep the changes scoped and verify the app still creates reservations.
```

9. Refresh the app.
10. Create a new reservation.
11. Confirm the reservation appears in the history panel.

## Expected Outcome

Codex should first produce a plan, then implement a simple reservation history view.

## What You Practiced

- Plan-first workflow.
- Reducing scope before implementation.
- Turning a fuzzy feature into concrete file changes.
- Verifying a multi-file change.

## Reflection Questions

- Did the plan identify the right existing API?
- Did Codex avoid unnecessary database changes?
- Did the final implementation match the plan?

---

# Module 3: Safe Read-Only Investigation

## Learning Goal

Learn how to ask Codex to investigate a bug without editing files.

## Scenario

A support agent says:

```text
The app allows guests to search for five people, but only some rooms fit five guests.
I want to understand how guest capacity is enforced.
```

Before changing anything, you want Codex to explain the real behavior.

## Exercise

Have Codex inspect the app in read-only mode and explain guest capacity logic.

## Step-By-Step Operations

1. In the browser, set Guests to `5`.
2. Search with no city filter.
3. Observe which rooms appear.
4. Ask Codex:

```text
Read-only investigation. Do not edit files.

Goal:
Explain how the hotel reservation app enforces guest capacity.

Context:
The user can select a guest count in the UI. Rooms have capacity values in the seed data and database.

Constraints:
Do not change code.
Trace the behavior from UI input to backend query to reservation creation.
Cite the relevant files and functions.

Done when:
I understand whether capacity is enforced during search, during booking, or both.
```

5. Review Codex's explanation.
6. Confirm it references:
   - the guest input in `public/app.js`
   - the room capacity filtering in `server.py`
   - the booking validation in `server.py`
7. Ask a follow-up:

```text
What test cases should I run manually to confirm this behavior?
```

8. Run the suggested browser tests.

## Expected Outcome

Codex should explain that guest capacity is checked during search and again during reservation creation.

## What You Practiced

- Investigation without edits.
- Tracing behavior across front-end, API, and database.
- Asking for manual verification cases.

## Reflection Questions

- Did Codex cite concrete files and functions?
- Did it distinguish search behavior from booking behavior?
- Did read-only mode reduce risk?

---

# Module 4: Sandboxing And Permission Thinking

## Learning Goal

Learn how to choose the right permission level for different support tasks.

## Scenario

You need to run three kinds of work:

1. Explain how the app works.
2. Change a UI label.
3. Start the local server and test booking.

Each task needs a different access level.

## Exercise

Classify each task before running it.

## Step-By-Step Operations

1. Create this table in your notes:

```text
Task | Needed access | Why
Explain booking logic | ? | ?
Change empty-state text | ? | ?
Run local server | ? | ?
```

2. Ask Codex:

```text
Help me classify these hotel app tasks by permission level.

Tasks:
1. Explain booking logic.
2. Change empty-state text.
3. Run the local server and test booking.

For each task, recommend read-only, workspace-write, or approval-required access. Explain why.
```

3. Compare Codex's answer with your own judgment.
4. Use these rules:
   - Read-only: explanation, review, investigation.
   - Workspace-write: scoped edits inside the project.
   - Approval-required: starting local servers, network access, writing outside the project, installing packages.
5. Practice by asking Codex to do a read-only task first.
6. Then ask Codex to do a small workspace-write task.
7. Notice when Codex asks for approval to start or test the server.

## Expected Outcome

You should understand why not every task needs broad access.

## What You Practiced

- Least-privilege thinking.
- Separating investigation from implementation.
- Recognizing when approval is appropriate.

## Reflection Questions

- Which tasks were safe to do without edits?
- Which tasks needed write access?
- Which tasks crossed the local runtime boundary?

---

# Module 5: Sub-Agent Workflow

## Learning Goal

Learn how to split a larger support task into parallel specialist reviews.

## Scenario

You want to improve confidence in the booking flow. Instead of asking one agent to review everything, you ask for separate perspectives:

- correctness
- user experience
- test coverage

## Exercise

Ask Codex to use sub-agents to review the reservation flow.

## Step-By-Step Operations

1. Make sure the app has at least one reservation.
2. Ask Codex:

```text
Use parallel subagents for a read-only review.

Goal:
Review the hotel reservation flow.

Spawn one subagent for each area:
1. Correctness: availability, overlapping dates, guest capacity, total price.
2. User experience: clarity of search, room selection, confirmation, error states.
3. Test gaps: what should be tested manually or with automation.

Constraints:
Read-only review only.
Do not edit files.
Wait for all subagents.

Done when:
Return a consolidated review with findings grouped by area, including file references where relevant.
```

3. Wait for Codex to summarize the sub-agent results.
4. Identify the top 1 or 2 real issues.
5. Ask:

```text
From these findings, recommend the smallest next improvement to implement first.
```

6. Decide whether to implement that improvement.

## Expected Outcome

You should receive a grouped review instead of one mixed response.

## What You Practiced

- Delegating independent analysis.
- Keeping the main thread clean.
- Using specialist perspectives.
- Waiting for consolidated output before acting.

## Reflection Questions

- Which sub-agent found the most useful issue?
- Were any findings duplicated?
- Was the final summary easier to act on than raw notes?

---

# Module 6: Reusable Instructions With AGENTS.md

## Learning Goal

Learn how to move repeated rules out of prompts and into durable project guidance.

## Scenario

You keep telling Codex the same rules:

- Keep changes scoped.
- Do not edit seed data unless asked.
- Verify booking after backend changes.
- Prefer read-only investigation before fixes.

These should become project instructions.

## Exercise

Draft an app-specific `AGENTS.md` section for the hotel app.

## Step-By-Step Operations

1. Ask Codex:

```text
Draft durable Codex guidance for the hotel reservation app.

Context:
This app is a small SQLite-backed hotel reservation support app.

Guidance should cover:
- app layout
- how to run it
- what files contain seed data, backend logic, and UI logic
- verification expectations
- constraints around database and seed data changes

Do not edit files yet. Show me the proposed AGENTS.md content first.
```

2. Review the proposed guidance.
3. Remove anything too vague.
4. Make sure it includes:
   - run command
   - database path
   - API endpoints
   - verification checklist
   - do-not-change rules
5. Ask Codex:

```text
Add this as an AGENTS.md file inside the hotel-reservation-app folder.
```

6. Start a new Codex task later and ask a small question about the app.
7. Confirm Codex uses the durable instructions automatically.

## Expected Outcome

The app folder should have reusable project guidance that improves future Codex work.

## What You Practiced

- Turning repeated prompt rules into durable context.
- Keeping instructions practical.
- Improving future task reliability.

## Reflection Questions

- Which rules are worth making durable?
- Which rules should stay in one-off prompts?
- Is the guidance short enough to stay useful?

---

# Module 7: Building A Skill From A Repeated Workflow

## Learning Goal

Learn when a repeated support process should become a Codex skill.

## Scenario

You want a repeatable workflow called:

```text
Hotel booking bug triage
```

It should guide Codex to inspect the booking issue, classify the type of bug, suggest verification steps, and only then recommend a fix.

## Exercise

Design a skill specification before creating it.

## Step-By-Step Operations

1. Ask Codex:

```text
Help me design a Codex skill for hotel booking bug triage.

The skill should be used when I say things like:
- triage this booking issue
- investigate reservation availability
- debug hotel search results

The skill should:
- start with read-only investigation
- identify whether the issue is UI, API, data, validation, or availability logic
- cite files and functions
- recommend manual verification steps
- ask before editing

Do not create files yet. First produce the SKILL.md draft.
```

2. Review the draft.
3. Make sure the skill has:
   - clear description
   - when to use it
   - workflow steps
   - output format
   - stop conditions
4. Ask Codex:

```text
Now create the skill locally for this project, but keep it scoped to hotel booking bug triage.
```

5. Test it with:

```text
Use the hotel booking bug triage skill to investigate why no rooms appear for five guests in San Diego.
```

## Expected Outcome

You should have a repeatable workflow for support triage.

## What You Practiced

- Recognizing repeated work.
- Designing a narrow skill.
- Creating a structured support workflow.

## Reflection Questions

- Is this workflow repeated enough to deserve a skill?
- Is the skill too broad?
- Does it prevent Codex from editing too early?

---

# Module 8: Codex Exec For Repeatable Automation

## Learning Goal

Learn how to use non-interactive Codex workflows for repeatable support tasks.

## Scenario

You want a quick support summary of the app structure that can be regenerated any time.

## Exercise

Use a non-interactive Codex-style prompt to produce a support summary.

## Step-By-Step Operations

1. Decide what you want the output to contain:
   - app purpose
   - main files
   - API endpoints
   - database tables
   - common support scenarios
2. Ask Codex:

```text
Create a codex exec prompt that summarizes this hotel reservation app for a support engineer.

The output should include:
- app purpose
- important files
- API endpoints
- database tables
- common support checks
- safe next actions

Do not run it yet. Show me the exact command and explain when to use it.
```

3. Review the proposed command.
4. If it is safe, run the command from the app folder.
5. Save or review the generated summary.
6. Ask Codex:

```text
How could this automation be changed to produce JSON instead of markdown?
```

## Expected Outcome

You should understand how a support summary can become repeatable automation.

## What You Practiced

- Turning a manual prompt into an automation prompt.
- Thinking about stable outputs.
- Preparing for CI or scheduled support workflows.

## Reflection Questions

- What parts of the output should stay human-readable?
- What parts should become machine-readable?
- Would this be useful on a schedule?

---

# Module 9: Code Review Pattern

## Learning Goal

Learn how to ask Codex to review changes like a careful teammate.

## Scenario

After adding a new feature, you want Codex to review the changed files for bugs, regressions, and missing tests.

## Exercise

Ask for a focused review instead of a general opinion.

## Step-By-Step Operations

1. Make or ask Codex to make a small feature change.
2. Before accepting it, ask:

```text
Review the current app changes.

Focus on:
- correctness bugs
- reservation logic regressions
- input validation gaps
- missing verification steps
- mobile layout risks

Do not focus on style-only comments unless they hide a real problem.
Lead with findings and cite files.
```

3. Read the findings.
4. If there are real issues, ask:

```text
Fix only the confirmed issues from the review. Keep unrelated code unchanged.
```

5. Verify the app again:
   - search hotels
   - choose a room
   - create reservation
   - confirm availability changes

## Expected Outcome

Codex should produce a review that prioritizes risks over taste.

## What You Practiced

- Review stance.
- Risk-first feedback.
- Fixing only confirmed issues.

## Reflection Questions

- Did the review find behavior risks?
- Did it avoid unnecessary style churn?
- Did you verify after fixes?

---

# Module 10: CI And Support Automation Design

## Learning Goal

Learn how to design a safe automation workflow before implementing CI.

## Scenario

Imagine this app is in a team repository. When tests fail, you want Codex to:

1. inspect the failure,
2. propose the smallest fix,
3. create a patch,
4. let a human review before merge.

## Exercise

Design the CI automation flow without implementing it yet.

## Step-By-Step Operations

1. Ask Codex:

```text
Design a safe CI automation workflow for this hotel reservation app.

Goal:
When CI fails, Codex should diagnose the failure and propose a patch, but a human must review before merge.

Constraints:
Do not give the fix job repository write permission.
Do not expose API keys to untrusted project commands.
Keep the generated patch separate from the PR-opening step.
Include human review before merge.

Done when:
I have a clear workflow diagram or ordered steps explaining jobs, permissions, artifacts, and review gates.
```

2. Review the proposed workflow.
3. Ask Codex:

```text
What could go wrong with this automation, and what guardrails should we add?
```

4. Add the guardrails to your design.
5. Only after the design is clear, ask for a sample workflow file.

## Expected Outcome

You should understand the architecture of safe Codex automation in CI.

## What You Practiced

- Designing before automating.
- Separating diagnosis, patch creation, and merge authority.
- Thinking about credentials and permissions.

## Reflection Questions

- Which job needs read-only access?
- Which job needs write access?
- Where should human review happen?
- What should happen if Codex produces no patch?

---

# Capstone: Build A Support Agent Workflow For Hotel Booking Issues

## Learning Goal

Combine the full Codex 301 learning path into one realistic support workflow.

## Scenario

A support teammate reports:

```text
A guest tried to book a room in New York for 2 guests from 2026-09-01 to 2026-09-04.
They saw availability, but booking failed or behaved unexpectedly.
Please investigate and propose the safest next action.
```

## Exercise

Run an end-to-end Codex support workflow.

## Step-By-Step Operations

1. Start with read-only investigation:

```text
Read-only investigation first.

Goal:
Investigate a reported New York booking issue for 2 guests from 2026-09-01 to 2026-09-04.

Context:
This is the hotel reservation app. It uses SQLite and has search plus reservation creation.

Constraints:
Do not edit files yet.
Trace UI, API, database, and availability behavior.
Cite relevant files and functions.

Done when:
You explain the most likely cause and recommend whether a code change is needed.
```

2. Ask for manual verification steps:

```text
Give me exact browser steps and API checks to reproduce or disprove the issue.
```

3. Run the steps.
4. If a code change is needed, ask Codex to plan:

```text
Plan the smallest safe fix. Do not edit yet.
```

5. Review the plan.
6. Ask Codex to implement:

```text
Implement the smallest safe fix and verify the booking flow.
```

7. Ask for review:

```text
Review the changes for correctness, reservation regressions, and missing tests.
```

8. Ask for a support summary:

```text
Write a concise support update explaining what was investigated, what was found, what changed, and how it was verified.
```

## Expected Outcome

You should complete a full support workflow:

- investigate
- reproduce
- plan
- fix
- verify
- review
- summarize

## What You Practiced

- Full Codex 301 support pattern.
- Safe workflow sequencing.
- Human-in-the-loop decision points.
- Turning technical work into a support-ready summary.

---

# Suggested Practice Schedule

## Day 1

- Module 1: Strong prompting
- Module 2: Plan mode
- Module 3: Read-only investigation

## Day 2

- Module 4: Permissions
- Module 5: Sub-agents
- Module 6: AGENTS.md

## Day 3

- Module 7: Skills
- Module 8: Codex exec
- Module 9: Code review

## Day 4

- Module 10: CI automation design
- Capstone support workflow

---

# Personal Scorecard

Use this after each exercise.

```text
Exercise:
Date:

Did I define a clear goal? yes/no
Did I provide context? yes/no
Did I state constraints? yes/no
Did I define done-when? yes/no
Did I use read-only investigation when appropriate? yes/no
Did I ask for a plan before broad changes? yes/no
Did I verify the result? yes/no
Did I ask for review? yes/no
Did I capture a reusable pattern? yes/no

What I learned:
What I would improve next time:
```

