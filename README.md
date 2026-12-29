# <p align="center">SubsSupport Plugin for Enigma2 (E²)</p>

<p align="center">
  <a href="https://github.com/oe-alliance-plugins/SubsSupport"><img alt="Repository size" src="https://img.shields.io/github/repo-size/oe-alliance-plugins/SubsSupport.svg"></a>
  <a href="https://visitorbadge.io/status?path=https://github.com/oe-alliance-plugins/SubsSupport"><img alt="Views" src="https://api.visitorbadge.io/api/visitors?path=https://github.com/oe-alliance-plugins/SubsSupport&label=Views&countColor=blue&style=flat"></a>
  <a href="https://visitorbadge.io/status?path=https://github.com/oe-alliance-plugins/SubsSupport"><img alt="Visitors today" src="https://api.visitorbadge.io/api/daily?path=https://github.com/oe-alliance-plugins/SubsSupport&label=Visitors%20Today&countColor=blue&style=flat"></a>
</p>

---

### 📦 Overview

Improved subtitle support for Enigma2: searches, downloads, shows and syncs subtitles for movies, series, live TV and recordings. Other plugins use it too (e.g. MediaPlayer2, Kodi, IMDb and tmdb).

**Key features**
- **Downloader:** searches about 20 subtitle providers at once, unpacks zip and rar archives and loads the subtitle into the running video
- **DVB player:** shows a subtitle file over a live TV broadcast or a recording, with sync tools; the delay is remembered per channel and event
- **Best match:** results are ranked by how well the release name fits the playing file (group, resolution, source, codec, edition, year, episode), hash matches first
- **Automatic download:** optionally the best match when playback starts and no subtitle was found (Off / Ask / Automatic, with a minimum match)
- **Autoload:** finds `video.srt` and `video.<lang>.srt` next to the video
- **Title search:** suggestions from IMDb or OpenSubtitles.com, TMDB search with poster and details
- **Formats:** SubRip (.srt), MicroDVD and SubViewer (.sub), ASS/SSA, WebVTT (.vtt), with detection of the encoding
- **Clean up:** removes notes for the hearing impaired, speaker names, tags and advertising from a subtitle file
- **Look:** fonts, colours, background, shadow and position; delay, FPS and encoding are remembered per video
- **Machine translation** of the subtitle lines (optional, off by default)

The plugin has one entry *SubsSupport* in the plugin menu and in the extensions menu, it opens a window with *SubsSupport downloader*, *SubsSupport DVB player* and *SubsSupport settings*. The general settings switch to one entry for each of them and choose what the extensions menu shows. All of them can be assigned to a key of the remote control. Searches run in a separate process, so the GUI never blocks.

Package: `enigma2-plugin-extensions-subssupport`

---

