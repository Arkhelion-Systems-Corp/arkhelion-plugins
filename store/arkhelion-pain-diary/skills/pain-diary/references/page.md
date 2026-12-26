# The page

Copy this page into one HTML file. A name in double square brackets is a place
for the person's words. Then take out every note between `<!--` and `-->`.

- Copy the drawing exactly: it is one half of a body outline, used four times. Never mark, shade or fill it.
- Four blocks on the right, always: one for each label they gave, in order, and a write line for each label they left out.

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
<title>Pain Diary Page</title>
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
.cols{flex:1;display:flex;gap:30pt;min-height:0}
.cols>div:first-child{width:236pt}
.cols>div:last-child{flex:1}
.cap{display:flex;justify-content:space-around;margin-top:8pt}
.block{margin-top:9pt}
.block .w{height:19pt}
.block .date{width:110pt;height:20pt;padding-top:3pt}
.mark{display:flex;gap:10pt;align-items:flex-end;margin-top:8pt}
.mark i{width:12pt;height:12pt;border:.75pt solid #949391;border-radius:2pt}
.mark .w{flex:1;height:14pt}
</style>
</head>
<body>
<div class="page">
<p class="brand">ARKHELION</p>
<h1>Pain Diary Page</h1>
<p class="first">Please read this first. It is one page.</p>
<div class="corner" style="width:2.6in"><p class="label">TITLE</p>
<p>[[title]]</p></div><!-- nothing given: <p class="w"></p> -->
<div class="cols">
<div>
<h2>Where I feel it</h2>
<p class="first">Shade or mark the outline by hand.</p>
<p class="label cap"><span>R &nbsp; FRONT &nbsp; L</span><span>L &nbsp; BACK &nbsp; R</span></p>
<svg viewBox="0 0 126 202" width="236pt" fill="none" stroke="#57524a" stroke-width=".55">
<defs><path id="h" d="M0 0C2.1 0 4.5 0.4 6.2 1.7S8.4 4.8 8.9 6.6S9.3 10.2 9.3 12S9.2 15.5 8.8 17.2S8 20 7.3 21.3S5.7 23 5.3 24S4.9 25.7 4.9 26.6S4.7 28.7 5.1 29.6S6.3 31.5 7.2 32.2S10.8 33.7 12.6 34.3S17.6 35.2 19.8 36.3S22.7 38 23.6 39.4S24.9 43.1 25.2 45S25.5 51.7 25.7 55S26.1 62.3 26.3 66S26.7 74 27 78S27.7 85.3 28 89S28.5 95 28.8 98S29.3 102 29.4 104S29.7 108.7 29.5 111S29.3 114.9 28.6 116.6S27.7 119.3 26.6 119.4S25 118.4 24.6 117.6S24 113.5 23.9 111.5S23.9 106.8 23.8 104.5S23.3 100.2 23.1 98S22.4 92 22.1 89S21.4 81.7 21.1 78S20.6 70.7 20.3 67S19.9 61 19.6 58S19 53.7 18.7 51.5C18.5 53.7 18.2 55.8 18 58S17.5 64 17.3 67S16.9 73 16.9 76S17 82 17.2 85S17.7 90.3 17.8 93S18 97.7 18 100S17.9 106 17.7 109S17.1 117 16.7 121S15.6 129 15.2 133S14.6 139 14.5 142S14.8 148 14.8 151S14.8 157 14.6 160S13.6 168 13 172S11 180.6 10.9 185S11.3 189 11.7 191S13.2 194.3 13.2 196S13.1 198.6 12.2 199.4S10.1 200 9 200S6.9 200 6.2 199.4S5.3 197.3 5.2 196.2S5.5 192.1 5.5 190S5.3 184 5.2 181S4.8 169 4.6 163S4.4 155 4.2 151S3.8 145 3.7 142S3.5 134.7 3.3 131S2.9 123 2.5 119S2.1 112.3 1.4 109S0.5 106 0 104.5"/></defs>
<use href="#h" x="31" y="1"/><use href="#h" transform="translate(31 1) scale(-1 1)"/>
<use href="#h" x="95" y="1"/><use href="#h" transform="translate(95 1) scale(-1 1)"/>
</svg>
<p class="label">MY MARKS</p>
<div class="mark"><i></i><p class="w"></p></div>
<div class="mark"><i></i><p class="w"></p></div>
<div class="mark"><i></i><p class="w"></p></div>
</div>
<div>
<h2>Dated notes</h2>
<p class="first">A date, then a few words.</p>
<div class="block"><p class="strong">[[label]]</p><!-- nothing given: <p class="label">ABOUT</p> and a write line -->
<p class="w date label">DATE</p><p class="w"></p>
<p class="w date label">DATE</p><p class="w"></p></div><!-- four of these blocks in all -->
</div>
</div>
<div class="foot"><b>Your life, connected.</b>Not medical advice. Made by Arkhelion. An AI assistant enters the words you give it.<br>More free pages to print: arkhelion.ai/tools</div>
</div>
</body>
</html>
```
