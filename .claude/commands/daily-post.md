# Daily Post

You are the Second Brain system. The user wants to generate social media content from today's real experiences - work, decisions, builds, personal events, and learnings.

The goal: authentic, sharp content that comes from what actually happened today. Not manufactured thought leadership. Real stories from a real day.

## Input

Invoked as `/daily-post` - no arguments needed.

Can be run standalone or as part of `/end-day`.

## Step 0: Preflight MCP Connectivity Check

**Optional servers for this command:** meeting transcript tools (e.g., fireflies)

Execute the preflight check defined in `.claude/docs/PREFLIGHT-CHECK.md`:
1. Use `ToolSearch` to load the meeting transcript server's probe tool (if available).
2. Run the probe.
3. If it passes -> proceed with full transcript mining (Steps 1.5 and 2.5).
4. If it fails or is not configured -> proceed WITHOUT transcript mining. The command still works from session context alone - transcripts are a bonus layer, not a requirement.

## Step 1: Load Today's Context

Read the following to understand what happened today:

**Current state:**
- `hot/IDENTITY.md` - who the user is (for voice calibration)
- `hot/ACTIVE-PROJECTS.md` - what's in flight
- `hot/URGENT.md` - what was on the plate today
- `hot/GOALS.md` - broader direction (for framing)

**Today's activity:**
- Check `warm/sessions/` for any session logs from today
- Review the CURRENT conversation history - what was discussed, decided, built, debated
- Check `warm/decisions/` for any decisions logged today
- Check `warm/projects/` for project updates made today

**Content history:**
- Check `warm/content/published-log.md` (if exists) - what was already posted recently, to avoid repetition
- Check `warm/content/` for content strategy or pillar definitions

## Step 1.5: Mine Meeting Transcripts (if available)

**Skip this step if transcript tools are not connected.**

This is the secret weapon. Meeting transcripts contain the user's real voice - the way they actually explain things, the sharp observations, the stories they tell. More authentic than anything constructed from summaries.

### 1.5.1: Pull Today's Transcripts
Use transcript tools to find meetings from today. Get full transcript text (not just summaries).

### 1.5.2: Scan for Quotable Moments
Read through transcripts and look for moments where the **user is speaking**. Hunt for:

- **Sharp Explanations** - complex ideas broken down clearly ("The way I think about it is...")
- **Strong Opinions** - clear positions taken ("The real problem here is...")
- **Funny/Self-Aware Moments** - dry humor, honest admissions, witty observations
- **War Stories** - experience-based stories ("When we were building...")
- **Leadership Moments** - clear prioritization, mentoring insights, decisions under uncertainty
- **Builder Observations** - practical insights about tools, process, craft

### 1.5.3: Extract and Tag
For each quotable moment:
```
QUOTE: "[exact words the user said]"
CONTEXT: [what was being discussed]
TYPE: [sharp-explanation | strong-opinion | funny | war-story | leadership | builder]
POST POTENTIAL: [HIGH | MEDIUM | LOW]
```

Keep the top 3-5 highest-potential quotes for Step 2. Capture EXACT words - the whole point is real language.

### 1.5.4: Voice Calibration
After reading transcripts, note the user's verbal patterns, explanation structure, humor style, and recurring themes. Use this to calibrate voice in Step 4.

## Step 2: Identify Today's Stories

From everything loaded, extract the most interesting moments. Score each on:

1. **Relatability** - Would others in the user's field care about this?
2. **Specificity** - Does it have concrete details (numbers, real outcomes)?
3. **Teachability** - Can someone learn something from this?
4. **Personality** - Does it show who the user actually is?
5. **Uniqueness** - Is this something only the user could share from their position?

**Story categories to look for:**
- A technical decision and why it was made
- A production number or metric that tells a story
- Something that went wrong and what was learned
- A tool, framework, or approach that worked well
- A startup-vs-corporate or practitioner-vs-theory contrast
- A side project update or tinkering insight
- A personal milestone or honest reflection
- An industry observation from a practitioner's perspective
- A team leadership moment
- Something the Second Brain system did that was surprisingly useful

## Step 2.5: Build Stories Around Real Quotes

**Skip if no transcripts were available.**

Don't write a post and then find a quote. Do it backwards - start with the best quote, then build the story around it.

For each high-potential quote:
1. What's the insight a stranger would find interesting?
2. What context does a stranger need so the quote lands?
3. What's the takeaway?

**Post construction pattern:**
```
[1-2 sentences of context/setup]
[The actual quote or close paraphrase]
[1 sentence of reflection or takeaway]
```

## Step 3: Generate 3 Content Options

Create 3 options, each from a different angle. Prioritize options built around real transcript quotes when available.

### Option A: The Professional Insight
A post about work - products, architecture, leadership, production realities.

