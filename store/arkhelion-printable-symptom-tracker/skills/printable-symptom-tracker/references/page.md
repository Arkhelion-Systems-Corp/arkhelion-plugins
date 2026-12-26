# The page

Copy this page into one HTML file. A name in double square brackets is a place
for the person's words. Then take out every note between `<!--` and `-->`.

- One header cell for each column name they gave, after Date. With no names, use six empty header cells for names written by hand.
- Give every row the same number of cells as the header. Keep 24 empty rows. Never fill one in.

A line to write on by hand is `<p class="w"></p>`. The empty lines inside
`<div class="fill">` stretch to the end of the page by themselves: leave
them all in.

For A4 paper, change `size:Letter` to `size:A4`, `width:8.5in` to
`width:210mm` and `min-height:10.99in` to `min-height:296.5mm`.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Tracker</title>
<style>
@page{size:Letter;margin:0}
*{box-sizing:border-box}
html{color-scheme:light}
body{margin:0;background:#fff;color:#2a2723;font:12pt/15pt "Source Sans 3","Helvetica Neue",Arial,sans-serif}
.page{position:relative;width:8.5in;min-height:10.99in;margin:0 auto;padding:.72in .75in 1.04in;display:flex;flex-direction:column}
p,ul,ol,h1,h2{margin:0;padding:0}
.brand{font:8.5pt/12pt Menlo,Consolas,monospace;letter-spacing:.26em}
h1{font:300 29pt/34pt "Source Serif 4",Georgia,"Times New Roman",serif;letter-spacing:-.02em;padding:4pt 0 3pt}
.first{color:#57524a}
h2{font:300 16pt/20pt "Source Serif 4",Georgia,"Times New Roman",serif;margin:12pt 0 2pt}
.label{font-size:8.5pt;line-height:12pt;letter-spacing:.14em;color:#57524a;font-weight:600}
.corner{position:absolute;top:.72in;right:.75in;width:2.55in}
.main{border:1pt solid #949391;border-radius:9pt;padding:7pt 12pt 10pt;margin:16pt -12pt 2pt}
.main h2{margin-top:0}
.main p,.strong{font-weight:600}
ul,ol{padding-left:16pt}
.w{height:22pt;border-bottom:.75pt solid #949391}
.fill{flex:1 0 44pt;position:relative}
.fill>div{position:absolute;inset:0;overflow:hidden}
.foot{position:absolute;left:.75in;right:.75in;bottom:.5in;border-top:.75pt solid #c4c3c1;padding-top:5pt;font-size:9.5pt;line-height:12pt;color:#57524a}
.foot b{float:right;font:300 11pt/20pt "Source Serif 4",Georgia,serif}
.tight{font-size:10.5pt;line-height:13pt}
.tight h2{margin-top:8pt;font-size:14pt;line-height:18pt}
.tight .w{height:19pt}
table{width:100%;border-collapse:collapse;table-layout:fixed}
th{font-weight:600;text-align:left;vertical-align:bottom;padding:3pt 5pt;height:24pt;border-top:1.2pt solid #2a2723;border-bottom:1.2pt solid #2a2723;overflow-wrap:anywhere}
td{height:22pt;border-bottom:.75pt solid #949391}
th+th,td+td{border-left:.75pt solid #c4c3c1}
.sheet{margin-top:14pt}
</style>
</head>
<body>
<div class="page">
<p class="brand">ARKHELION</p>
<h1>[[title]]</h1><!-- nothing given: Symptom Tracker -->
<p class="first">Please read this first. It is one page.</p>
<div class="sheet"><table>
<tr><th>Date</th><th>[[column name]]</th></tr><!-- one <th> for each name -->
<tr><td></td><td></td></tr><!-- an empty row: 24 in all -->
</table></div>
<div class="foot"><b>Your life, connected.</b>Not medical advice. Made by Arkhelion. An AI assistant enters the words you give it.<br>More free pages to print: arkhelion.ai/tools</div>
</div>
</body>
</html>
```
