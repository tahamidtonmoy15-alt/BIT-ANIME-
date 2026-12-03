'use strict';
const fs = require('node:fs');
const path = require('node:path');

const htmlPath = process.argv[2];
const gradlePath = process.argv[3];
if (!htmlPath || !gradlePath) throw new Error('Usage: node ci/v107-premium-patch.js <index.html> <build.gradle>');

const css = fs.readFileSync(path.join(__dirname, 'v107-premium.css'), 'utf8');
const motion = fs.readFileSync(path.join(__dirname, 'v107-motion.js'), 'utf8');

let html = fs.readFileSync(htmlPath, 'utf8');
if (!html.includes('id="bitanimeV107PremiumFinish"')) {
  const marker = '  </style>\n  <script id="bitanimeV99">';
  if (!html.includes(marker)) throw new Error('Could not find the style insertion point in index.html');
  const styleBlock = '  </style>\n  <style id="bitanimeV107PremiumFinish">\n' +
    css + '\n  </style>\n  <script id="bitanimeV99">';
  html = html.replace(marker, styleBlock);
}
if (!html.includes('id="bitanimeV107MotionController"')) {
  const closing = '</body>\n</html>';
  if (!html.endsWith(closing)) throw new Error('Could not find final body close in index.html');
  html = html.slice(0, -closing.length) +
    '  <script id="bitanimeV107MotionController">\n' + motion +
    '\n  </script>\n' + closing;
}
html = html.replace(
  '<title>BitAnime.pro v105.0 — True Aspect Fit Hero • Zero Zoom</title>',
  '<title>BitAnime.pro v107.0 — Obsidian Cinema Edition</title>'
);
html = html.replace('>v105.0</span>', '>v107.0</span>');
html = html.replace('version: "105.0"', 'version: "107.0"');
fs.writeFileSync(htmlPath, html, 'utf8');

let gradle = fs.readFileSync(gradlePath, 'utf8');
gradle = gradle.replace(/versionCode\s+\d+/, 'versionCode 107');
gradle = gradle.replace(/versionName\s+"[^"]+"/, 'versionName "107.0"');
if (!/versionCode\s+107/.test(gradle) || !/versionName\s+"107\.0"/.test(gradle)) {
  throw new Error('Could not update Android version to 107.0');
}
fs.writeFileSync(gradlePath, gradle, 'utf8');
console.log('Applied BitAnime v107.0 visual and loading refinements.');
