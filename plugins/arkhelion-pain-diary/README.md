# Pain Diary Page by Arkhelion

A free skill for Claude, made by Arkhelion.

Ask Claude for a pain diary page. It makes one printable page (a PDF) with
a front and a back body outline for you to mark by hand, beside dated
lines for your own words.

Every box is optional. You can give a title and up to four line labels, or
none. It does not add, judge or explain anything. It is not medical advice.
Made for adults, 18 and over.

This skill lays out a page. It does not judge or diagnose you.

![A sample Pain Diary Page, made from made up words](assets/sample-page.webp)

## What the page holds

The page starts with "Please read this first. It is one page." Then:

- Your title, top right, or a line to write one on
- Where I feel it: a front and a back body outline, side by side, marked
  FRONT and BACK, with R and L beside each head so you know which side is
  which
- My marks: three small squares and lines, so you can draw your own mark
  and write what it means
- Dated notes: four blocks, each under one of your labels, with lines
  marked DATE and lines to write on

Your title and labels print exactly as you typed them, in your order. A
label you leave out becomes a line marked ABOUT, to write it on by hand.

The page prints no pain scale, no numbers and no faces. It never rates,
scores, totals or reads pain, and it does not look at anything you mark.
You mark the outline and write on the lines yourself.

If your words do not fit on one page, Claude tells you and asks what to
shorten. Nothing is cut or changed for you, and there is never a second
page. When your labels are long, the page gives up blank lines before it
gives up any of your words.

## Rather fill it by hand?

Free diary pages to print, blank, are on the Arkhelion site:
https://arkhelion.ai/tools/diary-pages/

## Install

In Claude Code, one line:

    /plugin install arkhelion-pain-diary --marketplace arkhelion-systems-corp/arkhelion-plugins

## Try it

Ask Claude things like:

1. "Make me a pain diary page."
2. "Make a pain diary page titled Knee and hip diary, with the labels
   Left knee, mornings and Lower back, evenings."
3. "I get headaches. Make me a pain diary page titled Headache log, with
   the labels Morning, Afternoon, Evening and Night."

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
Claude asks first, then copies only your words from them.

## If the page does not come back

Check that code execution is on. Ask Claude to make the PDF again.

If the text is too long, shorten the part Claude points out and try
again. If your printer uses two sheets, choose US Letter and Fit to page
in the print settings before you print.

## From Arkhelion

Like this page? Get one email when Arkhelion opens. Nothing else.
https://arkhelion.ai/?via=plugin-pain-diary#join
