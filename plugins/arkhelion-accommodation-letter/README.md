# Accommodation Request Page

A free skill for Claude, made by Arkhelion.

Tell Claude, in your own words, what you are asking for at work or
school, and anything else you want on the page: who it is for (a role, not
a name), what part of your work is hard, how it would help you, and what
you have tried. It puts your words onto one printable page (a PDF) that you
sign and date by hand.

Every box is optional. It does not write, improve or explain anything.
It is not medical advice and it is not legal advice.
Made for adults, 18 and over.

This skill lays out your own words. It does not judge or diagnose you.

![A sample Accommodation Request Page, made from made up words](assets/sample-page.webp)

## What the page holds

The page starts with "Please read this first. It is one page." Then, in
this order, any of these boxes you fill:

- Who this is for (top right, a role like "my manager")
- What I am asking for (first, framed, in a stronger weight)
- What part of my work is hard
- How it would help
- What I have tried
- Something else I need to say (always printed, so there is a place for it)

Your request comes first, so it is the first thing the reader sees. At the
foot are blank lines for papers attached and a reply date, then a blank
signature line and a blank date line. Nothing is ever typed on them: you
fill them in and sign by hand. Empty boxes print with lines to write on.

It names no law and no right, and says nothing about what an employer or
school must do. It never writes the request for you and never makes it more
persuasive. It never asks for a diagnosis; if you include one, it stays as
you typed it.

If your words do not fit on one page, Claude tells you and asks what to
shorten. Nothing is cut or changed for you, and there is never a second
page.

## More free pages to print

Blank pages you can print and fill in by hand are free on the Arkhelion
site: https://arkhelion.ai/tools/

## Install

In Claude Code, one line:

    /plugin install arkhelion-accommodation-letter --marketplace arkhelion-systems-corp/arkhelion-plugins

## Try it

Ask Claude things like:

1. "Make me a one page request: it is for my manager, sitting for long
   stretches is hard, I am asking for a chair with back support, and it
   would help me get through the afternoon."
2. "Put these notes on an accommodation request page: it is for my
   teacher, reading the board is hard, I am asking to sit near the front,
   and I have tried copying notes from a friend."
3. "Give me a blank request page I can fill in by hand."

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
https://arkhelion.ai/?via=plugin-accommodation-letter#join
