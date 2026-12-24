# Insurance Denial Page

A free skill for Claude, made by Arkhelion.

Tell Claude the facts of an insurance denial, in your own words. It puts
them onto one printable page (a PDF) that you can keep beside you on a call
or send with your papers.

Every box is optional. It does not argue, advise, judge or explain anything.
It never says the denial is wrong, never cites a rule and never writes the
appeal. It is not medical, legal or money advice.
Made for adults, 18 and over.

This skill lays out your own words. It does not judge or diagnose you.

![A sample Insurance Denial Page, made from made up words](assets/sample-page.webp)

## What the page holds

The page starts with "Please read this first. It is one page." Then, in
this order, any of these boxes you fill:

- What I am asking for (first, framed and in stronger type, so it is read
  first)
- What was denied
- Key dates
- What I was told
- What I have sent
- Something else I need to say (always printed, with lines to write on)

Each prints exactly as you typed it. An empty box prints with lines to
write on by hand.

At the bottom, under "Write these by hand, from your letter", are blank
labeled lines: Date the denial letter came, Appeal due by (copy it from
your letter; the deadline depends on your plan), Member number, Claim
number and Reference number. You write those by hand on the printed page.
Never type them into the chat: the page maker refuses a run of six or more
digits, with or without spaces or dashes, so put a comma before the year or
use slashes, for example "April 14, 2026" or "4/14/2026".

If your words do not fit on one page, Claude tells you and asks what to
shorten. Nothing is cut or changed for you, and there is never a second
page.

## More free pages to print

There is no blank copy of this page on the site yet. Other free pages to
print are here: https://arkhelion.ai/tools/

## Install

In Claude Code, one line:

    /plugin install arkhelion-insurance-denial-appeal --marketplace arkhelion-systems-corp/arkhelion-plugins

## Try it

Ask Claude things like:

1. "My insurance denied the MRI my doctor ordered. I want them to look at
   it again. Put that on one page."
2. "Put what I was told and what I have sent on one page: I was told the
   scan was not medically necessary. I have sent my doctor's letter and
   a copy of the denial notice."
3. "Give me a blank denial page I can fill in by hand."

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
   onto the PDF. It is separate from Claude's own processing of the chat. It
   runs where Claude runs code: on your computer in Claude Code, or in
   Anthropic's sandbox in claude.ai chat. The script opens no network
   connections, takes your words only through standard input, writes only
   the PDF, and keeps no logs or temporary files.

The skill tells Claude to use only what you give it for this page: never
earlier chats, memory or uploaded files. If you paste your own notes,
Claude asks first, then copies only your words from them. It does not copy from
the denial letter itself; tell Claude what it says in your own words.

## If the page does not come back

Check that code execution is on. Ask Claude to make the PDF again.

If the text is too long, shorten the part Claude points out and try
again. If your printer uses two sheets, choose US Letter and Fit to page
in the print settings before you print.

## From Arkhelion

Like this page? Get one email when Arkhelion opens. Nothing else.
https://arkhelion.ai/?via=plugin-insurance-denial-appeal#join
