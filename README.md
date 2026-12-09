# Arkhelion plugins

Free skills for Claude, made by Arkhelion. Tell Claude what you want
to say. Get one clean printable page in your own words.

    claude plugin marketplace add arkhelion-systems-corp/arkhelion-plugins
    claude plugin install arkhelion-appointment-page@arkhelion

![A sample Appointment Page made from made up words](assets/sample-appointment-page.png)

Each plugin does one job. It puts the words you give it onto one
printable page (a PDF). Every box is optional. It is not medical advice.
Made for adults, 18 and over.

Each plugin folder has its own README. It says what the page holds, how
to install it, three things to ask Claude, and how your words are
handled.

## The plugins

| Plugin | What it does |
|---|---|
| `arkhelion-accommodation-letter` | Puts your own words for a work or school accommodation request onto one printable page, with a blank signature line and date line. Every box is optional. For adults 18 and over. Not medical advice. |
| `arkhelion-appointment-page` | Puts the words you give it onto one printable page to bring to a doctor appointment. Every box is optional. For adults 18 and over. Not medical advice. |
| `arkhelion-doctor-questions` | Puts the questions you give it onto one printable page, in your order, each with blank lines to write the answer. Every box is optional. For adults 18 and over. Not medical advice. |
| `arkhelion-emergency-card` | Puts a few short lines you give it on a cut out 3 by 5 inch card, in your words, with blank lines to write an emergency contact by hand. Every box is optional. For adults 18 and over. Not medical advice. |
| `arkhelion-insurance-denial-appeal` | Puts the facts of an insurance denial, in your own words, onto one printable page. Every box is optional. For adults 18 and over. It does not argue or advise. Not medical advice. |
| `arkhelion-pain-diary` | Makes one blank printable page with a front and back body outline to mark by hand, beside dated lines for your own words. Every box is optional. For adults 18 and over. Not medical advice. |
| `arkhelion-past-doctors-list` | Puts the clinicians you give it, with who, when and a note in your words, onto one printable page in your order. Every box is optional. For adults 18 and over. Not medical advice. |
| `arkhelion-printable-symptom-tracker` | Makes one blank tracker sheet to fill in by hand, with a date column and up to six column names you pick. Every box is optional. For adults 18 and over. Not medical advice. |
| `arkhelion-symptom-timeline` | Puts the dates and words you give it onto one printable page, in the order you give them. Every box is optional. For adults 18 and over. Not medical advice. |
| `arkhelion-weekly-symptom-journal` | Puts the words you give it for each day of a week onto one printable page, with a blank space for any day you leave empty. Every box is optional. For adults 18 and over. Not medical advice. |

## Install in Claude Code

Replace PLUGIN with a name from the table:

    claude plugin marketplace add arkhelion-systems-corp/arkhelion-plugins
    claude plugin install PLUGIN@arkhelion

## Your words stay yours

No plugin keeps, logs or sends what you type. Details in PRIVACY.md.

## License

MIT, in LICENSE here and in each plugin's folder.

## More

- CHANGELOG.md: what changed in each version
- SECURITY.md: how to report a security problem privately
- CONTRIBUTING.md: ideas, bugs and pull requests

## Checks

Every plugin passed its own tests and package check before it was copied
here, and the same checks run on every change. To run a package check
again, from this folder:

    python3 -I plugins/PLUGIN/tools/check_package.py
