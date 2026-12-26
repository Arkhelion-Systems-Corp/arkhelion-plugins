# The page

Copy this page into one HTML file. A name in double square brackets is a place
for the person's words. Then take out every note between `<!--` and `-->`.

- The lines under "Write these by hand, from your letter" always stay blank. Never type a number or a date on them.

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
<title>Insurance Denial Page</title>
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
.row{display:flex;gap:18pt;margin-top:4pt}
.row>div{flex:1}
</style>
</head>
<body>
<div class="page">
<p class="brand">ARKHELION</p>
<h1>Insurance Denial Page</h1>
<p class="first">Please read this first. It is one page.</p>
<div class="main">
<h2>What I am asking for</h2>
<p>[[want]]</p><!-- nothing given: two write lines -->
</div>
<h2>What was denied</h2>
<p>[[denied]]</p><!-- nothing given: two write lines -->
<h2>Key dates</h2>
<p>[[dates]]</p><!-- nothing given: two write lines -->
<h2>What I was told</h2>
<p>[[told]]</p><!-- nothing given: two write lines -->
<h2>What I have sent</h2>
<p>[[sent]]</p><!-- nothing given: two write lines -->
<h2>Something else I need to say</h2>
<p>[[something_else]]</p><!-- nothing given: take this line out -->
<div class="fill"><div><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p></div></div>
<p class="label" style="margin-top:14pt">WRITE THESE BY HAND, FROM YOUR LETTER</p>
<div class="row"><div><p class="w"></p><p class="label">DATE THE DENIAL LETTER CAME</p></div><div><p class="w"></p><p class="label">APPEAL DUE BY (SEE YOUR LETTER)</p></div></div>
<div class="row"><div><p class="w"></p><p class="label">MEMBER NUMBER</p></div><div><p class="w"></p><p class="label">CLAIM NUMBER</p></div><div><p class="w"></p><p class="label">REFERENCE NUMBER</p></div></div>
<div class="foot"><b>Your life, connected.</b>Not medical advice. Made by Arkhelion. An AI assistant enters the words you give it.<br>More free pages to print: arkhelion.ai/tools</div>
</div>
</body>
</html>
```
