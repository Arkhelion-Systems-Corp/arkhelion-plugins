# The page

Copy this page into one HTML file. A name in double square brackets is a place
for the person's words. Then take out every note between `<!--` and `-->`.

- If they chose numbers for the days, print DAY 1 to DAY 7 in place of the weekday names.
- Keep all seven days, in this order. A day they skipped keeps its write lines and nothing else.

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
<title>Weekly Symptom Journal</title>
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
.day{flex:1 1 0;display:flex;gap:12pt;margin-top:6pt}
.day>.label{width:78pt;padding-top:2pt}
.day>div{flex:1;display:flex;flex-direction:column}
.day .fill{flex:1 1 0;min-height:0}
</style>
</head>
<body>
<div class="page">
<p class="brand">ARKHELION</p>
<h1>Weekly Symptom Journal</h1>
<p class="first">Please read this first. It is one page.</p>
<div class="corner" style="width:2.1in"><p class="label">WEEK OF</p>
<p>[[week_of]]</p></div><!-- nothing given: <p class="w"></p> -->
<div class="day"><p class="label">MONDAY</p><div><p>[[day_1]]</p><div class="fill"><div><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p></div></div></div></div><!-- each day: nothing given: take its [[ ]] line out, keep the write lines -->
<div class="day"><p class="label">TUESDAY</p><div><p>[[day_2]]</p><div class="fill"><div><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p></div></div></div></div>
<div class="day"><p class="label">WEDNESDAY</p><div><p>[[day_3]]</p><div class="fill"><div><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p></div></div></div></div>
<div class="day"><p class="label">THURSDAY</p><div><p>[[day_4]]</p><div class="fill"><div><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p></div></div></div></div>
<div class="day"><p class="label">FRIDAY</p><div><p>[[day_5]]</p><div class="fill"><div><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p></div></div></div></div>
<div class="day"><p class="label">SATURDAY</p><div><p>[[day_6]]</p><div class="fill"><div><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p></div></div></div></div>
<div class="day"><p class="label">SUNDAY</p><div><p>[[day_7]]</p><div class="fill"><div><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p></div></div></div></div>
<div class="foot"><b>Your life, connected.</b>Not medical advice. Made by Arkhelion. An AI assistant enters the words you give it.<br>Free blank copy to print: arkhelion.ai/tools/diary-pages</div>
</div>
</body>
</html>
```
