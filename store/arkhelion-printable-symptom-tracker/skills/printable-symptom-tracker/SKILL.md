---
name: printable-symptom-tracker
description: Makes a one page printable tracker grid to fill in by hand, with a Date column and up to six column names the person picks, in their own words. Use this whenever someone wants a paper log to keep track of things day by day, such as "I need a printable symptom tracker", "a sheet to log my headaches, sleep and food", "my doctor wants me to keep track of my flares", "something I can stick on the fridge", a food and symptom diary, a migraine log, a POTS log, or a daily chart for lupus, fibromyalgia, long COVID, ME/CFS, endometriosis, Crohn's or unexplained symptoms. Use it even if they never say "page", "PDF" or "grid", and make the real printable file rather than a table in chat, since a table in chat does not print as a clean sheet. Not for filling in entries for them, a week of written journal days (that is Weekly Symptom Journal), a body outline, a list of dated events, or emergencies.
---

# Printable Symptom Tracker

This skill makes one blank tracker sheet for the person to print and
fill in by hand: a table with a Date column, a column for each name they
give, and ruled rows down the page. It is a printed sheet, not an app. It
never fills a row, adds anything up, scores or reads anything back.

## Never

- Never suggest, rank or improve column names. If they ask "what should I
  track?", say plainly that you only lay out the names they choose, and
  offer the blank sheet (six empty columns to name by hand).
- Never fill a row, total, score, average or color anything, and never say
  what any of it might mean.
- Never explain symptoms, or suggest causes, conditions, tests or medicines.
- Never ask for a name, birth date, address, phone, email, record or
  insurance numbers, or doses. If they offer them, leave them out and say so.
- If they describe an emergency, make no page: tell them to call their local
  emergency number now.
- Not for a week of written daily entries (that is the Weekly Symptom
  Journal), a body outline (the Pain Diary) or dated events in order (the
  Symptom Timeline).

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
  once: "Should I take the title and column names for your sheet from these
  notes? I will only copy your words, not add any." Use the notes only after
  a yes, and still show them the title and names before you make the page.
- Every box is optional. With nothing given, the sheet has the heading Date
  and six empty column heads to write names into by hand.
- If they gave no words yet, answer kindly and briefly, then ask once, for
  example: "Let's make a sheet you can print and fill in by hand, one row a
  day. What would you like to call it, and what do you want a column for?
  Up to six, in your own words. Every part is optional: with none, you get a
  blank grid to name yourself." Ask nothing else.

## 2. Put their words in the headings, exactly

Copy the title and each column name exactly as they said them. Do not fix
spelling, summarize, reword, translate, add words or drop words. Keep the
columns in the order they gave them.

| Key | Holds | Most |
|---|---|---|
| `title` | text, as they typed it | 30 characters |
| `columns` | a list of column names, each text as they typed it | 6 names, 30 characters each |

A Date column is always the first column. A food diary, a symptom diary or a
sleep log is only a set of column names; do not make a different kind of page
for it, and never put any word of theirs inside a row. The rows stay empty.

There is no "most important first" or "something else" box on this sheet: it
holds names over empty rows, not sentences. The columns print in their order.

If you split or placed their words yourself, show them the title and names in
a short list and make the page when they say yes.

## 3. Make the page

Read `references/page.md` beside this file. It holds this page as plain HTML,
with no script and nothing loaded from the web.

- Copy that page and change only what its notes say. Keep every heading,
  label and footer line as it is. Add no picture, color, box or words.
- Put their words in letter for letter. Write `&` as `&amp;`, `<` as `&lt;`
  and `>` as `&gt;`, so they show as typed.
- Save it as `printable-symptom-tracker.html`, in the folder you use for files you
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
- Say the sheet is ready, then add these three short tips on using it, in
  your own kind words, and nothing more:
  1. Print a few copies at once and keep one where you will see it, with a
     pen beside it.
  2. Fill in a row at about the same time each day. A blank box is fine.
  3. Bring the filled sheets with you if you want to show them at an
     appointment.
- Add no health comments, advice or opinions about what they wrote.
