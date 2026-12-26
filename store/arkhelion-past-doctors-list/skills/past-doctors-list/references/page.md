# The page

Copy this page into one HTML file. A name in double square brackets is a place
for the person's words. Then take out every note between `<!--` and `-->`.

- One table row for each clinician, in the order they gave. A part they left out stays an empty cell.
- After their rows, leave the empty rows in until the table has 12 rows in all.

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
<title>Past Doctors List</title>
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
table{width:100%;border-collapse:collapse;margin-top:4pt}
td{height:25pt;border-bottom:.75pt solid #949391;padding:3pt 8pt 3pt 0;vertical-align:middle}
td:nth-child(1){width:30%;font-weight:600}
td:nth-child(2){width:25%}
.fill{flex-basis:23pt}
</style>
</head>
<body>
<div class="page">
<p class="brand">ARKHELION</p>
<h1>Past Doctors List</h1>
<p class="first">Please read this first. It is one page.</p>
<h2>Clinicians I have seen</h2>
<table>
<tr class="label"><td>WHO</td><td>WHEN</td><td>NOTE</td></tr>
<tr><td>[[who]]</td><td>[[when]]</td><td>[[note]]</td></tr><!-- one row for each clinician -->
<tr><td></td><td></td><td></td></tr><!-- an empty row: repeat until there are 12 rows -->
</table>
<h2>Something else I need to say</h2>
<p>[[something_else]]</p><!-- nothing given: take this line out -->
<div class="fill"><div><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p></div></div>
<div class="foot"><b>Your life, connected.</b>Not medical advice. Made by Arkhelion. An AI assistant enters the words you give it.<br>More free pages to print: arkhelion.ai/tools</div>
</div>
</body>
</html>
```
