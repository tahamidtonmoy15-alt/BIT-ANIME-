#!/usr/bin/env python3
from pathlib import Path
import re
import sys

root = Path.cwd()
index = root / "android/app/src/main/assets/public/index.html"
gradle = root / "android/app/build.gradle"
html = index.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    count = html.count(old)
    if count != 1:
        raise SystemExit(label + ": expected one source match, found " + str(count))
    html = html.replace(old, new, 1)

# 1) Isolate old contaminated poster caches.
once('const BLOB_DB_NAME = "bitanime_poster_blobs_v1";',
     'const BLOB_DB_NAME = "bitanime_poster_blobs_v2";', "poster database")
key_start = html.index("function canonicalKey(")
key_end = html.index("function getRemoteCandidates", key_start)
key_block = html[key_start:key_end]
key_block, n = re.subn(r'return [^\n]*idPart[^\n]*_460[^\n]*;', 'return idPart + "_460_strict124";', key_block, count=1)
if n != 1:
    raise SystemExit("poster cache key migration failed")
html = html[:key_start] + key_block + html[key_end:]

# 2) Remote candidates are accepted only for their own anime and own season.
start = html.index("      function getRemoteCandidates(anime, seasonIdx = 0) {")
end = html.index("\n      // 1. SYNCHRONOUS Public API:", start)
remote = r'''      function getRemoteCandidates(anime, seasonIdx = 0) {
        const sIdx = Math.max(0, Number(seasonIdx) || 0);
        const entry = findManifestEntry(anime);
        const out = [];
        const norm = (u) => upgradeToHdPosterUrl(String(u || "")).replace(/l\.(jpg|webp)$/i, ".$1");
        const ownedByOtherAnime = (url) => {
          const target = norm(url);
          const entries = POSTER_MANIFEST && POSTER_MANIFEST.entries ? POSTER_MANIFEST.entries : {};
          for (const other of Object.values(entries)) {
            if (entry && other === entry) continue;
            const urls = [];
            (other && other.poster && other.poster.urls || []).forEach(u => urls.push(u));
            (other && other.seasons || []).forEach(s => (s && s.urls || []).forEach(u => urls.push(u)));
            if (urls.some(u => norm(u) === target)) return true;
          }
          return false;
        };
        const add = (u) => {
          const hd = upgradeToHdPosterUrl(u);
          if (!hd || !isAllowListedUrl(hd) || out.includes(hd) || ownedByOtherAnime(hd)) return;
          if (sIdx > 0) {
            const s0 = get(anime, 0);
            if (norm(hd) === norm(s0 && s0.src)) return;
            for (let i = 0; i < (anime.seasons || []).length; i++) {
              if (i === sIdx) continue;
              const otherUrl = anime.seasons[i] && anime.seasons[i].poster;
              if (otherUrl && norm(hd) === norm(otherUrl)) return;
            }
          }
          out.push(hd);
        };
        const cKey = canonicalKey(anime, sIdx);
        if (resolvedUrlMem.has(cKey)) add(resolvedUrlMem.get(cKey));
        if (entry) {
          if (sIdx === 0) (entry.poster && entry.poster.urls || []).forEach(add);
          else {
            const seasonEntry = entry.seasons && entry.seasons[sIdx];
            if (seasonEntry && Array.isArray(seasonEntry.urls)) seasonEntry.urls.forEach(add);
          }
        }
        const season = anime && anime.seasons && anime.seasons[sIdx];
        if (season && season.poster) add(season.poster);
        if (sIdx === 0) {
          if (anime.altPoster) add(anime.altPoster);
          if (typeof posterCache !== "undefined" && posterCache[anime.title]) add(posterCache[anime.title]);
        }
        return out;
      }
'''
html = html[:start] + remote + html[end:]

