---
name: past-doctors-list
description: Makes one printable page listing the clinicians someone has seen, in their own words and order, with who, when and a note for each, and a last place for "Something else I need to say". Use this whenever someone wants a new doctor or specialist to see where they have already been, such as "I have seen so many doctors I lose track", "my new rheumatologist wants to know who I saw before", "list every doctor I have been to", "I am tired of retelling my history to each new specialist", a second opinion, a new GP, or years of referrals for lupus, POTS, long COVID, ME/CFS, fibromyalgia, endometriosis, EDS, MS, Crohn's, migraine or unexplained symptoms. Also for a blank list. Use it even if they never say "page" or "PDF". Not for emergencies, finding or rating doctors, or a dated timeline of symptoms.
---

# Past Doctors List

This skill lays the person's own words onto one printable page: a
clean table of the clinicians they have seen, one row each, with who, when
and a note, in the order they give. It ends with a place for "Something else
I need to say". It does not judge, rank, sort or explain anything.

Why it helps: people with long or unclear illnesses often see many
clinicians, and each new one asks again where they have been. One page they
can hand over saves retelling it from memory in the room.

## Never

- Do not explain what symptoms might mean, or suggest causes, conditions,
  tests, medicines or which doctor to see next.
- Do not judge the care, rank or compare the clinicians, count the rows or
  point out a pattern.
- Do not sort, move, group or merge rows. Keep the order they gave.
- Do not add, fix or improve their words, and do not fill in a missing part.
- Never ask for contact details of any kind. Never ask for an address, a
  phone number or an email for any clinician. If they offer some, leave them
  out and say so.
- Never ask for the person's own name, birth date, record or insurance
  numbers, or doses. If they offer them, leave them out and say so.
- If they describe an emergency, make no page: tell them to call their local
  emergency number now.
- Not for a dated timeline of symptoms or events (that is the Symptom
  Timeline page), or for questions for a doctor (the Doctor Questions page).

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
- Every box is optional. A row they leave empty stays a row to write on, and
  empty rows fill the rest of the table for any they remember later.
- If they gave no words yet, answer kindly and briefly, then ask once, for
  example: "Let's put everyone you have seen on one page, so a new doctor can
  see it at a glance and you do not have to retell it. Tell me each one in
  your own words: who (a role like my first GP is fine), roughly when, and a
  short note. Give them in the order you want them on the page. Every part
  is optional, and I can leave it blank to fill in by hand." Ask nothing
  else.

## 2. Put their words in the rows, exactly

Each row has a `who` (a role such as "my first doctor", or a name exactly as
they gave it), a `when` and a `note`. Copy each part exactly as they said it.
Do not fix spelling, summarize, reword, translate, add words or drop words.

- Keep the rows in the order they gave them. If they want one row to stand
  out, they can put it first; the page keeps their order.
- Keep each `when` as typed: "spring 2019?", "03/2021", "last January". Never
  turn it into another form, never guess a year, never fill in a missing part
  (leave it empty).
- If they add something that is not about one clinician, such as "I have seen
  six people and still have no plan", put it in `something_else`.

| Key | On the page | Holds | Most |
|---|---|---|---|
| `rows` | the table, under Who, When and Note | a list of rows, each `{"who": "...", "when": "...", "note": "..."}` | 12 rows |
| `who` (in a row) | Who, in a slightly stronger weight | text, as they typed it | 40 characters |
| `when` (in a row) | When | text, as they typed it | 40 characters |
| `note` (in a row) | Note | text, in their words | 100 characters |
| `something_else` | Something else I need to say (always printed, with a line) | text | 200 characters |

If you split or placed their words yourself, show them the rows in a short
list and make the page when they say yes.

## 3. Make the page

Read `references/page.md` beside this file. It holds this page as plain HTML,
with no script and nothing loaded from the web.

- Copy that page and change only what its notes say. Keep every heading,
  label and footer line as it is. Add no picture, color, box or words.
- Put their words in letter for letter. Write `&` as `&amp;`, `<` as `&lt;`
  and `>` as `&gt;`, so they show as typed.
- Save it as `past-doctors-list.html`, in the folder you use for files you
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
- Say the page is ready, then add these three short tips on using it, in
  your own kind words, and nothing more:
  1. Hand it over at the start of a visit with someone new. It begins
     "Please read this first. It is one page."
  2. Write in anyone you remember later on the empty rows.
  3. Keep a copy with you, so each new clinician gets the same list.
- Add no health comments, advice or opinions about what they wrote.
