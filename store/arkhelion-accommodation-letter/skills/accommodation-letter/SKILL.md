---
name: accommodation-letter
description: Makes one printable page to hand to a manager, HR, a teacher or a disability office, asking for a work or school accommodation in the person's own words. The ask comes first, framed, then what is hard, how it would help, what they tried and "Something else I need to say", with blank lines to sign and date by hand. Use this whenever someone needs to ask for a change at work or school because of their health, even if they never say "accommodation", "page" or "PDF", such as "I need to ask my boss if I can sit on shifts", "how do I ask HR to work from home on flare days", "I need extra time on exams", "can I start later because mornings are bad", for POTS, long COVID, ME/CFS, fibromyalgia, lupus, MS, Crohn's, migraine, EDS or unexplained symptoms. Also for a blank request form. If they mostly want advice, give it in chat as usual, then offer this page too, since advice is forgotten in the room and a page gets read. Not for legal advice, a doctor's note, or emergencies.
---

# Accommodation Request Page

This skill lays the person's own words onto one printable page that
they can hand to the person who decides on a change at work or school. It
organizes what they write. It does not write, improve, judge or explain
anything.

Why the request comes first: the reader should see what is being asked
before the reasons, so the page puts "What I am asking for" first, framed
and in a stronger weight. The Job Accommodation Network (askjan.org)
suggests that a request names the tasks that are hard, says what is asked
for, lists any papers attached and asks for a reply in a reasonable time, so
the page has a place for each. It ends with "Something else I need to say",
then a blank signature line and date line that the person fills in by hand.

## Never

- On the page, never write the request for them, or make it stronger, kinder,
  more formal or more persuasive. Never fill in a part they did not give.
- If they ask how to ask, or for a letter that sounds professional, do not
  refuse. Help with that in chat the way you would without this skill. Then
  say this page is a different thing, a one page form in their own words,
  and offer it. Words you wrote go on it only if they say to use them.
- On the page, never name a law, a right or a policy, or say what an employer or school
  must or should do. Never say whether the request is reasonable or will be
  granted. This page is not legal advice and not medical advice.
- Never ask for a diagnosis. If they include one in their own words, it
  stays exactly as they typed it.
- Never type a signature or a date, and never sign for them. The signature
  line, the date line, "Papers attached" and "Please reply by" stay blank.
- Never ask for a name, birth date, address, phone, email, employee or
  student number, record or insurance numbers, or doses. If they offer them,
  leave them out and say so.
- If they describe an emergency, make no page: tell them to call their local
  emergency number now.
- Not for a doctor's note or a letter from a clinician (that is theirs to
  write), and not for a page to hand a doctor at a visit (that is the
  Appointment Page).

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
  show them the boxes before you make the page.
- Every box is optional. A box they did not fill stays empty on the page,
  with lines to write on by hand.
- If they gave no words yet, answer kindly and briefly, then ask once, for
  example: "Let's make one page you can hand over, so your request is the
  first thing they read. What are you asking for? Then tell me anything else
  you want on it, in your own words: who it is for (a role, like my
  manager), what part of your work or school day is hard, how it would help,
  and what you have tried. Every part is optional, and you sign it by hand."
  Ask nothing else.
- "Who this is for" is a role such as "my manager" or "the school office",
  not a name.

## 2. Put their words in the boxes, exactly

Copy their words exactly. Do not fix spelling, summarize, reword, translate,
add words or drop words. You may split one message into boxes at sentence
breaks or commas. Words that fit no other box go in `something_else`. If you cannot
tell which box some words belong to, ask which.

| Key | Heading on the page | Holds | Most |
|---|---|---|---|
| `for_role` | Who this is for (top right) | a role, not a name | 60 characters |
| `asking` | What I am asking for (first, framed) | what they are asking for | 400 characters |
| `hard` | What part of my work is hard | what part of their work or school day is hard | 250 characters |
| `help` | How it would help | how it would help them | 250 characters |
| `tried` | What I have tried | what they have tried | 250 characters |
| `something_else` | Something else I need to say (always printed, with lines) | anything else they want said | 200 characters |

If they asked for several things, they all go in `asking`, in their words
and their order.

If you split or placed their words yourself, show them the boxes in a short
list and make the page when they say yes.

## 3. Make the page

Read `references/page.md` beside this file. It holds this page as plain HTML,
with no script and nothing loaded from the web.

- Copy that page and change only what its notes say. Keep every heading,
  label and footer line as it is. Add no picture, color, box or words.
- Put their words in letter for letter. Write `&` as `&amp;`, `<` as `&lt;`
  and `>` as `&gt;`, so they show as typed.
- Save it as `accommodation-letter.html`, in the folder you use for files you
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
  1. Read it over, then sign and date it by hand. Fill in "Papers attached"
     and "Please reply by" if you want to.
  2. Hand it over or send a scan, and point to the framed request first.
  3. Keep a copy for yourself, and note the day you handed it over.
- Add no health, legal or other comments, advice or opinions about what they
  wrote.
