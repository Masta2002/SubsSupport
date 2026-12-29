# Changes

The entries come from commits, tags and old packages. Where no release notes exist, the changes were
taken from the code. Entries marked with *(package)* are older than the first git commit (2015-08-24)
and come from published packages, their dates are the build dates.

## 2.2.0 (not released yet)

- New repository layout (`src/`, `setup.py`), pure Python 3, modules are loaded when they are opened
- One entry "SubsSupport" with a start window, or three single entries (can be changed in the settings)
- Settings regrouped, new info screen, switches for the extensions menu
- Every screen shows the keys which can be used there, all screens share one design
- Movie details from TMDB rearranged, pictures are loaded automatically
- TMDB: requests are no longer rejected, the selection no longer jumps, no duplicate titles
- New sharp flags for the subtitle languages, only the needed ones
- DVB player and delay display: dark box behind the texts, readable on every picture
- Clear message for providers without an API key
- Fixes in playback, parsers and search, German translation completed

## 2.1.0 (2026-12-18)

- Clean-up tool for subtitles (hints for the hearing impaired, advertising, tags, overlapping times)
- DVB player: saved delays per channel and event
- Switch between embedded and external subtitles fixed
- Endless loop in the subtitle loader fixed
- Provider MySubs removed, Prijevodi-Online needs an API key
- After the tag, without a new version: settings in `setup.xml`, provider settings translated

## 2.0.0 (2026-10-02)

- All providers tested, repaired or removed
- New providers: Wyzie, JustSubtitles, OpenSubtitles.org, OpenSubtitles (Stremio), Gestdown
- New formats: ASS/SSA, SubViewer, WebVTT
- Best match first, automatic download, better detection of the encoding
- Delay and FPS are saved per video
- Network access no longer blocks the user interface
- Screens scale up to WQHD, translations updated

## 1.8.0_r01 (2025-09-25)

- TMDB search, provider Subf2m

## 1.7.0 (2025-02-21 to 2025-07-13)

- r25 (2025-07-13): Subdl and SubSource updated
- r24 (2025-07-10): old OpenSubtitles.org provider removed
- r21 (2025-06-24): OpenSubtitles2, Novalermora, Subtitlesmora
- r20 (2025-06-18): Foursub, LocalDrive, Sub_Scene_com and Ytssubs added; Edna, Itasa, Moviesubtitles2,
  SerialZone, Subscene, SubtitlesGR and Subtitlist removed
- r12 (2025-02-21): Novalermora, PrijevodiOnline, Subscenebest, SubSource, OpenSubtitlesMora

## 1.5.9 (2023-12-22)

- Merge of the older mirror, GitHub Actions
- Until 2024-01-03 without a new version: six dead providers removed, skins cleaned up, OpenSubtitles2

## 1.5.8 (2020-04-11)

- Downloads run in a separate process and can be cancelled with EXIT
- Full HD skin
- Until 2024-01 without a new version: crash fixes, Dutch and Polish updated

## 1.5.7 (2020-04-11)

- Titulky.com: login and waiting time
- Freeze with "%2F" in file names and several crashes fixed
- Subscene repaired, uses python-requests

## 1.5.6 (2019-01-08)

- New translations: Spanish, Bulgarian, Italian, Arabic, French; Lithuanian and Portuguese updated
- Bitbake recipe, new icons

## 1.5.5 (2017-01-16)

- Full HD skin, Hebrew, more translations (Lithuanian, Estonian, Ukrainian, Portuguese)
- Location of the download history can be set, loading it fixed
- Build with autotools, deb packages

## 1.5.4 (2015-11-05)

- Russian, new menu layout, better error handling

## 1.5.3 (2015-07-14)

- Own file and storage list

## 1.5.2 *(package)*

- 2015-04-07: search by movie hash, "save as" setting, icons for FPS and hearing impaired
- 2015-03-30: Titlovi, provider menu, Podnapisi and Subscene reworked
- 2015-03-25: DVB player with event sync, main menu for the settings, own fonts for regular, italic and bold

## 1.5.1 (2015-03-20) *(package)*

- Status screen for delay and FPS, jump to the previous or next subtitle, key help

## 1.5.0 (2015-03-04) *(package)*

- Download history, download options, context and info screens

## 1.4.x *(package)*

- 1.4.9 (2015-02-04): UTF-16, Polish
- 1.4.8 (2015-01-26): new SRT parser
- 1.4.7 (2015-01-08): messages for failing providers, colours in SRT files
- 1.4.6 (2014-11-17): font colour and transparency fixed
- 1.4.5 (2014-09-11): renderer fixed
- 1.4.4 (2014-09-10): new renderer with background and shadow
- 1.4.3 (2014-09-04): import fixed
- 1.4.2 (2014-09-01): Itasa and SubtitlesGR, the video pauses while the menu is open
- 1.4.0 (2014-08-14): search in a separate process, search history, suggestions, save options, sorting

## 1.3.x *(package)*

- 1.3.1 (2014-06-14): crash in the settings for embedded subtitles fixed
- 1.3.0 (2014-06-10): download in the background, captcha

## 1.2.x *(package)*

- 1.2.5 (2014-05-30): entry in the plugin menu, timeout for providers
- 1.2.0 (2014-04-07): Subscene, search parameters can be edited, settings for embedded subtitles

## 1.0.0 (2014-03-18) *(package)*

- Oldest package found: Edna, OpenSubtitles, Podnapisi, SerialZone, Titulky

## Versions without a trace

No package, tag or commit was found for 1.1.x, 1.2.1 to 1.2.4, 1.4.1, 1.6.x and everything before 1.0.0.

## Parallel version by popking159

[popking159/ssupport](https://github.com/popking159/ssupport) was developed in parallel with its own
version numbers. Parts of it are included here.

- 1.7.0 r4 to r10 (2024-10-07 to 2024-11-09): subscene.best, SubSource, Novalermora, Subdl, Elsubtitle
- 1.7.0 r11 to r22 (2025-02-12 to 2025-06-27): no release notes
- 1.7.0 r23 to r29 (2025-06-28 to 2025-09-10): update check, ASS tags, login tests, settings backup, Subf2m
- 1.8.0 r01 to r10 (2025-09-22 to 2026-06-05): TMDB, ASS/SSA, style menu for the DVB player, Python 3.14,
  SubViewer, Wyzie
