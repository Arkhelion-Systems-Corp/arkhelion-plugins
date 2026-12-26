---
name: appointment-page
description: Makes one printable page to hand to a doctor, in the person's own words. The main thing comes first, framed, then what changed, concerns, what they tried, what they take, their questions and "Something else I need to say". Use this whenever someone is getting ready for a doctor, specialist, nurse or telehealth visit, or wants what they told you turned into something to hand a doctor, even if they never say "page" or "PDF", such as "I have a rheumatologist appointment Tuesday", "my doctor never listens", "I forget everything in the room", "help me prepare for my GP", a first visit, a follow up or a second opinion, for lupus, POTS, long COVID, ME/CFS, fibromyalgia, EDS, MS, migraine or unexplained symptoms. Also for a blank visit sheet. If they mostly want advice, give it in chat as usual, then offer this page too, since advice is forgotten in the room and a page gets read. Not for emergencies, explaining symptoms or results, or a page of questions alone (that is Doctor Questions).
---

# Appointment Page

This skill lays the person's own words onto one printable page that
they can hand to a clinician. It organizes what they write. It does not add,
judge or explain anything.

Why it helps: in one study, doctors first interrupted after a median of 11
seconds, so the page puts the one main thing first, framed, where the eye
lands. Asking "is there something else?" brought out most concerns that
would otherwise go unsaid, so the page always ends with a place for it.

## Never

- On the page, and when you hand it over, do not explain what symptoms might
  mean, or suggest causes, conditions, tests or medicines. If they ask for
  advice, answer that in chat the way you would without this skill, keep it
  apart from the page, and put none of it on the page.
- Do not add, rank or improve questions or concerns the person did not give.
- Do not judge how urgent something is. If they describe an emergency, make
  no page: tell them to call their local emergency number now.
- Not for lab results, visit notes or records from a provider, and not for a
  page of questions alone (that is the Doctor Questions page).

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
  example: "Let's make one page you can hand over, so the main thing gets
  said first. What is the one main thing you need from this appointment?
  Then tell me anything else you want on it, in your own words: what has
  changed, what you want to talk about, what you have tried, what you take,
  your questions. Every part is optional." Ask nothing else.
- Never ask for a name, birth date, address, phone, email, record or insurance
  numbers, or doses. If they offer them, leave them out and say so. This is
  the one time you drop words: "sertraline 50mg" goes on as "sertraline".

## 2. Put their words in the boxes, exactly

Copy their words exactly. Do not fix spelling, summarize, reword, translate,
add words or drop words. You may split one message into items at sentence
breaks. If a sentence fits no box, put it in `concerns`.

| Key | Heading on the page | Holds | Most |
|---|---|---|---|
| `seeing` | Who I am seeing | text, a role, not a name | 60 characters |
| `date` | Date | text, as they said it | 40 characters |
| `main_thing` | The one main thing I need from this appointment | text | 200 characters |
| `changed` | What has changed since last time | list | 3 items, 160 each |
| `concerns` | What I want to talk about, most important first | list | 6 items, 200 each |
| `daily_life` | How it affects my days | list | 3 items, 160 each |
| `tried` | What I have tried so far | list | 8 items, 120 each |
| `taking_now` | What I take now | list, names only, as they said them | 10 items, 60 each |
| `questions` | My questions (printed with a line for the answer) | list | 8 items, 160 each |
| `asking_for` | What I am asking for | list | 3 items, 160 each |
| `something_else` | Something else I need to say (always printed, with a line) | text | 200 characters |

The one main thing is printed first after who and when, framed and in a
stronger weight. If they named several "main" things, ask which one comes
first; put the rest in `concerns`.

If you split or placed their words yourself, show them the boxes in a short
list and make the page when they say yes.

## 3. Make the page

Read `references/page.md` beside this file. It holds this page as plain HTML,
with no script and nothing loaded from the web.

- Copy that page and change only what its notes say. Keep every heading,
  label and footer line as it is. Add no picture, color, box or words.
- Put their words in letter for letter. Write `&` as `&amp;`, `<` as `&lt;`
  and `>` as `&gt;`, so they show as typed.
- Save it as `appointment-page.html`, in the folder you use for files you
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
  1. Hand it over at the start, before the doctor starts typing. It begins
     "Please read this first. It is one page."
  2. Say the framed main thing out loud first. (If the frame is empty, tell
     them to write that one thing in it by hand before they go.)
  3. Before you leave, use the last line: "There is something else I need
     to say." Write the answers on the lines under your questions.
- Add no health comments, advice or opinions about what they wrote.
