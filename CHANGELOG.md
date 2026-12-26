# Changelog

All notable changes to these plugins are listed here, newest first.
Versions follow semantic versioning (major.minor.patch).

## Store edition 0.2.0

- New `store/` folder: ten plugins for Claude's plugin directory, with no program inside. They count their versions by themselves, from 0.2.0. Claude fills in the page itself and gives you a PDF, or a page to open and print.
- US Letter or A4.
- Emergency Card: if a line asks people to wait before they call for help, Claude says to check it with your doctor before it makes the card, not after. It also says to fold the wallet card in half.

## 0.1.2

- Appointment Page: a full visit, with every box filled, fits on one page more often. The space between list items closes up a little before a page is refused.
- Doctor Questions: a question can be up to 160 characters (was 100).
- Printable Symptom Tracker: a column name can be up to 30 characters (was 18).
- Insurance Denial Page: whole dates such as April 14 2026 and 04-14-2026 are taken as typed. Long numbers are still refused.
- Symptom Timeline: if you ask for date order, Claude puts the rows in order and shows you the list first.
- If you ask for advice or a letter, Claude helps in chat as usual and keeps it apart from the page. The page still holds only words you gave or picked.
- Pain Diary and Printable Symptom Tracker: the footer now says "More free pages to print", because the site has no blank copy of these two.
- Each listing is described in the words people search for, and links to the matching free page on arkhelion.ai.
- Each README shows a sample of the page it makes.
- Insurance Denial Page: when there is room, the last box keeps lines to write on under your typed words.
- Emergency Card: the page tells you the size to check for before you cut. If a line asks people not to call for help, Claude suggests checking it with your doctor.
- Every icon is drawn larger, so it can be read at small sizes.
- No plugin takes words from an uploaded file. If you attach one, Claude asks you to type or paste the parts you want.
- Accommodation Request Page: Claude no longer mentions other free pages when it hands you yours.
- Each plugin's own tests use plainer sample text. What they check is the same.

## 0.1.1

- Each skill's description now tells Claude to offer the page alongside advice in chat, so the page gets made when it would help, not only when someone says "PDF".
- Clearer lines between look-alike pages (Appointment Page and Doctor Questions, Weekly Symptom Journal and Printable Symptom Tracker).
- More search words in each listing.
- No change to what any page prints.

## 0.1.0

First public release of ten plugins:

- Accommodation Request Page
- Appointment Page
- Doctor Questions Page
- Emergency Card
- Insurance Denial Page
- Pain Diary Page
- Past Doctors List
- Printable Symptom Tracker
- Symptom Timeline
- Weekly Symptom Journal