# 3) Every season gets a unique labelled fallback, never Season 1 art.
season_label = '(sIdx === 0 ? anime.title : (anime.title + " - " + ((anime.seasons && anime.seasons[sIdx] && anime.seasons[sIdx].name) || ("Season " + (sIdx + 1)))))'
html = html.replace('makeDeterministicFallbackSvg(anime.title, color, anime.categoryShort || "ANIME")',
                    'makeDeterministicFallbackSvg(' + season_label + ', color, anime.categoryShort || "ANIME")', 2)
once('if (anime.customPoster && !isInvalidOrPlaceholderPoster(anime.customPoster)) {\n          stateMem.set(anime.id, "custom");',
     'if (sIdx === 0 && anime.customPoster && !isInvalidOrPlaceholderPoster(anime.customPoster)) {\n          stateMem.set(anime.id, "custom");', "custom poster season scope in get")
once('if (anime.customPoster && !isInvalidOrPlaceholderPoster(anime.customPoster)) {\n          queue.push({ src: anime.customPoster, kind: "custom" });',
     'if (sIdx === 0 && anime.customPoster && !isInvalidOrPlaceholderPoster(anime.customPoster)) {\n          queue.push({ src: anime.customPoster, kind: "custom" });', "custom poster season scope in mount")

get_start = html.index("      function get(animeOrId, seasonIdx = 0) {")
get_end = html.index("\n      function getByTitle", get_start)
get_block = html[get_start:get_end]
get_block, n = re.subn(r'\n        if \(sIdx > 0\) \{\n          const s0 = get\(anime, 0\);[\s\S]*?\n        \}\n', '\n', get_block, count=1)
if n != 1:
    raise SystemExit("Season-1 fallback in PosterService.get not found")
html = html[:get_start] + get_block + html[get_end:]

mount_start = html.index("      function mount(imgEl, animeOrId, seasonIdx = 0, opts = {}) {")
mount_end = html.index("\n      function ", mount_start + 20)
mount_block = html[mount_start:mount_end]
mount_block, n1 = re.subn(r'\n          if \(sIdx > 0 && !queue\.length\) \{\n            const s0 = get\(anime, 0\);[\s\S]*?\n          \}\n', '\n', mount_block, count=1)
mount_block, n2 = re.subn(r'\n          if \(sIdx > 0\) \{\n            const s0 = get\(anime, 0\);[\s\S]*?\n          \}\n', '\n', mount_block, count=1)
if n1 != 1 or n2 != 1:
    raise SystemExit("Season-1 fallback in PosterService.mount not found")
html = html[:mount_start] + mount_block + html[mount_end:]

# 4) Season poster completion must only paint the matching season image.
once('''          const imSidx = Number(im.dataset.psSeasonIdx || 0);
          if (im.closest("#seasonTabs") && imSidx !== sIdx) return;''',
     '''          const imSidx = Number(im.dataset.psSeasonIdx || 0);
          if (imSidx !== sIdx) return;''', "season-specific DOM update")

# 5) Replace global anime poster updater with strict anime+season filtering.
start = html.index("    function updatePosterInDom(animeId, url, opts = {}) {")
end = html.index("\n    function queuePostersForList", start)
updater = r'''    function updatePosterInDom(animeId, url, opts = {}) {
      const anime = typeof animeList !== "undefined" ? animeList.find(x => x && x.id === animeId) : null;
      if (!anime || !url || isInvalidOrPlaceholderPoster(url)) return;
      const hd = upgradeToHdPosterUrl(url);
      const sIdx = opts && opts.fromSeasonIdx != null ? Number(opts.fromSeasonIdx) : 0;
      document.querySelectorAll(".poster-wrap img, [data-ps-anime-id]").forEach(img => {
        const owner = img.dataset.psAnimeId || (img.closest("[data-anime-id]") && img.closest("[data-anime-id]").dataset.animeId) || "";
        if (String(owner) !== String(animeId)) return;
        if (Number(img.dataset.psSeasonIdx || 0) !== sIdx) return;
        if (img.src !== hd) img.src = hd;
      });
      if (typeof currentDetailAnimeId !== "undefined" &&
          String(currentDetailAnimeId) === String(animeId) &&
          (Number(anime.activeSeasonIndex) || 0) === sIdx) {
        const detail = document.getElementById("detailPosterImg");
        if (detail && Number(detail.dataset.psSeasonIdx || 0) === sIdx && detail.src !== hd) detail.src = hd;
      }
    }
'''
html = html[:start] + updater + html[end:]

