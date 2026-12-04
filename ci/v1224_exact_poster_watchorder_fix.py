#!/usr/bin/env python3
from pathlib import Path
import re

H = Path("android/app/src/main/assets/public/index.html")
G = Path("android/app/build.gradle")
B = Path("tools/build-posters.mjs")

def once(text, old, new, label):
    n = text.count(old)
    if n == 0:
        if new in text: return text
        raise SystemExit("[v122.4] Missing " + label)
    if n != 1: raise SystemExit("[v122.4] Ambiguous " + label + ": " + str(n))
    return text.replace(old, new, 1)

h = H.read_text(encoding="utf-8")

# Stop duplicate-library merging from transferring root/movie art to a season.
h = once(h, '''            if (existingSeason) {
              const mergedEps = new Set([...(existingSeason.watchedEpisodes || []), ...(ds.watchedEpisodes || [])]);
              existingSeason.watchedEpisodes = Array.from(mergedEps).sort((a, b) => a - b);
              if (!existingSeason.poster && ds.poster) existingSeason.poster = ds.poster;
            } else {
              primary.seasons.push({
                ...ds,
                name: targetName,
                poster: ds.poster || dup.customPoster || posterCache[dup.title] || ""
              });
            }
''', '''            if (existingSeason) {
              // Preserve episode ticks; never borrow another entry's artwork by index/name alone.
              const mergedEps = new Set([...(existingSeason.watchedEpisodes || []), ...(ds.watchedEpisodes || [])]);
              existingSeason.watchedEpisodes = Array.from(mergedEps).sort((a, b) => a - b);
              const sameProvider =
                (Number(existingSeason.anilistId || 0) > 0 && Number(existingSeason.anilistId) === Number(ds.anilistId || 0)) ||
                (Number(existingSeason.malId || 0) > 0 && Number(existingSeason.malId) === Number(ds.malId || 0));
              const incomingLabels = [ds.fullLabel, ds.romaji, ds.name].filter(Boolean).map(normalizeTitle);
              const sameExactTitle = incomingLabels.includes(normalizeTitle(existingSeason.fullLabel || existingSeason.name || ""));
              const manualPoster = ds.userCreated === true && ds.poster &&
                (ds.posterSource === "custom" || ds.customPoster === ds.poster);
              if (!existingSeason.poster && manualPoster) {
                existingSeason.poster = ds.poster;
                existingSeason.posterVerified = false;
                existingSeason.posterSource = "custom";
              } else if (!existingSeason.poster && sameProvider && sameExactTitle && ds.posterVerified === true) {
                existingSeason.poster = ds.poster;
                existingSeason.posterVerified = true;
              }
            } else {
              const manualPoster = ds.userCreated === true && ds.poster &&
                (ds.posterSource === "custom" || ds.customPoster === ds.poster);
              primary.seasons.push({
                ...ds, name: targetName,
                poster: manualPoster ? ds.poster : "",
                posterVerified: false,
                posterSource: manualPoster ? "custom" : "unverified"
              });
            }
''', "season artwork merge")

# Canonicalize only exact aliases and numbered-season suffixes. Movies/specials retain their own title identity.
start = h.find("    function getFranchiseCanonicalKey(rawTitle) {")
end = h.find("\\n    const BLOCKED_TITLES_NORM", start)
if start < 0 or end < 0: raise SystemExit("[v122.4] Missing franchise identity function")
h = h[:start] + '''    function getFranchiseCanonicalKey(rawTitle) {
      const norm = normalizeTitle(rawTitle);
      if (!norm) return "";
      const base = norm
        .replace(/\\\\b(?:the )?final season\\\\b.*$/g, "")
        .replace(/\\\\bthe final chapters\\\\b.*$/g, "")
        .replace(/\\\\b(season|part|cour)\\\\s*\\\\d+(?:\\\\s+part\\\\s*\\\\d+)?(?:\\\\s+of\\\\s+\\\\d+)?\\\\b.*$/g, "")
        .replace(/\\\\b\\\\d+(st|nd|rd|th)\\\\s+season\\\\b.*$/g, "")
        .replace(/[\\\\s:—-]+$/g, "").trim();
      const lookup = base || norm;
      const alias = FRANCHISE_ALIAS_MAP.find(entry =>
        (entry.patterns || []).some(pattern => normalizeTitle(pattern) === lookup)
      );
      return alias ? normalizeTitle(alias.key) : lookup;
    }
''' + h[end:]

# Clear poisoned poster/Watch Order caches once, while preserving uploaded artwork and watch progress.
h = once(h, 'const BLOB_DB_NAME = "bitanime_poster_blobs_v6";',
         'const BLOB_DB_NAME = "bitanime_poster_blobs_v7";', "poster DB version")
h = once(h, 'if (Number(localStorage.getItem(SCHEMA_KEY) || 0) < 127) {',
         'if (Number(localStorage.getItem(SCHEMA_KEY) || 0) < 128) {', "poster schema migration")
