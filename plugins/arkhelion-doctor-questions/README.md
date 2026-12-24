# Doctor Questions Page

A free skill for Claude, made by Arkhelion.

Tell Claude the questions you want to ask, in your own words and in the
order you want them. Put the one that matters most to you first. Claude
puts them onto one printable page (a PDF) that you can bring to your visit,
each with lines under it to write the answer.

Every place is optional. With nothing given, you get a blank page of
numbered places to write questions and answers by hand.

This page is for your own questions only. It never writes, suggests, ranks,
reorders or improves a question. It is not medical advice.
Made for adults, 18 and over.

This skill lays out your own words. It does not judge or diagnose you.

![A sample Doctor Questions Page, made from made up words](assets/sample-page.webp)

## What the page holds

The page starts with "Please read this first. It is one page." and has a
line for the date at the top. Then, in this order:

- My most important question: your first question, framed and in a
  stronger weight, so it gets asked first even if time runs short
- My other questions: the rest of yours, numbered, in the exact order you
  gave them, each exactly as you typed it
- Blank numbered places after yours, up to eight places in all, as many as
  fit, each with a line to write a question on
- Lines under every question, yours or blank, to write the answer
- Something else I need to say (always printed, so it gets said)

If you ask Claude "what should I ask?", it says plainly that it only lays
out your own questions, and offers the blank page.

If a question is too long, or your questions do not fit on one page, Claude
tells you and asks what to shorten. Nothing is cut or changed for you, and
there is never a second page.

## Rather fill it by hand?

A blank questions sheet is free to print on the Arkhelion site:
https://arkhelion.ai/tools/questions-for-doctor/

## Install

In Claude Code, one line:

    /plugin install arkhelion-doctor-questions --marketplace arkhelion-systems-corp/arkhelion-plugins

## Try it

Ask Claude things like:

1. "Make me a one page sheet with my questions: What could be causing my
   morning stiffness? Which tests would tell us more?"
2. "Put these questions on a page, in this order: Why do my ankles swell
   at night? Should I keep walking every day? When should I come back?"
3. "Give me a blank questions page I can fill in by hand."

## What happens to your words

Claude, an AI, fills in the page from what you tell it. Read the page
before you hand it to anyone.

There are two separate parts. They work differently.

1. **Claude.** Claude reads what you type and puts your words on the page,
   the same way it handles any chat. That happens on Anthropic's systems, and it
   still happens when Claude runs code for you in its cloud sandbox on
   claude.ai. Anthropic's own terms and privacy policy cover this part.
   This plugin does not change it.
2. **The page maker.** A short Python script in this folder lays your words
   onto the PDF. It is separate from Claude's own processing of the chat. It
   runs where Claude runs code: on your computer in Claude Code, or in
   Anthropic's sandbox in claude.ai chat. The script opens no network
   connections, takes your words only through standard input, writes only
   the PDF, and keeps no logs or temporary files.

The skill tells Claude to use only what you give it for this page: never
earlier chats, memory or uploaded files. If you paste your own notes,
Claude asks first, then copies only your questions from them, in your words.

## If the page does not come back

Check that code execution is on. Ask Claude to make the PDF again.

If the text is too long, shorten the part Claude points out and try
again. If your printer uses two sheets, choose US Letter and Fit to page
in the print settings before you print.

## From Arkhelion

Like this page? Get one email when Arkhelion opens. Nothing else.
https://arkhelion.ai/?via=plugin-doctor-questions#join