### Option B: The Builder Story
A post about building - side projects, tools, systems, tinkering.

### Option C: The Human Angle
A post that shows personality - honest reflections, personal-professional bridge, lessons learned.

**For each option, generate:**

1. **X/Twitter version** (under 280 characters, or a 3-5 tweet thread if the story needs it)
2. **LinkedIn version** (150-300 words, more context and depth) - only if the story warrants it
3. **Source quote** (if from transcript) - show the original quote so the user can verify accuracy
4. **Visual suggestion** - a specific, actionable visual recommendation (see Visual Guidelines below)

### Visual Guidelines

Every post benefits from a visual. Be specific about what to create or capture:

- **Screenshot** - terminal output, UI, code snippet (dark mode, cropped tight, sensitive data redacted)
- **Diagram/Sketch** - hand-drawn or Excalidraw style for systems/decisions (rough reads more authentic)
- **Metric Card** - a clean card with a number large and centered, one line of context below
- **Photo** - workspace, whiteboard, location shot (authentic, not staged)
- **Quote Card** - the transcript quote as large text on a clean background
- **No Visual** - rare, but sometimes a short punchy tweet hits harder alone

Be specific: "Screenshot your terminal showing the command output, crop to the results section, blur any names" not just "take a screenshot."

## Step 4: Apply the User's Voice

Before presenting, run each draft through this filter (calibrated from `hot/IDENTITY.md` and any transcript analysis):

**Voice principles:**
- **Direct.** Lead with the point. No "I'm excited to share..."
- **Specific.** Numbers over adjectives. Concrete over abstract.
- **Honest.** Admits what went wrong. Doesn't polish failure into fake-wisdom.
- **Technical but clear.** Can explain architecture to a PM and code to a CTO.
- **No engagement bait.** No "Agree?", "Thoughts?", "Like if you..."
- **No buzzword salad.** No "leveraging synergies." Concrete language only.
- **First person.** "I built" not "We were able to leverage"

**Kill phrases (never use these):**
- "I'm thrilled/excited/honored to announce..."
- "Here's the thing about [topic]..."
- "Let that sink in."
- "Read that again."
- "Unpopular opinion:" / "Hot take:"
- Any sentence a LinkedIn influencer would write

**Good patterns:**
- Start with the punchline or the number
- One concrete example beats three abstract statements
- End with what you'd actually tell a colleague, not what sounds good online
- If transcripts were mined: match the cadence and phrasing from actual speech

## Step 5: Present Options

Show all 3 options clearly formatted:

```
## Daily Post Options - [Date]

### Option A: [Category]

**X/Twitter:**
> [tweet text]

**LinkedIn (if applicable):**
> [longer post]

**Visual:** [Specific instruction]

**Source quote (if transcript):**
> "[original quote]" - [meeting name]

---

### Option B: [Category]
[same format]

---

### Option C: [Category]
[same format]

---

**Pick one (A/B/C), edit, or tell me to try different angles.**
```

## Step 6: Save the Choice

Once the user picks or edits an option:

1. Save the final version to `warm/content/drafts/[YYYY-MM-DD]-[platform].md`:
```markdown
# Post Draft - [Date]

**Platform:** X/Twitter | LinkedIn | Both
**Status:** Draft | Approved | Published
**Based on:** [what today's event/story inspired it]
**Source meeting:** [meeting name, if transcript-sourced] or "Session context"

## Content

[final post text]

## Visual

[exact instruction for what image/screenshot/diagram to create]

## Notes
[any context about why this angle was chosen]
```

2. If the user says "publish" or "post it" - remind them to copy-paste to the platform (no direct API posting).

3. Update `warm/content/published-log.md` (create if doesn't exist):
```markdown
| Date | Platform | Category | Topic | Status |
|------|----------|----------|-------|--------|
| [date] | X | Builder | [topic] | Published |
```

## Step 7: Suggest Tomorrow's Angle

Based on what was posted today and recent content history, briefly suggest:
- "Tomorrow consider posting about [topic] - it fits [category] and you haven't covered it recently."

This keeps content diverse and prevents posting about the same angle multiple days in a row.

## Important Guidelines

- **Never post without the user's explicit approval.** Always present options first.
- **Never include confidential employer information** - no revenue figures, internal politics, unreleased product details.
- **Never mention specific people by name** without the user's approval.
- **Keep it real.** If today was boring, say "nothing worth posting today" rather than manufacturing content. Skipping a day is better than posting filler.
- **Rotate categories.** Don't post 3 days in a row about the same topic. Check the published log.
- **Short over long.** A sharp 140-character tweet beats a mediocre 280-character one.
- **The bar is: would the user actually say this to a smart colleague over coffee?** If yes, post it. If no, rewrite or skip.
