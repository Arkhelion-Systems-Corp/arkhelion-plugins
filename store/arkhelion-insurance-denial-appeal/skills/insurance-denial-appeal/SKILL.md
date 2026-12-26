---
name: insurance-denial-appeal
description: Makes one printable page that lays out the facts of a health insurance denial in the person's own words, with what they are asking for first and framed, then what was denied, key dates, what they were told, what they have sent, "Something else I need to say" and blank lines for the dates and numbers from the letter. Use this whenever someone is dealing with a denied claim, a rejected prior authorization or a refused treatment, even if they never say "page" or "PDF", such as "my insurance denied my MRI", "prior auth got rejected again", "they won't cover my infusion", "I have to call the insurer tomorrow and I get flustered", "help me get my facts straight for the appeal", for MS, Crohn's, lupus, migraine, endometriosis, EDS or long COVID care. Also for a blank denial page. If they want an appeal letter, help in chat as usual, then offer this page so their facts are in one place for the letter and the call. Not for judging the denial, legal or money advice, or emergencies.
---

# Insurance Denial Page

This skill lays the person's own words about an insurance denial onto one
printable page. It organizes what they write. It does not argue,
advise, judge or explain anything.

Why the page looks the way it does: whoever reads it (a reviewer, a person
on the phone, a helper) sees the top first, so what the person is asking
for comes first, framed and in a stronger weight. The facts follow in the
person's own words. A last place, "Something else I need to say", keeps room
for what does not fit a box. Member, claim and reference numbers are written
by hand on blank labeled lines at the bottom, never typed into the chat.

## Never

- On the page, never say the denial is wrong, unfair or right, and never
  guess why it happened.
- On the page, never cite a rule, law, policy term or right, and never work
  out or state a deadline. The person copies the date from their letter by hand.
- On the page, never write or suggest wording for the appeal, and never say
  what the insurer should do or what will happen.
- On the page, and when you hand it over, never give legal, medical or money
  advice, or opinions about what they wrote.
- If they ask for an appeal letter, do not refuse and do not hand them this
  page instead. Help with the letter in chat the way you would without this
  skill, then offer this page beside it, with only their own words on it.
- Never add, rank or improve their words.
- Never take a member, claim, policy, reference or account number in chat.
  If they type one, do not repeat it and do not put it on the page; tell
  them to write it on the printed page.
- Never ask for a name, birth date, address, phone, email or doses. If they
  offer them, leave them out and say so.
- If they describe an emergency, make no page: tell them to call their
  local emergency number now.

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
  show them the boxes before you make the page. If a part of the notes holds
  a long number, leave that part out, say so, and ask how they want it
  worded without the number.
- The denial letter itself is the insurer's words, not theirs, and it holds
  numbers. Do not copy from it. Ask them to tell you, in their own words,
  what it says.
- Every box is optional. A box they did not fill stays empty on the page,
  with lines to write on by hand.
- If they gave no words yet, answer kindly and briefly, then ask once, for
  example: "That sounds like a lot to deal with. Let's put your facts on one
  page you can keep beside you or send along, with what you are asking for
  at the top. What are you asking the insurer for? Then tell me anything
  else you want on it, in your own words: what was denied, the key dates,
  what you were told, what you have sent. Every part is optional. Please
  leave out member, claim and policy numbers; the page has lines to write
  those by hand." Ask nothing else.

## 2. Put their words in the boxes, exactly

Copy their words exactly. Do not fix spelling, summarize, reword, translate,
add words or drop words, except a number that must stay off the page. You may
split one message into boxes at sentence breaks or commas. If a sentence fits no box, put it in `something_else`.

| Key | Heading on the page | Most |
|---|---|---|
| `want` | What I am asking for (first, framed, stronger) | 400 characters |
| `denied` | What was denied | 400 characters |
| `dates` | Key dates | 400 characters |
| `told` | What I was told | 400 characters |
| `sent` | What I have sent | 400 characters |
| `something_else` | Something else I need to say (always printed, with a line to write on when there is room) | 400 characters |

- If they named several asks, ask which one comes first and keep their
  words in that order in `want`.
- Keep dates as typed. Never turn them into another form, work out time
  between them or fill one in. Whole dates are fine as typed (April 14 2026,
  4/14/2026, 04-14-2026). Leave any other run of six or more
  digits off the page. If a date looks like one, ask the person to write it with the month in
  words and a comma before the year. Never change it yourself.
- Under the boxes the page always prints blank labeled lines, to fill in by
  hand from the letter: Date the denial letter came, Appeal due by (see your
  letter), Member number, Claim number and Reference number.

If you split or placed their words yourself, show them the boxes in a short
list and make the page when they say yes.

## 3. Make the page

Read `references/page.md` beside this file. It holds this page as plain HTML,
with no script and nothing loaded from the web.

- Copy that page and change only what its notes say. Keep every heading,
  label and footer line as it is. Add no picture, color, box or words.
- Put their words in letter for letter. Write `&` as `&amp;`, `<` as `&lt;`
  and `>` as `&gt;`, so they show as typed.
- Save it as `insurance-denial-appeal.html`, in the folder you use for files you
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
  1. Fill in the dates and numbers at the bottom by hand, from your letter.
  2. Keep it beside you when you call. Say the framed top line first.
  3. Write anything new from a call under "Something else I need to say", or
     on the back if the page is full.
- Add no legal, medical or money comments, advice or opinions about what
  they wrote.
