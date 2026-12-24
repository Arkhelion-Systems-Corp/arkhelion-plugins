# Emergency Card

A free skill for Claude, made by Arkhelion.

Tell Claude up to six short lines, in your own words. It puts them on a
cut out card, 3 by 5 inches, on one printable page (a PDF). The page holds
the same card twice, one for your wallet and one for your bag. Each card
ends with blank lines for an emergency contact, so you write the name and
phone number by hand.

Every box is optional. It does not add, judge or explain anything.
It is not medical advice.
Made for adults, 18 and over.

This skill lays out your own words. It does not judge or diagnose you.

![A sample Emergency Card, made from made up words](assets/sample-page.webp)

## What the page holds

At the top: the title and one line saying the card is there twice. Then
two cards side by side, each inside a dashed cut line with scissors on its
top edge, each exactly 3 by 5 inches. On each card:

- The Arkhelion name and the title "Emergency Card"
- Your lines, in the order you gave them, at 12 point. The first line is a
  little stronger, because it is read first, so put the most important one
  first.
- Blank lines to write on by hand, in the room that is left
- "Emergency contact", with a blank name line and a blank phone line

Under the cards are four short steps for using them, then the page footer.

It never adds anything for you, never suggests what to list and never gives
instructions for anyone. If you type a phone number into your lines, it is
refused: write the number by hand on the printed card, so phone numbers are
never typed into a chat. It cannot recognise every way of writing a number.

If your words do not fit on the card at 12 point, Claude tells you and asks
what to shorten. Text is never made smaller, nothing is cut or changed for
you, and there is never a second page.

If you describe an emergency happening now, no card is made. Call your local
emergency number.

## More free pages to print

Arkhelion has more free pages to print, blank, on its site:
https://arkhelion.ai/tools/

## Install

In Claude Code, one line:

    /plugin install arkhelion-emergency-card --marketplace arkhelion-systems-corp/arkhelion-plugins

## Try it

Ask Claude things like:

1. "Make me an emergency card with these lines: I wear a blue bracelet.
   My pills are in the small red bag."
2. "Put these four lines on a 3 by 5 card: I have a hearing aid in my
   left ear. Please speak slowly and face me. My medicine list is in my
   wallet. I use a cane."
3. "Give me a blank card I can fill in by hand."

## What happens to your words

Claude, an AI, fills in the page from what you tell it. Read the page
before you hand it to anyone.

There are two separate parts. They work differently.

1. **Claude.** Claude reads what you type and fills the lines, the same
   way it handles any chat. That happens on Anthropic's systems, and it
   still happens when Claude runs code for you in its cloud sandbox on
   claude.ai. Anthropic's own terms and privacy policy cover this part.
   This plugin does not change it.
2. **The page maker.** A short Python script in this folder lays the lines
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
again. Print on US Letter at actual size (100%), so each card stays 3 by
5 inches. If your printer uses two sheets, choose US Letter in the print
settings before you print.

## From Arkhelion

Like this page? Get one email when Arkhelion opens. Nothing else.
https://arkhelion.ai/?via=plugin-emergency-card#join