# 6) Season matching: exact IDs first, otherwise unique title+year+format match only.
start = html.index("    function matchSeasonToGraphNode(season, sIdx, graphNodes, usedPosters) {")
end = html.index("\n    const v90VerifiedUrlCache", start)
matcher = r'''    function matchSeasonToGraphNode(season, sIdx, graphNodes, usedPosters) {
      if (!Array.isArray(graphNodes) || !graphNodes.length || !season) return null;
      const aniId = Number(season.anilistId || 0);
      const malId = Number(season.malId || 0);
      if (aniId || malId) {
        const exact = graphNodes.find(n =>
          (aniId && Number(n.id) === aniId) || (malId && Number(n.malId) === malId)
        );
        if (exact && exact.poster && !usedPosters.has(exact.poster)) return exact;
      }
      const title = normalizeTitle(season.fullLabel || season.label || season.name || "");
      const words = title.split(" ").filter(w => w.length >= 4 &&
        !["season", "part", "movie", "film", "the", "and", "from"].includes(w));
      const year = Number(season.year) || 0;
      const format = String(season.format || "").toUpperCase();
      const titleMatches = graphNodes.filter(n => {
        if (!n.poster || usedPosters.has(n.poster)) return false;
        if (year && Number(n.year) !== year) return false;
        if (format && String(n.format || "").toUpperCase() !== format) return false;
        const candidate = normalizeTitle((n.titleEn || "") + " " + (n.titleRo || ""));
        const candidateWords = candidate.split(" ");
        return words.length >= 2 && words.filter(w => candidateWords.includes(w)).length >= Math.max(2, Math.ceil(words.length * 0.8));
      });
      if (titleMatches.length === 1) return titleMatches[0];
      const eps = Number(season.episodeCount) || 0;
      if (!year || !eps) return null;
      const metadataMatches = graphNodes.filter(n => n.poster && !usedPosters.has(n.poster) &&
        Number(n.year) === year && Number(n.episodes) === eps &&
        (!format || String(n.format || "").toUpperCase() === format));
      return metadataMatches.length === 1 ? metadataMatches[0] : null;
    }
'''
html = html[:start] + matcher + html[end:]

# 7) No positional watch-history merge; old history follows an exact AniList/MAL ID or full title.
once('const WO_PERSIST_CACHE_KEY = "bitanime_v314_wo_cache";',
     'const WO_PERSIST_CACHE_KEY = "bitanime_v315_strict_wo_cache";', "watch-order cache namespace")
old_prev = '''          const prev = oldSeasons.find(os =>
            normalizeTitle(os.name) === normalizeTitle(node.name) ||
            normalizeTitle(os.fullLabel || "") === normalizeTitle(node.label || "")
          ) || (idx < oldSeasons.length ? oldSeasons[idx] : null);'''
new_prev = '''          const nodeAniId = Number(node.anilistId || node.id) || 0;
          const nodeMalId = Number(node.malId) || 0;
          const nodeFull = normalizeTitle(node.label || node.fullTitle || node.name || "");
          const prev = oldSeasons.find(os => {
            if (nodeAniId && Number(os.anilistId) === nodeAniId) return true;
            if (nodeMalId && Number(os.malId) === nodeMalId) return true;
            return !!nodeFull && normalizeTitle(os.fullLabel || "") === nodeFull;
          }) || null;'''
once(old_prev, new_prev, "remove positional season merge")

