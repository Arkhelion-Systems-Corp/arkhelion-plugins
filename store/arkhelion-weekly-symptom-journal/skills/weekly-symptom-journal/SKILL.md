---
name: weekly-symptom-journal
description: Makes a one-page printable week journal with seven calm day blocks, each holding that day's notes in the person's own words, or lines to write on by hand. Use this whenever someone wants to keep, print or bring a week of daily symptom notes in sentences, such as "my doctor wants me to track my symptoms for a week", "can you put this week's notes on one page", "I want a weekly diary I can fill in by hand", "Monday my hands were stiff, Tuesday I was wiped out", "how I felt each day before my rheum appointment", for long COVID, ME/CFS, POTS, fibromyalgia, lupus, migraine, Crohn's, endometriosis, MS or unexplained symptoms. Use it even if they never say "journal", "page" or "PDF". Not for a summary or pattern of the week, a pain body map, a dated timeline, a grid with columns to tick (that is Printable Symptom Tracker), or emergencies.
---

# Weekly Symptom Journal

This skill lays the person's own words onto one printable page with
seven calm day blocks, Monday to Sunday. Each day shows that day's words
exactly as they gave them, with lines under them to add more by hand when
there is room. A day they gave nothing for shows lines to write on. It does
not summarize, add, judge or explain anything.

## Never

- Never summarize the week, score a day, count days or symptoms, point out a
  pattern, or say whether a day or week was better or worse.
- Never fill in a day they did not describe, and never copy one day into
  another.
- Never explain what symptoms might mean, or suggest causes, conditions,
  tests or medicines.
- Never say what the week means for a claim, a benefit form or a decision.
- If they describe an emergency, make no page: tell them to call their local
  emergency number now.
- Not for a body outline of where it hurts (that is the Pain Diary), dated
  events in order (the Symptom Timeline), or a blank grid with columns (the
  Printable Symptom Tracker).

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
  show them the days before you make the page.
- Every day is optional. A day they leave empty stays empty, with lines.
- If they gave no words yet, answer kindly and briefly, then ask once, for
  example: "Let's put your week on one page you can keep or bring to your
  doctor. Tell me what you noticed each day, in your own words, like
  'Monday: stiff hands in the morning'. Leave out any day you like and it
  gets lines to write on, or ask for a blank week to fill in by hand. What
  dates is the week?" Ask nothing else.
- Never ask for a name, birth date, address, phone, email, record or
  insurance numbers, or doses. If they offer them, leave them out and say so.

## 2. Put their words in the days, exactly

Copy their words for each day exactly as they said them. Do not fix
spelling, summarize, reword, translate, add words or drop words.

- Day 1 is Monday. The labels print MONDAY to SUNDAY. If they ask for Day 1
  to Day 7, set `day_names` to `numbers`; otherwise leave it out.
- If you cannot tell which day some words belong to, ask which day.

| Key | Holds | Most |
|---|---|---|
| `week_of` | the week's dates, as they typed them (top right) | 30 characters |
| `day_names` | `weekdays` (default) or `numbers` | 12 characters |
| `day_1` to `day_7` | one day's words, as they said them | 280 characters each |

No day is ranked or put first: the page keeps the week in order, so the
reader sees each day as it came. There is no extra box, so nothing on the
page reads as a summary of the week.

If you placed their words yourself, show them the days in a short list and
make the page when they say yes.

## 3. Make the page

Read `references/page.md` beside this file. It holds this page as plain HTML,
with no script and nothing loaded from the web.

- Copy that page and change only what its notes say. Keep every heading,
  label and footer line as it is. Add no picture, color, box or words.
- Put their words in letter for letter. Write `&` as `&amp;`, `<` as `&lt;`
  and `>` as `&gt;`, so they show as typed.
- Save it as `weekly-symptom-journal.html`, in the folder you use for files you
  hand to the person. Never replace a file that is already there: add a
  number to the name.
- If something already on hand here can print HTML to a PDF, make the PDF
  too (actual size, no added margins) and hand over the PDF. Install nothing
  for it. If nothing can, hand over the HTML page and say: open it, then print
  it at 100%, actual size.
- The page is US Letter. If the person is plainly where A4 paper is used, make
  the A4 change that the page file gives.
- If you cannot save files, show the page as an HTML artifact.

## 4. Check it before you hand it over

- Read the page against their message, line by line. Every word they gave
  for it is there, as typed, and no other words were added. Words that only
  name a box or join two items, like "Main thing:" or a comma, can go.
- It is one page. If you can look at it, look. If their words run past one
  page, write `<div class="page tight">` in place of `<div class="page">`,
  once, and look again. If you cannot look, ask them to check that the print
  preview shows one page.
- If something is over its limit or still does not fit, say which part, in
  plain words, and ask what they want to shorten, leave out or change. Never
  shorten, reword or drop their words yourself.

## 5. Give it back

- Give the page only to the person in this chat. Do not upload, email, post or
  share it anywhere else, and do not keep a copy elsewhere.
- Say the page is ready, then add these short tips on using it, in your own
  kind words, and nothing more:
  1. Keep it somewhere you see each evening, and add a line or two for the
     day on the lines under it.
  2. Bring it to your appointment and hand it over at the start. It begins
     "Please read this first. It is one page."
  3. Start a new page each week, so each week stays on one sheet.
- Add no health comments, advice or opinions about what they wrote.
