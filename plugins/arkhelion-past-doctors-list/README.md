# Past Doctors List

A free skill for Claude, made by Arkhelion.

Tell Claude each clinician you have seen: who, roughly when, and a note, all
in your own words. It puts them onto one printable page (a PDF), one row for
each, in the order you give, so a new doctor can see where you have been
without you retelling it.

Every box is optional. It does not judge, rank or explain anything.
It is not medical advice.
Made for adults, 18 and over.

This skill lays out your own words. It does not judge or diagnose you.

![A sample Past Doctors List, made from made up words](assets/sample-page.webp)

## What the page holds

The page starts with "Please read this first. It is one page." Then:

- Clinicians I have seen: a clean table under the column labels Who, When
  and Note. Your rows come first, in the exact order you gave them, and
  each part prints exactly as you typed it, so "spring 2019?" stays
  "spring 2019?". Empty rows follow, to write on by hand.
- Something else I need to say: always printed, with a line to write on
  if you leave it empty.

It never judges care, never ranks doctors, never sorts the rows and never
reads meaning into the list. It has no box for an address or a phone number,
and Claude does not ask for one.

If your words do not fit on one page, Claude tells you and asks what to
shorten. Nothing is cut or changed for you, and there is never a second
page.

## More free pages to print

Blank pages to fill in by hand are free on the Arkhelion site:
https://arkhelion.ai/tools/

## Install

In Claude Code, one line:

    /plugin install arkhelion-past-doctors-list --marketplace arkhelion-systems-corp/arkhelion-plugins

## Try it

Ask Claude things like:

1. "Make me a one page list of my past doctors: my first doctor, spring 2019?,
   said it was stress. Dr Sample, March 2021, ordered blood tests."
2. "Put these clinicians on a page, in this order: my family doctor since
   2015, a skin doctor in 2019 for a rash, a physical therapist last
   spring for my shoulder."
3. "Give me a blank past doctors page I can fill in by hand."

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
https://arkhelion.ai/?via=plugin-past-doctors-list#join