<div align="center">
<table>
  <tr>
    <td><b>🏗️ Build</b></td>
    <td>
      <a href="https://github.com/oe-alliance-plugins/SubsSupport/actions/workflows/buildbot.yml"><img alt="Build" src="https://github.com/oe-alliance-plugins/SubsSupport/actions/workflows/buildbot.yml/badge.svg"></a>
      <a href="https://github.com/oe-alliance-plugins/SubsSupport/actions/workflows/compile.yml"><img alt="Compile" src="https://github.com/oe-alliance-plugins/SubsSupport/actions/workflows/compile.yml/badge.svg"></a>
      <br>
      <a href="https://github.com/oe-alliance-plugins/SubsSupport/actions/workflows/pylint.yml"><img alt="Lint" src="https://github.com/oe-alliance-plugins/SubsSupport/actions/workflows/pylint.yml/badge.svg"></a>
      <a href="https://github.com/oe-alliance-plugins/SubsSupport/actions/workflows/ruff.yml"><img alt="Ruff" src="https://github.com/oe-alliance-plugins/SubsSupport/actions/workflows/ruff.yml/badge.svg"></a>
      <a href="https://github.com/oe-alliance-plugins/SubsSupport/actions/workflows/autotag.yml"><img alt="Autotag" src="https://github.com/oe-alliance-plugins/SubsSupport/actions/workflows/autotag.yml/badge.svg"></a>
    </td>
  </tr>
  <tr>
    <td><b>🔍 Code quality</b></td>
    <td>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_SubsSupport"><img alt="Quality Gate" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_SubsSupport&metric=alert_status"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_SubsSupport"><img alt="Reliability" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_SubsSupport&metric=reliability_rating"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_SubsSupport"><img alt="Security" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_SubsSupport&metric=security_rating"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_SubsSupport"><img alt="Maintainability" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_SubsSupport&metric=sqale_rating"></a>
      <br>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_SubsSupport"><img alt="Bugs" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_SubsSupport&metric=bugs"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_SubsSupport"><img alt="Vulnerabilities" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_SubsSupport&metric=vulnerabilities"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_SubsSupport"><img alt="Code smells" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_SubsSupport&metric=code_smells"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_SubsSupport"><img alt="Duplicated lines" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_SubsSupport&metric=duplicated_lines_density"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_SubsSupport"><img alt="Lines of code" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_SubsSupport&metric=ncloc"></a>
    </td>
  </tr>
  <tr>
    <td><b>📦 Releases</b></td>
    <td>
      <a href="https://github.com/oe-alliance-plugins/SubsSupport/tags"><img alt="Latest version" src="https://img.shields.io/github/v/tag/oe-alliance-plugins/SubsSupport?label=Latest%20version&color=darkviolet"></a>
      <a href="https://github.com/oe-alliance-plugins/SubsSupport/releases/latest"><img alt="Release date" src="https://img.shields.io/github/release-date/oe-alliance-plugins/SubsSupport?label=From&color=darkviolet"></a>
      <a href="https://github.com/oe-alliance-plugins/SubsSupport/releases"><img alt="Downloads" src="https://img.shields.io/github/downloads/oe-alliance-plugins/SubsSupport/total.svg?label=Downloads"></a>
    </td>
  </tr>
  <tr>
    <td><b>📈 Activity</b></td>
    <td>
      <a href="https://github.com/oe-alliance-plugins/SubsSupport/commits"><img alt="Last commit" src="https://img.shields.io/github/last-commit/oe-alliance-plugins/SubsSupport"></a>
      <a href="https://github.com/oe-alliance-plugins/SubsSupport/commits"><img alt="Commits per year" src="https://img.shields.io/github/commit-activity/y/oe-alliance-plugins/SubsSupport.svg?label=commits%2Fyear"></a>
      <a href="https://github.com/oe-alliance-plugins/SubsSupport/commits"><img alt="Commits per month" src="https://img.shields.io/github/commit-activity/m/oe-alliance-plugins/SubsSupport.svg?label=commits%2Fmonth"></a>
      <a href="https://github.com/oe-alliance-plugins/SubsSupport/commits"><img alt="Commits per week" src="https://img.shields.io/github/commit-activity/w/oe-alliance-plugins/SubsSupport.svg?label=commits%2Fweek"></a>
      <a href="https://github.com/oe-alliance-plugins/SubsSupport/graphs/contributors"><img alt="Contributors" src="https://img.shields.io/github/contributors/oe-alliance-plugins/SubsSupport?style=flat"></a>
    </td>
  </tr>
  <tr>
    <td><b>🤝 Community</b></td>
    <td>
      <a href="https://github.com/oe-alliance-plugins/SubsSupport/stargazers"><img alt="Stars" src="https://img.shields.io/github/stars/oe-alliance-plugins/SubsSupport?style=flat"></a>
      <a href="https://github.com/oe-alliance-plugins/SubsSupport/forks"><img alt="Forks" src="https://img.shields.io/github/forks/oe-alliance-plugins/SubsSupport?style=flat"></a>
      <a href="https://github.com/oe-alliance-plugins/SubsSupport/issues"><img alt="Issues" src="https://img.shields.io/github/issues/oe-alliance-plugins/SubsSupport?color=blue&style=flat"></a>
      <a href="https://github.com/oe-alliance-plugins/SubsSupport/pulls"><img alt="Pull requests welcome" src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat"></a>
    </td>
  </tr>
  <tr>
    <td><b>🧾 Project</b></td>
    <td>
      <a href="LICENSE.txt"><img alt="License GPLv2" src="https://img.shields.io/badge/License-GPLv2-blue.svg"></a>
      <img alt="Platform Enigma2" src="https://img.shields.io/badge/Platform-Enigma2-orange.svg">
      <a href="https://python.org"><img alt="Python 3" src="https://img.shields.io/badge/Python-3.x-darkviolet.svg?style=flat"></a>
      <img alt="Top language" src="https://img.shields.io/github/languages/top/oe-alliance-plugins/SubsSupport?style=flat">
      <img alt="Architectures" src="https://img.shields.io/badge/arch-ARM%20%7C%20MIPS-lightgrey.svg">
    </td>
  </tr>