# 8) Poster for a later season is accepted only from the exact graph node or exact-ID previous season.
poster_start = html.index("poster: (() => {", html.index("const nodeAniId = Number(node.anilistId || node.id) || 0;"))
poster_end = html.index("              })(),", poster_start) + len("              })(),")
poster_fn = r'''              poster: (() => {
                const nodeId = Number(node.anilistId || node.id) || 0;
                const exactPrev = prev && nodeId > 0 && Number(prev.anilistId) === nodeId;
                const nodePoster = (nodeId > 0 && node.poster && !isInvalidOrPlaceholderPoster(node.poster) &&
                  !String(node.poster).startsWith("data:image/svg")) ? upgradeToHdPosterUrl(node.poster) : "";
                const oldPoster = (exactPrev && prev.poster && !isInvalidOrPlaceholderPoster(prev.poster) &&
                  !String(prev.poster).startsWith("data:image/svg")) ?
                  (String(prev.poster).startsWith("data:") ? prev.poster : upgradeToHdPosterUrl(prev.poster)) : "";
                const rootPoster = upgradeToHdPosterUrl((woEntries[0] && woEntries[0].poster) ||
                  posterCache[anime.title] || KNOWN_POSTERS[anime.title] || "");
                if (idx === 0) return nodePoster || oldPoster || rootPoster;
                const chosen = nodePoster || oldPoster;
                if (!chosen || (rootPoster && chosen === rootPoster)) return "";
                if (woEntries.some((item, position) => position !== idx &&
                    upgradeToHdPosterUrl(item && item.poster || "") === chosen)) return "";
                return chosen;
              })(),'''
html = html[:poster_start] + poster_fn + html[poster_end:]

# 9) Do not inject hand-curated items into the live graph by year/format only.
curated_start = html.find("        const curatedCheck = getCuratedWatchOrder(q);")
if curated_start >= 0:
    curated_end = html.find("        const sorted = rawList", curated_start)
    if curated_end < 0:
        raise SystemExit("curated watch-order merge end not found")
    html = html[:curated_start] + html[curated_end:]

# 10) Strict root-title selection; popularity and format must not rescue a weak title match.
exact_block = re.compile(r'(?m)^([ \t]*)const exOk = [^\n]+;\n\1if \(exOk\) bestRoot = mEx;')
def strict_exact_replace(match):
    indent = match.group(1)
    return (
        indent + 'const exNorm = normalizeTitle(q);\n' +
        indent + 'const exactName = normalizeTitle(mEx.title?.english || "") === exNorm ||\n' +
        indent + '  normalizeTitle(mEx.title?.romaji || "") === exNorm;\n' +
        indent + 'const exOk = exactName || (qToksEx.length >= 2 && exHits >= Math.ceil(qToksEx.length * 0.85));\n' +
        indent + 'if (exOk) bestRoot = mEx;'
    )
html, exact_count = exact_block.subn(strict_exact_replace, html, count=1)
if exact_count != 1:
    print("Source variant: kept its current exact-ID title guard; final root gate will validate title identity.")
old_score = '''                if (qWords.length >= 3 && ratio < 0.45) return -1;
                if (qWords.length >= 1 && hits === 0) return -1;
                return Math.round(ratio * 500) + (isReleasedAnimeNode(m) ? 40 : 0) + (m.format === "TV" ? 20 : 0) + Math.min(15, Math.log10(Math.max(10, Number(m.popularity) || 10)) * 3);'''
new_score = '''                if (qWords.length >= 2 && (hits < 2 || ratio < 0.80)) return -1;
                if (qWords.length === 1 && tEn !== normQ && tRo !== normQ) return -1;
                return Math.round(ratio * 700) + (isReleasedAnimeNode(m) ? 20 : 0) + (m.format === "TV" ? 10 : 0);'''
if old_score in html:
    html = html.replace(old_score, new_score, 1)
elif "ratio < 0.80" not in html:
    print("Source variant: root candidate scorer retained; final root gate remains active.")
# Validate watch-order root against the selected anime title/aliases before accepting the graph.
root_text_match = re.search(r'(?m)^([ \t]*)const _woText = woEntries\.map\(x\s*=>.*?\.toLowerCase\(\);', html)
if not root_text_match:
    raise SystemExit("Watch-order root validation insertion point not found")
