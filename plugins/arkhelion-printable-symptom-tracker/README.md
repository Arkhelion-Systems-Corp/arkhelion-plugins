# Printable Symptom Tracker

A free skill for Claude, made by Arkhelion.

Tell Claude a title and up to six column names, in your own words. It makes
one blank tracker sheet (a PDF) to print and fill in by hand: a Date column,
a column for each name you give, and ruled blank rows down the page.

Every box is optional. With nothing given, you get a blank grid with the
heading Date and six empty columns to write names into by hand.

This is a printed sheet, not an app. It does not keep, add up, score, color
or read back anything. It is not medical advice.
Made for adults, 18 and over.

This skill lays out your own words. It does not judge or diagnose you.

![A sample Printable Symptom Tracker, made from made up words](assets/sample-page.webp)

## What the page holds

The page starts with your title (or "Symptom Tracker") and "Please read this
first. It is one page." Then comes a printed table:

- a head row with Date and the column names you gave, exactly as you typed
  them, in your own letters and case
- ruled rows for handwriting, about 20 of them, down to the bottom of the page
- quiet lines between the columns, and a footer with where to find more free
  pages to print

Every row is empty. A food diary or a symptom diary is just a set of column
names, so there is no separate food diary. With no names, the six empty
column heads are boxes to write your own names in by hand.

It never fills a row, never totals, scores, averages or colors anything and
never reads anything back.

If a title or a name is too long, or has a character the page cannot print,
Claude tells you and asks what to shorten. Nothing is cut or changed for you,
and there is never a second page.

## Rather fill it by hand?

A free blank one week symptom diary is ready to print on the Arkhelion site:
https://arkhelion.ai/tools/diary-pages/

## Install

In Claude Code, one line:

    /plugin install arkhelion-printable-symptom-tracker --marketplace arkhelion-systems-corp/arkhelion-plugins

## Try it

Ask Claude things like:

1. "Make me a printable tracker with the columns Headache, Sleep, Food and
   Mood."
2. "I need a blank sheet to fill in by hand. Call it My week."
3. "Give me a blank tracker page."

## What happens to your words

Claude, an AI, fills in the page from what you tell it. Read the page
before you hand it to anyone.

There are two separate parts. They work differently.

1. **Claude.** Claude reads what you type and puts your words on the page, the same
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
https://arkhelion.ai/?via=plugin-printable-symptom-tracker#join