</table>
<a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_SubsSupport"><img alt="SonarQube Cloud" src="https://sonarcloud.io/images/project_badges/sonarcloud-light.svg"></a>
</div>

---

### 🌐 Subtitle providers

| **Provider** | **Content** | **Needs** |
| --- | --- | --- |
| OpenSubtitles.com | movies, tv | free API key, username/password optional (more downloads) |
| Subdl | movies, tv | free API key |
| Subsource | movies, tv | free API key (profile page) |
| Wyzie Subs | movies, tv | free API key |
| OpenSubtitles.org | movies, tv | login optional, without VIP downloads come from the website (daily limit) |
| OpenSubtitles (Stremio) | movies, tv | - |
| Gestdown (Addic7ed) | tv | - |
| JustSubtitles | movies (en, ar, de, it, id, ja, ko) | - |
| Titlovi | movies, tv (bs, hr, en, mk, sr, sl) | titlovi.com account |
| Titulky.com | movies, tv (cs, sk) | login optional, a captcha after the daily limit |
| Prijevodi-Online | movies, tv (bs, hr, sr, mk, en) | searching free, downloads need an API key ("API pristup" subscription, paid subtitles cost tokens) |
| Indexsubtitle.cc, Subf2m, Sub_Scene_com, Subtitlecat | movies, tv | - |
| Moviesubtitles.org, Ytssubs | movies | - |
| Subtitlesmora | movies, some episodes (ar) | - |
| LocalDrive | subtitles in the search path and next to the video | - |

API keys and logins are entered in *SubsSupport settings* > *Providers* or in the downloader: BLUE (Settings) > provider settings. YELLOW there tests the login.

---

### 📖 How to use

**📥 Downloader**

| **Button**    | **Action**        | **Description**                                                      |
|:-------------:| ------------------| ---------------------------------------------------------------------|
| 🔴 **RED**    | Update            | edit title, year, season/episode and languages of the search         |
| 🟢 **GREEN**  | Search            | search all enabled providers                                         |
| 🟡 **YELLOW** | History           | list of the downloaded subtitles                                     |
| 🔵 **BLUE**   | Settings          | search and provider settings (API keys, logins, Test login)          |
| ⚙️ **MENU**   | Context menu      | details of the selected subtitle incl. match score                   |
| ℹ️ **INFO**   | Event info        | TMDB info for the current event (tmdb plugin or the own TMDB search) |
| 🆗 **OK**     | Download          | download the selected subtitle and load it                           |
| ❌ **EXIT**   | Back              | cancel the search or close the screen                                |

**📺 DVB player**

| **Button**             | **Action**        | **Description**                                         |
|:----------------------:| ------------------| --------------------------------------------------------|
| 🔴 **RED**             | Subtitle picker   | jump to any line, CH+/CH- first/last line               |
| 🟡 **YELLOW**          | Event sync        | sync the subtitle to the current event                  |
| 🔵 **BLUE**            | FPS               | change the subtitle FPS                                 |
| 🆗 **OK**              | Status            | show/hide the status panel                              |
| ⬅️ ➡️ **LEFT/RIGHT**   | Previous/Next     | previous/next subtitle line                             |
| ⬆️ ⬇️ **UP/DOWN**      | Restart           | restart the current subtitle line                       |
| ⏪ ⏩ **PREV/NEXT**     | -/+ 1 minute      | short press: 1 minute, long press: enter the minutes    |
| ⏯️ **PLAY/PAUSE**      | Pause/Resume      | pause or resume the subtitles                           |
| ⚙️ **MENU**            | Style             | subtitle style settings, applied live                   |
| ℹ️ **INFO**            | Help              | shows all keys                                          |
| ❌ **EXIT**            | Exit              | close the player (with confirmation)                    |