root_indent = root_text_match.group(1)
root_guard_lines = [
    'const _woRoot = woEntries[0] || {};',
    'const _woRootText = String(_woRoot.label || _woRoot.fullTitle || _woRoot.name || _woRoot.romaji || "");',
    'const _woRootNorm = normalizeTitle(_woRootText);',
    'const _animeNames = [anime.title || "", anime.romaji || "", anime.englishTitle || ""]',
    '  .concat(Array.isArray(anime.altTitles) ? anime.altTitles : [])',
    '  .map(x => normalizeTitle(x)).filter(Boolean);',
    'const _animeWordLists = _animeNames.map(x => x.split(" ").filter(w => w.length >= 2));',
    'const _rootWordSet = new Set(_woRootNorm.split(" "));',
    'const _rootIdentityOk = _animeNames.includes(_woRootNorm) ||',
    '  _animeWordLists.some(words => words.length >= 2 &&',
    '    words.filter(w => _rootWordSet.has(w)).length >= Math.ceil(words.length * 0.85));',
    'if (!_rootIdentityOk) woEntries = null;'
]
root_guard = "\n".join(root_indent + line for line in root_guard_lines)
html = html[:root_text_match.end()] + "\n" + root_guard + html[root_text_match.end():]
old_threshold = 'if ((_woHits / _chkTokens.length) < 0.40) {'
if old_threshold in html:
    html = html.replace(old_threshold, 'if ((_woHits / _chkTokens.length) < 0.85) {', 1)
# 11) Clear old watch-order cache and mark the data schema as repaired.
once('''          if (Number(localStorage.getItem(SCHEMA_KEY) || 0) < 122) {''',
     '''          if (Number(localStorage.getItem(SCHEMA_KEY) || 0) < 124) {''', "poster schema migration")
once('''            localStorage.setItem(SCHEMA_KEY, "122");''',
     '''            if (Array.isArray(animeList)) {
              let repaired = false;
              const globalSeen = new Set();
              for (const a of animeList) {
                if (!a || !Array.isArray(a.seasons)) continue;
                const rootUrl = String(a.seasons[0] && a.seasons[0].poster || a.altPoster || posterCache[a.title] || "");
                const normUrl = u => upgradeToHdPosterUrl(String(u || "")).replace(/l\\.(jpg|webp)$/i, ".$1");
                const seen = new Set(rootUrl ? [normUrl(rootUrl)] : []);
                a.seasons.forEach((season, seasonIndex) => {
                  if (!season || seasonIndex === 0 || !season.poster || String(season.poster).startsWith("data:")) return;
                  const url = normUrl(season.poster);
                  if (!url || seen.has(url) || globalSeen.has(url)) { season.poster = ""; repaired = true; }
                  else { seen.add(url); globalSeen.add(url); }
                });
                a._woVer = 0;
                a._woSyncedAt = 0;
              }
              if (repaired && typeof saveState === "function") saveState();
            }
            localStorage.removeItem("bitanime_v314_wo_cache");
            localStorage.removeItem("bitanime_v313_healed");
            localStorage.setItem(SCHEMA_KEY, "124");''', "poster cache repair migration")

html = html.replace("BitAnime Pro v122.2 · Instant 3-Lane PosterService",
                    "BitAnime Pro v122.4 · Strict Official Season Poster + Watch Order")
index.write_text(html, encoding="utf-8")

gradle_text = gradle.read_text(encoding="utf-8")
gradle_text, n1 = re.subn(r"versionCode\s+\d+", "versionCode 135", gradle_text, count=1)
gradle_text, n2 = re.subn(r'versionName\s+"[^"]+"', 'versionName "122.4"', gradle_text, count=1)
if n1 != 1 or n2 != 1:
    raise SystemExit("Android version patch failed")
gradle.write_text(gradle_text, encoding="utf-8")
print("Applied v122.4 strict official poster and watch-order patch.")