h = once(h, '''                  delete a.altPoster;
                  if (Array.isArray(a.seasons)) {
                    a.seasons.forEach((s) => {
                      if (s) { delete s.poster; delete s.posterVerified; }
                    });
                  }
''', '''                  delete a.altPoster;
                  if (Array.isArray(a.seasons)) {
                    a.seasons.forEach((s) => {
                      if (!s) return;
                      const keepUserPoster = s.userCreated === true && s.poster &&
                        (s.posterSource === "custom" || s.customPoster === s.poster);
                      if (!keepUserPoster) {
                        delete s.poster;
                        delete s.posterVerified;
                        s.posterSource = "unverified";
                      }
                    });
                  }
''', "stale poster cleanup")
h = once(h, 'localStorage.setItem(SCHEMA_KEY, "127");',
         'localStorage.setItem(SCHEMA_KEY, "128");', "poster schema target")

# URL fingerprint ignores AniList CDN size variants, preventing same art in different resolutions being reused.
finger = '''    function v90PosterFingerprint(url) {
      try {
        const u = new URL(String(url || ""));
        u.pathname = u.pathname.replace(/\\\\/cover\\\\/(small|medium|large|extraLarge)\\\\//i, "/cover/");
        u.search = ""; u.hash = "";
        return u.hostname.toLowerCase() + u.pathname.toLowerCase();
      } catch (_) {
        return String(url || "").trim().toLowerCase().replace(/[?&](width|quality|format)=[^&]+/g, "");
      }
    }

'''
marker = "    function v90BuildS0UrlSet(anime) {\\n"
if "function v90PosterFingerprint(url)" not in h:
    if marker not in h: raise SystemExit("[v122.4] Missing season poster set")
    h = h.replace(marker, finger + marker, 1)
h = once(h, '''        set.add(r.trim());
        set.add(hd);
        set.add(hd.replace(/l\\\\.(jpg|webp)$/i, ".$1"));
''', '''        set.add(r.trim());
        set.add(hd);
        set.add(hd.replace(/l\\\\.(jpg|webp)$/i, ".$1"));
        set.add(v90PosterFingerprint(r));
        set.add(v90PosterFingerprint(hd));
''', "root artwork fingerprint")
h = once(h, '''      if (s0UrlSet.has(u) || s0UrlSet.has(hd) || s0UrlSet.has(noL)) return true;
''', '''      if (s0UrlSet.has(u) || s0UrlSet.has(hd) || s0UrlSet.has(noL) ||
          s0UrlSet.has(v90PosterFingerprint(u)) || s0UrlSet.has(v90PosterFingerprint(hd))) return true;
''', "root-season duplicate guard")
h = once(h, '        const isDupSibling = idx > 0 && p && seenCheck.has(p);',
         '        const pFingerprint = p ? v90PosterFingerprint(p) : "";\\n        const isDupSibling = idx > 0 && pFingerprint && seenCheck.has(pFingerprint);',
         "sibling duplicate check")
h = once(h, '          seenCheck.add(p);',
         '          seenCheck.add(pFingerprint);', "sibling poster set")
h = once(h, '          seenCheck.add(s.poster);',
         '          seenCheck.add(v90PosterFingerprint(s.poster));', "season poster set")

# Bump persistent Watch Order cache; old cached rows must not be reused.
h = once(h, 'const needsUpgrade = !anime._woVer || anime._woVer < 341;',
         'const needsUpgrade = !anime._woVer || anime._woVer < 342;', "watch-order schema check")
h = h.replace('anime._woVer = 341;', 'anime._woVer = 342')
h = once(h, 'const WO_PERSIST_CACHE_KEY = "bitanime_v341_verified_wo_cache";',
         'const WO_PERSIST_CACHE_KEY = "bitanime_v342_exact_franchise_cache";', "watch-order cache key")

# The chronological Watch Order may list films/specials, but duplicate provider artwork is never shown twice.
old = '''            year: item.year === 9999 ? (item.status === "NOT_YET_RELEASED" ? "TBA" : "") : item.year
          }));
        watchOrderLiveCache.set(cacheKey, sorted);
'''
new = '''            year: item.year === 9999 ? (item.status === "NOT_YET_RELEASED" ? "TBA" : "") : item.year
          }));
        const usedWatchOrderArtwork = new Set();
        sorted.forEach((node) => {
          if (!node.poster) return;
          const fp = v90PosterFingerprint(node.poster);
          if (usedWatchOrderArtwork.has(fp)) {
            node.poster = "";
            node.posterDuplicate = true;
          } else usedWatchOrderArtwork.add(fp);
        });
        watchOrderLiveCache.set(cacheKey, sorted);
'''
h = once(h, old, new, "Watch Order duplicate artwork")
h = h.replace("v122.3", "v122.4")
H.write_text(h, encoding="utf-8")

# Ensure root metadata carries synonyms so exact aliases are not rejected after their ID was resolved.
b = BUILDER.read_text(encoding="utf-8")
b = b.replace("title{romaji english}\\n", "title{romaji english} synonyms\\n")
b = b.replace('version: "122.3"', 'version: "122.4"')
b = b.replace('version: "122.2"', 'version: "122.4"')
BUILDER.write_text(b, encoding="utf-8")

g = GRADLE.read_text(encoding="utf-8")
g = re.sub(r'versionCode\\s+\\d+', "versionCode 135", g, count=1)
g = re.sub(r'versionName\\s+"[^"]+"', 'versionName "122.4"', g, count=1)
GRADLE.write_text(g, encoding="utf-8")

print("[poster-fix] BitAnime v122.4 / Build 135 patch applied.")