---

### 🛠️ Installation

On openATV and the other OE-Alliance images the plugin is in the feed:

```
opkg update
opkg install enigma2-plugin-extensions-subssupport
```

Runtime packages (installed with the plugin):

- python3-requests, python3-beautifulsoup4 (providers)
- python3-rarfile and unrar (rar archives)
- python3-twisted-web, python3-pyopenssl, python3-service-identity (HTTPS in the GUI: TMDB, suggestions, translation)
- optional: python3-charset-normalizer (or python3-chardet) for the encoding detection

---

### 🧪 Tests

```
cd test
python3 -m unittest discover -p "test_*.py"
```

Tests against the live provider sites only run with `SUBSSUPPORT_LIVE=1`.

---

### 🌍 Translations

The texts are in `src/SubsSupport/locale/<lang>.po`. `updatepot.sh` in the same folder regenerates `SubsSupport.pot` and merges it into every language. New texts show up in English until someone translates them.

---

### 🏷️ Releases

The version is only set in `src/SubsSupport/__init__.py` (`__version__`). Raise it: after the push to main the commit is tagged with the version. All versions are listed in [CHANGES.md](CHANGES.md).

---

### 📜 License Information [![License: GPL v2](https://img.shields.io/badge/License-GPLv2-blue.svg)](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html)

This is free software; you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the Free Software Foundation

This plugin is released under GPLv2. See [LICENSE](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html) for full details.

---

### 🙏 Credits

**🧑‍💻 Author**
- Original idea and created by [**mx3L**](https://github.com/mx3L/subssupport)

**🤝 Contributors**
- [**OE-Alliance**](https://github.com/oe-alliance) / [**openATV Team**](https://www.opena.tv): Python 3 port and maintenance
- [**popking159**](https://github.com/popking159/ssupport): new providers, ASS parser, DVB player features, SRT clean up

**Special thanks**
- [flag-icons](https://github.com/lipis/flag-icons) (MIT) for the flags
- All contributors and testers
- Open source community
- Enigma2 developers

---

### 🤝 Contributing & Contact

SubsSupport is created by users for users and we welcome every contribution. There are no highly paid developers. There are only users who have seen a problem and done their best to fix it. This means SubsSupport will always need the contributions of users like you. How can you get involved?

For questions or feedback, feel free and please open an issue or contribute with a Pull Request!

Pull requests are very welcome for:
- **Coding:** Developers can help by fixing a bug, adding new features, Integration improvements, Feature enhancements
- **Localization:** Translate into your native language.
- **Helping users:** Our support process relies on enthusiastic contributors like you to help others.

Your contribution is very welcome! Follow these steps:

1. 🍴 Fork this repository
2. 🔄 Create a branch for your feature
3. 💻 Make your changes
4. ✅ Commit using conventional messages
5. 📤 Push to your branch
6. 🔍 Open a Pull Request

Enjoy and help us improve it today. :)

### 🚨 Disclaimer

The project author is not responsible for how this software is used by others. It is not intended to be used for accessing or distributing copyrighted materials without authorization.
Users are solely responsible for determining the legality of their actions.

This repository has no control over the streams, links, or the legality of the content provided by the different hosts (including all mirror sites). It is the end user's responsibility to ensure the legal use of these streams, and we strongly recommend verifying that the content complies with all applicable laws, including copyright laws and regulations of your country's jurisdiction before use.

---

### 🤝 Contributing Details

For detailed contributing guidelines including testing procedures and AI policy, please see [CONTRIBUTING.md](https://github.com/oe-alliance-plugins/.github/blob/main/docs/CONTRIBUTING.md).

---

⭐️ If you find this plugin useful, please give it a star on GitHub!
Thanks! ❤️ 💞 💖 ❤️‍🔥 💗
