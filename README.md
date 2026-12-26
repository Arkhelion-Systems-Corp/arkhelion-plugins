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
| `arkhelion-accommodation-letter` | Your own words for an accommodation letter for work or school, on one printable page, with blank signature and date lines. Hand the accommodation request to HR, a manager, a teacher or a disability office. For adults 18 and over. Not medical advice. |
| `arkhelion-appointment-page` | Get ready for a doctor appointment. Give your symptoms, what changed and what you want to ask, and get one printable page for your doctor visit, in your own words. Good for a new doctor or a second opinion. For adults 18 and over. Not medical advice. |
| `arkhelion-doctor-questions` | Your questions to ask the doctor, on one printable page, in your order, with blank lines to write each answer. Good for the things to ask a doctor that you do not want to forget at your next doctor appointment. For adults 18 and over. Not medical advice. |
| `arkhelion-emergency-card` | A medical emergency card for your wallet, 3 by 5 inches, to print and cut out. It holds up to six short lines in your own words, with blank lines to add an emergency contact by hand. For adults 18 and over. Not medical advice. |
| `arkhelion-insurance-denial-appeal` | Health insurance claim denied? Put the facts of the insurance denial on one printable page, in your own words, to keep beside you on a call or while you write an insurance appeal letter. It does not argue or advise. For adults 18 and over. Not medical advice. |
| `arkhelion-pain-diary` | A blank pain diary and body pain chart to print. Shade where it hurts on a front and back body outline, and write on the dated lines beside it. A paper pain log for chronic pain or a flare, with no 0 to 10 scale. For adults 18 and over. Not medical advice. |
| `arkhelion-past-doctors-list` | Every doctor you have seen, on one printable page: who, when and a note in your own words, in your order. Keep it by you for medical history forms, a new specialist or a second opinion. For adults 18 and over. Not medical advice. |
| `arkhelion-printable-symptom-tracker` | A blank symptom log to print and fill in by hand, with a date column and up to six columns you name. Use it as a daily symptom tracker, a food and symptom diary or a headache log. For adults 18 and over. Not medical advice. |
| `arkhelion-symptom-timeline` | Your symptoms by date, on one printable page: a medical history timeline for a new doctor, a specialist or a second opinion. It keeps your dates and words as you give them, in your order. For adults 18 and over. Not medical advice. |
| `arkhelion-weekly-symptom-journal` | A one week symptom diary on one printable page. Give a few words about each day and it lays out all seven, with blank space for any day you skip. A simple health journal to look back on or show a doctor. For adults 18 and over. Not medical advice. |

## Install in Claude Code

Replace PLUGIN with a name from the table:

    claude plugin marketplace add arkhelion-systems-corp/arkhelion-plugins
    claude plugin install PLUGIN@arkhelion

## The folders in store

`store/` holds the same plugins as they appear in Claude's plugin
directory: written instructions and an empty page, with no program
inside. They are built from the folders in `plugins/`, so please suggest
changes there.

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
