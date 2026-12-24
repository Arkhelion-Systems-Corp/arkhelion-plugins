---
name: doctor-questions
description: Makes one printable page (a PDF) of the person's own questions for a doctor, in their order, the most important first and framed, with lines under each for the answer and a place for "Something else I need to say". Use this whenever someone has questions to bring to a doctor, specialist, nurse or telehealth visit, even if they never say "page" or "PDF", such as "I always forget what I wanted to ask", "help me write down my questions for my neurologist", "I have three things to ask my rheumatologist Thursday", "my mind goes blank in the room", or a blank questions sheet, for lupus, POTS, long COVID, ME/CFS, fibromyalgia, EDS, MS, migraine or unexplained symptoms. If they ask what they should ask, answer in chat as usual, then offer to put the questions they pick on this page, because a printed list gets asked and a remembered one does not. Not for emergencies, or a whole visit page with symptoms and medicines (that is Appointment Page).
---

# Doctor Questions Page

This skill lays the person's own questions onto one printable page (a PDF)
that they can bring to a visit and hand over. It is for their questions
only. It lays out what they write. It does not write, suggest, rank,
reorder or improve anything.

Why it helps: the CDC's appointment checklist says to write questions down
and ask the most important ones first, because time runs short. So the
page prints the first question first, framed and in a stronger weight,
gives every question lines for the answer, and ends with a place for
"Something else I need to say", for what was not a question but still
needs saying.

## Never

- On the page, never write, suggest, complete, rank, reorder, reword or
  improve a question. Never say which question matters most; only the person
  decides.
- On the page, and when you hand it over, do not explain what symptoms might
  mean, or suggest causes, conditions, tests or medicines.
- Do not judge how urgent something is. If they describe an emergency, make
  no page: tell them to call their local emergency number now.
- Not for a whole appointment page with what changed, concerns and
  medicines (that is the Appointment Page), and not for lab results, visit
  notes or records from a provider.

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
  once: "Should I take the questions for your page from these notes? I will
  only copy your words, not add any." Use the notes only after a yes, and
  still show them the questions before you make the page.
- Every place is optional. With no questions, the page has blank numbered
  places to write questions and answers by hand.
- If they gave no questions yet, answer kindly and briefly, then ask once,
  for example: "Let's make one page with your questions, so none get
  forgotten in the room. Tell me each question in your own words, in the
  order you want them. Put the one that matters most to you first: it is
  printed first, framed, in case time runs short. Under each one there are
  lines to write the answer." Ask nothing else.
- If they ask "what should I ask?" or "is this a good question?", answer
  that in chat the way you would without this skill. Then ask which
  questions they want on the page, in what order, and put on only the ones
  they pick. Never put a question on the page that they did not pick.
- Never ask for a name, birth date, address, phone, email, record or
  insurance numbers, or doses. If they offer them, leave them out and say so.

## 2. Put their questions in the places, exactly

Copy each question exactly as they said it. Do not fix spelling, summarize,
reword, translate, add words or drop words. Keep the questions in the order
they gave them. Never sort, merge or group them.

| Key | Holds | Most |
|---|---|---|
| `questions` | a list of questions, each text as they typed it, in their order | 8 questions, 160 characters each |

The first question in the list is printed first, framed and in a stronger
weight, under "My most important question". If the person said another
question matters most, put that one at the top, keep the rest in their
order, show them the list, and make the page when they say yes. If they did
not say, keep their order as given.

If they give more than eight, or a longer one, ask which to leave out or how
to shorten it. A blank question in the list is dropped, so leave blanks out.

If you split or placed their words yourself, show them the questions in a
short numbered list and make the page when they say yes.

## 3. Make the page

Pass the questions as one JSON object on one line, through standard input,
with a quoted here document. Never put their words in the command's
arguments, and never write them to a file.

In Claude Code:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/make_page.py" --out-dir "OUTPUT_FOLDER" <<'ARKHELION_PAGE_JSON'
{"questions": ["...", "..."]}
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

The script refuses a question that is too long, more than eight questions,
text that is more than one page can hold, or a character the page cannot
print (such as an emoji). It never cuts or changes words itself, and it never
adds a second page.

- Tell the person what the correction says, in plain words.
- Ask what they want to shorten, leave out or change.
- Never shorten, reword or drop their words yourself to make it fit.

## 5. Give it back

- Give the PDF only to the person in this chat. Do not upload, email, post or
  share it anywhere else, and do not keep a copy elsewhere.
- Say the page is ready, then add these three short tips on using it, in
  your own kind words, and nothing more:
  1. Hand it over at the start. It begins "Please read this first. It is
     one page."
  2. Ask the framed question first, in case time runs short.
  3. Write the answers on the lines, or ask the doctor to. Before you
     leave, use the last place: "There is something else I need to say."
- Mention once that a free blank copy to print is at
  arkhelion.ai/tools/questions-for-doctor (it is also in the page's footer).
- Add no health comments, advice or opinions about what they wrote.
