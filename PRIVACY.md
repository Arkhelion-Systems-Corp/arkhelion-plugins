# Privacy and your data

Short version: these plugins keep nothing and send nothing.

## What each plugin does with your words

- **Reads:** only the words you give it for that one page, never
  earlier chats, memory or uploaded files. If you paste your own notes,
  it asks first.
- **Stores:** nothing. No account, no log, no copy.
- **Sends:** nothing. No plugin opens a network connection.
- **Keeps:** nothing after the page is made.

The plugins come in two editions, with the same words and the same page:

- **In `store/`, the edition in Claude's plugin directory.** It holds no
  program at all, only written instructions and the empty page. Claude
  fills the page in.
- **In `plugins/`, the edition for Claude Code.** Each has two short
  Python files that lay your words onto a PDF. They take your words only
  through standard input, write only the PDF, and leave no temporary
  files. Each plugin's tests check this.

## The part these plugins do not control

Claude itself reads what you type, the same as in any chat. That
happens on Anthropic's systems, under Anthropic's own terms and privacy
policy. These plugins do not change that.

## Who these plugins are for

Adults, 18 and over. They are not made for children.

## Not medical advice

The pages hold your own words. They do not diagnose, judge or advise.
Read every page before you hand it to anyone.

## More

Full privacy policy: https://arkhelion.ai/privacy/#plugins
Help: https://arkhelion.ai/support/
