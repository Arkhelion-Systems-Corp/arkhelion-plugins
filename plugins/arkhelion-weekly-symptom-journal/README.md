# Weekly Symptom Journal

A free skill for Claude, made by Arkhelion.

Tell Claude what you noticed each day of a week, in your own words. It
puts your words onto one printable page (a PDF), one calm block for each
day. Or ask for a blank week to fill in by hand.

Every box is optional. It does not add, judge or explain anything.
It is not medical advice.
Made for adults, 18 and over.

This skill lays out your own words. It does not judge or diagnose you.

![A sample Weekly Symptom Journal, made from made up words](assets/sample-page.webp)

## What the page holds

The page starts with "Please read this first. It is one page." The
week's dates sit at the top right. Then come seven calm day blocks,
Monday to Sunday (or Day 1 to Day 7 if you ask), each with its name in
small capitals at the left.

- A day you gave words for shows them exactly as you typed them, with
  lines under them to add more by hand when there is room.
- A day you left empty shows lines to write on.

The days sit an even step apart. A long day takes the room it needs
from the empty days' lines. The page never makes a summary, a score or
a pattern across days. It never fills in a day, and it never says what
your week means for a claim or a benefit form.

If your words do not fit on one page, Claude tells you and asks what to
shorten. Nothing is cut or changed for you, and there is never a second
page.

## Rather fill it by hand?

Free blank diary pages to print are on the Arkhelion site:
https://arkhelion.ai/tools/diary-pages/

## Install

In Claude Code, one line:

    /plugin install arkhelion-weekly-symptom-journal --marketplace arkhelion-systems-corp/arkhelion-plugins

## Try it

Ask Claude things like:

1. "Make me a one page week journal: Monday my hands were stiff, Tuesday I was tired after lunch."
2. "Put these notes on a weekly page, one per day: Monday slept badly,
   Tuesday felt fine, Wednesday sore knees after the walk, Thursday tired
   by noon."
3. "Give me a blank week page I can fill in by hand, with Day 1 to Day 7."

## What happens to your words

Claude, an AI, fills in the page from what you tell it. Read the page
before you hand it to anyone.

There are two separate parts. They work differently.

1. **Claude.** Claude reads what you type and fills the boxes, the same
   way it handles any chat. That happens on Anthropic's systems, and it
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
Claude asks first, then copies only your words from them.

## If the page does not come back

Check that code execution is on. Ask Claude to make the PDF again.

If the text is too long, shorten the part Claude points out and try
again. If your printer uses two sheets, choose US Letter and Fit to page
in the print settings before you print.

## From Arkhelion

Like this page? Get one email when Arkhelion opens. Nothing else.
https://arkhelion.ai/?via=plugin-weekly-symptom-journal#join
