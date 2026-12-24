# Appointment Page by Arkhelion

A free skill for Claude, made by Arkhelion.

Tell Claude what you want your doctor to know. It puts your own words
onto one printable page (a PDF) that you can hand over at the appointment.

Every box is optional. It does not add, judge or explain anything.
It is not medical advice.
Made for adults, 18 and over.

This skill lays out your own words. It does not judge or diagnose you.

![A sample Appointment Page, made from made up words](assets/sample-page.webp)

## What the page holds

The page starts with "Please read this first. It is one page." Then, in
this order, any of these boxes you fill:

- Who I am seeing, and the date
- The one main thing I need from this appointment
- What has changed since last time
- What I want to talk about, most important first
- How it affects my days
- What I have tried so far
- What I take now
- My questions, each with a line for the answer
- What I am asking for
- Something else I need to say (always printed, so it gets asked)

The one main thing comes first, framed, so it is said in the first
minute. Empty boxes print with lines to write on by hand, when there is
room. If your words do not fit on one page, Claude tells you and asks
what to shorten. Nothing is cut or changed for you, and there is never a
second page.

## Rather fill it by hand?

The same page is free to print, blank, on the Arkhelion site:
https://arkhelion.ai/tools/visit-page/

## Install

In Claude Code, one line:

    /plugin install arkhelion-appointment-page --marketplace arkhelion-systems-corp/arkhelion-plugins

## Try it

Ask Claude things like:

1. "Make me one page for my appointment on Thursday. I want to talk about
   my knee pain and ask whether I need a follow up."
2. "Give me a blank one page appointment sheet I can fill in by hand."
3. "Put these notes on one page for my new doctor, most important first:
   tired every afternoon, dizzy when I stand, I want to ask about tests."

## What happens to your words

Claude, an AI, fills in the page from what you tell it. Read the page
before you hand it to anyone.

There are two separate parts. They work differently.

1. **Claude.** Claude reads what you type and fills the boxes, the same
   way it handles any chat. That happens on Anthropic's systems, and it
   still happens when Claude runs code for you in its cloud sandbox on
   claude.ai. Anthropic's own terms and privacy policy cover this part.
   This plugin does not change it.
2. **The page maker.** A short Python script in this folder lays the boxes
   onto the PDF. It runs where Claude runs code: on your computer in Claude
   Code, or in Anthropic's sandbox in claude.ai chat. The script opens no
   network connections, takes your words only through standard input,
   writes only the PDF, and keeps no logs or temporary files.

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
https://arkhelion.ai/?via=plugin-appointment-page#join
