# The page

Copy this page into one HTML file. A name in double square brackets is a place
for the person's words. Then take out every note between `<!--` and `-->`.

- Both cards hold the same lines, in the same order. The name and phone lines always stay blank.
- Keep each card 3 by 5 inches. If their lines do not fit in it at this size, ask what to shorten. Never make the letters smaller.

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
<title>Emergency Card</title>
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
.cards{display:flex;justify-content:space-between;padding:0 .2in;margin-top:16pt}
.card{width:3in;height:5in;border:1.2pt dashed #2a2723;padding:12pt 14pt 16pt;display:flex;flex-direction:column}
.card .name{font:300 18pt/24pt "Source Serif 4",Georgia,serif;border-bottom:.75pt solid #c4c3c1;margin-bottom:5pt}
.card>p{margin-bottom:4pt}
.card .fill{flex:1 1 0;min-height:0;margin-bottom:8pt}
</style>
</head>
<body>
<div class="page">
<p class="brand">ARKHELION</p>
<h1>Emergency Card</h1>
<p class="first">The same card twice: one for your wallet, folded in half, and one for your bag.</p>
<div class="cards">
<div><p class="label">FOR YOUR WALLET</p>
<div class="card">
<p class="brand">ARKHELION</p>
<p class="name">Emergency Card</p>
<p class="strong">[[first line]]</p>
<p>[[line]]</p><!-- one <p> for each other line; no lines given: take both of these out -->
<div class="fill"><div><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p></div></div>
<p class="label">EMERGENCY CONTACT</p>
<p class="w label">NAME</p>
<p class="w label">PHONE</p>
</div></div>
<div><p class="label">FOR YOUR BAG</p>
<div class="card">
<p class="brand">ARKHELION</p>
<p class="name">Emergency Card</p>
<p class="strong">[[first line]]</p>
<p>[[line]]</p><!-- one <p> for each other line; no lines given: take both of these out -->
<div class="fill"><div><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p><p class="w"></p></div></div>
<p class="label">EMERGENCY CONTACT</p>
<p class="w label">NAME</p>
<p class="w label">PHONE</p>
</div></div>
</div>
<h2 style="margin-top:20pt">Before you cut them out</h2>
<ol>
<li>Write the contact's name and phone on both cards, by hand.</li>
<li>Each card should be 3 by 5 inches. If not, print again at actual size (100%).</li>
<li>Cut along the dashed lines.</li>
<li>Fold one card in half for your wallet. Keep the other in your bag.</li>
<li>Make a new card when anything on it changes.</li>
</ol>
<div class="foot"><b>Your life, connected.</b>Not medical advice. Made by Arkhelion. An AI assistant enters the words you give it.<br>More free pages to print: arkhelion.ai/tools</div>
</div>
</body>
</html>
```
