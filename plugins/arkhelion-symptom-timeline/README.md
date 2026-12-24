# Symptom Timeline by Arkhelion

A free skill for Claude, made by Arkhelion.

Tell Claude the dates and what happened, in your own words. It puts them
onto one printable page (a PDF), one row for each, in the order you give.

Every box is optional. It does not add, judge or explain anything.
It is not medical advice.
Made for adults, 18 and over.

This skill lays out your own words. It does not judge or diagnose you.

![A sample Symptom Timeline, made from made up words](assets/sample-page.webp)

## What the page holds

The page starts with "Please read this first. It is one page." Then, in
this order:

- What I most want you to know: framed and in a stronger weight, so it is
  read first (only if you give it)
- My timeline: a date column on the left and your words beside it, one row
  for each thing that happened, joined by a thin line
- Something else I need to say (always printed, with a line)

Your rows come first in the timeline, in the exact order you gave them.
Each date prints exactly as you typed it, so "spring 2019?" stays "spring
2019?". A row with no date gets a line to write the date on. After your
rows, empty rows fill the rest of the page to write on by hand.

It never sorts the rows unless you ask for date order, and then Claude shows
you the list first. It never fills in a missing date, never works out the
time between dates, never counts anything and never draws a trend.

If your words do not fit on one page, Claude tells you and asks what to
shorten. Nothing is cut or changed for you, and there is never a second
page.

## Rather fill it by hand?

A blank timeline is free to print on the Arkhelion site:
https://arkhelion.ai/tools/symptom-timeline/

## Install

In Claude Code, one line:

    /plugin install arkhelion-symptom-timeline --marketplace arkhelion-systems-corp/arkhelion-plugins

## Try it

Ask Claude things like:

1. "Make me a one page timeline for my new rheumatologist: spring 2019?,
   my hands felt stiff in the morning. March 2021, I got tired after small
   jobs. Most of all I want them to know it has been getting worse."
2. "Put these dates and events on a page, in this order: June 2020 first
   headaches, January 2022 headaches every week, last month started
   waking up dizzy."
3. "Give me a blank timeline page I can fill in by hand."

## What happens to your words

Claude, an AI, fills in the page from what you tell it. Read the page
before you hand it to anyone.

There are two separate parts. They work differently.

1. **Claude.** Claude reads what you type and fills the rows, the same
   way it handles any chat. That happens on Anthropic's systems, and it
   still happens when Claude runs code for you in its cloud sandbox on
   claude.ai. Anthropic's own terms and privacy policy cover this part.
   This plugin does not change it.
2. **The page maker.** A short Python script in this folder lays the rows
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
https://arkhelion.ai/?via=plugin-symptom-timeline#join
