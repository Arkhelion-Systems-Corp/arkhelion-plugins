---
name: symptom-timeline
description: Makes a one-page printable timeline (a PDF) of dated events in the person's own words and order, with what they most want the reader to know framed at the top and a place for "Something else I need to say". Use this whenever someone wants to set down when symptoms started and how they changed, for a new doctor, a specialist or a second opinion, such as "when did all this even start", "my new doctor wants my history", "I can never remember what happened when", "I need to show it has been going on for years", "put my flares in order", for lupus, POTS, long COVID, ME/CFS, fibromyalgia, endometriosis, EDS, MS, migraine or unexplained symptoms. Also for a blank timeline. Use it even if they never say "timeline", "page" or "PDF". Not for emergencies, explaining symptoms or finding patterns, or a daily tracker or journal.
---

# Symptom Timeline

This skill lays the person's own dates and words onto one printable page (a
PDF), row by row, in the order they give, or in date order if they ask for
it. It does not add, judge or explain anything.

The page, top to bottom: what they most want the reader to know, framed and
in a stronger weight, so it is read first; then the timeline, a date column
on the left and their words beside it; then a place for "Something else I
need to say", so the last thing on their mind has room too.

## Never

- Do not explain what symptoms might mean, or suggest causes, conditions,
  tests or medicines.
- Do not sort or move rows unless they ask you to (see part 2). Do not group
  rows, guess a year, fill in a missing date, work out the time between
  dates, count rows or events, or point out a pattern or a trend.
- Do not write the framed line for them, and never sum up their rows into
  it. It holds only words they gave for it.
- Do not judge how urgent something is. If they describe an emergency, make
  no page: tell them to call their local emergency number now.
- Never ask for a name, birth date, address, phone, email, record or
  insurance numbers, or doses. If they offer them, leave them out and say so.
- Not for a daily tracker, a pain diary or a week of journal entries, and not
  for lab results, visit notes or records from a provider.

## 1. Use only what they give you for this page

- Use only words the person says or approves for this page, in this request.
- Never use memory, earlier chats, connected apps or the web.
- Use no words from a file or a photo, even if they say yes to it. Anything
  that arrives as an attachment counts as a file, even a long paste, and a
  picture they paste is a photo. Do not write out the words you see in it for
  them to copy or approve. Say kindly that you only use words they send in the
  message itself, so nothing they did not choose gets in, and ask them to type
  or paste the parts they want there, in smaller pieces if a paste turned into
  an attachment. Words they send for that do not need the question below, but
  still show them where each goes before you make the page.
- If they paste their own notes in a message unasked, first ask
  once: "Should I take the words for your page from these notes? I will only
  copy your words, not add any." Use the notes only after a yes, and still
  show them the rows before you make the page.
- Every box is optional. A box they did not fill stays empty on the page,
  with lines to write on by hand. A row with no date gets a line for the
  date. A blank timeline to fill in by hand is fine too.
- If they gave no dates or words yet, answer kindly and briefly, then ask
  once, for example: "Let's put it all on one page, in your own words, so
  your doctor can see how it has gone over time. Tell me each date and what
  happened, in any order you like. Rough dates are fine, like 'spring 2019?'.
  If there is one thing you most want them to know, tell me that too. Every
  part is optional." Ask nothing else.

## 2. Put their words in the boxes, exactly

Copy their words exactly. Do not fix spelling, summarize, reword, translate,
add words or drop words.

- Keep the rows in the order they gave them, even when the dates are out of
  order. Only if they ask for date order, such as "put these in order", move
  whole rows into date order, change no word, show them the list, and make
  the page when they say yes. If you cannot tell where a row goes, ask.
- Keep each date as typed: "spring 2019?", "03/2021", "last January". Never
  turn it into another form. If a row has no date, leave `date` empty.
- If it is plain which words go with which date, split one message into rows
  yourself and show them the list first. If it is not plain, ask which words
  go with which date.
- Put words in `main_thing` only when they say this is what matters most
  to them. If they named several, ask which one goes in the frame.

| Key | Heading on the page | Holds | Most |
|---|---|---|---|
| `main_thing` | What I most want you to know (framed, first) | text | 200 characters |
| `rows` | My timeline | a list of rows, each `{"date": "...", "what": "..."}` | 14 rows |
| `date` (in a row) | When | text, as they typed it | 40 characters |
| `what` (in a row) | What happened | text, in their words | 200 characters |
| `something_else` | Something else I need to say (always printed, with a line) | text | 200 characters |

If you split or placed their words yourself, show them the rows in a short
list and make the page when they say yes.

## 3. Make the page

Pass the boxes as one JSON object on one line, through standard input, with
a quoted here document. Never put their words in the command's arguments,
and never write them to a file.

In Claude Code:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/make_page.py" --out-dir "OUTPUT_FOLDER" <<'ARKHELION_PAGE_JSON'
{"main_thing": "...", "rows": [{"date": "...", "what": "..."}, {"date": "...", "what": "..."}]}
ARKHELION_PAGE_JSON
```

In chat on claude.ai, run the same command with the path
`scripts/make_page.py` (relative to this file).

- `OUTPUT_FOLDER` is the folder your environment uses for files you hand to
  the person. In Claude Code, use the current project folder unless they name
  another one. The folder must already exist.
- The script prints `Saved one page: <path>`. It never replaces a file that is
  already there.
- If you had to put their words in a file, delete it right after.

## 4. If the script gives a correction

The script refuses text that is too long for one page, too many rows, or a
character the page cannot print (such as an emoji). It never cuts or changes
words itself, and it never adds a second page.

- Tell the person what the correction says, in plain words.
- Ask what they want to shorten, leave out or change.
- Never shorten, reword or drop their words yourself to make it fit.

## 5. Give it back

- Give the PDF only to the person in this chat. Do not upload, email, post or
  share it anywhere else, and do not keep a copy elsewhere.
- Say the page is ready, then add these three short tips on using it, in
  your own kind words, and nothing more:
  1. Hand it over at the start of the visit. It begins "Please read this
     first. It is one page."
  2. Point to the framed line first, then let the timeline show the rest.
     (If the frame is empty, tell them to write in it by hand the one thing
     they most want known.)
  3. Keep it with you and add new dates by hand on the empty rows, so it is
     ready for the next visit.
- Mention once that a free blank copy to print is at
  arkhelion.ai/tools/symptom-timeline (it is also in the page's footer).
- Add no health comments, advice or opinions about what they wrote.
