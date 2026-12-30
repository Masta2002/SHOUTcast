

# <p align="center">SHOUTcast Plugin for Enigma2 (E²)</p>

<p align="center">
  <a href="https://github.com/oe-alliance-plugins/SHOUTcast"><img alt="Repository size" src="https://img.shields.io/github/repo-size/oe-alliance-plugins/SHOUTcast.svg"></a>
  <a href="https://visitorbadge.io/status?path=https://github.com/oe-alliance-plugins/SHOUTcast"><img alt="Views" src="https://api.visitorbadge.io/api/visitors?path=https://github.com/oe-alliance-plugins/SHOUTcast&label=Views&countColor=blue&style=flat"></a>
  <a href="https://visitorbadge.io/status?path=https://github.com/oe-alliance-plugins/SHOUTcast"><img alt="Visitors today" src="https://api.visitorbadge.io/api/daily?path=https://github.com/oe-alliance-plugins/SHOUTcast&label=Visitors%20Today&countColor=blue&style=flat"></a>
</p>

---

### 📦 Overview

A client to listen and record SHOUTcast internet radio.

**Key features**
- **Genres, the top 500 stations and search** of shoutcast.com, with the current title and the number of listeners of every station. The search also finds stations that are playing an artist or a title now.
- **Favorites** for stations, streams and genres, sorted into groups. One of them can be played when the plugin is opened.
- **Cover** for the current title, also in the full height of the screen, otherwise the logo of the station, and a **screen saver** that shows only title, station and cover.
- Works without the API too: when api.shoutcast.com does not answer or refuses the key, the lists come from the website directory.shoutcast.com.
- **Recording** with streamripper: one file per title or everything in one file.
- **Picture in Picture:** listen to the radio and watch TV on receivers with two video decoders.
- One skin for HD, FHD and WQHD, scaled by Enigma2.

**Keys**
- Green: genres, yellow: stations, blue: favorites, red: start or stop a recording
- MENU: settings, search, groups and everything else, INFO: about the plugin
- EXIT: leave a group of the favorites, otherwise close the plugin

The favorites are stored in `/etc/enigma2/SHOUTcast.favorites`. Files of older versions can still be used.

**For skinners**

The screens are `SHOUTcastWidget`, `SHOUTcastSetup`, `SHOUTcastAbout`, `SHOUTcastScreensaver`, `SHOUTcastLargeCover` and `SHOUTcastLCDScreen` (display). The parameter `SHOUTcastListItem` sets the list: font size of genres and groups, font size of stations, row height of genres, row height of stations, line height of stations, position of the second and third line, line height of genres.

Package: `enigma2-plugin-extensions-shoutcast`

---

<div align="center">
<table>
  <tr>
    <td><b>🏗️ Build</b></td>
    <td>
      <a href="https://github.com/oe-alliance-plugins/SHOUTcast/actions/workflows/buildbot.yml"><img alt="Build" src="https://github.com/oe-alliance-plugins/SHOUTcast/actions/workflows/buildbot.yml/badge.svg"></a>
      <a href="https://github.com/oe-alliance-plugins/SHOUTcast/actions/workflows/compile.yml"><img alt="Compile" src="https://github.com/oe-alliance-plugins/SHOUTcast/actions/workflows/compile.yml/badge.svg"></a>
      <br>
      <a href="https://github.com/oe-alliance-plugins/SHOUTcast/actions/workflows/pylint.yml"><img alt="Lint" src="https://github.com/oe-alliance-plugins/SHOUTcast/actions/workflows/pylint.yml/badge.svg"></a>
      <a href="https://github.com/oe-alliance-plugins/SHOUTcast/actions/workflows/ruff.yml"><img alt="Ruff" src="https://github.com/oe-alliance-plugins/SHOUTcast/actions/workflows/ruff.yml/badge.svg"></a>
      <a href="https://github.com/oe-alliance-plugins/SHOUTcast/actions/workflows/autotag.yml"><img alt="Autotag" src="https://github.com/oe-alliance-plugins/SHOUTcast/actions/workflows/autotag.yml/badge.svg"></a>
    </td>
  </tr>
  <tr>
    <td><b>🔍 Code quality</b></td>
    <td>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_SHOUTcast"><img alt="Quality Gate" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_SHOUTcast&metric=alert_status"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_SHOUTcast"><img alt="Reliability" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_SHOUTcast&metric=reliability_rating"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_SHOUTcast"><img alt="Security" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_SHOUTcast&metric=security_rating"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_SHOUTcast"><img alt="Maintainability" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_SHOUTcast&metric=sqale_rating"></a>
      <br>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_SHOUTcast"><img alt="Bugs" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_SHOUTcast&metric=bugs"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_SHOUTcast"><img alt="Vulnerabilities" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_SHOUTcast&metric=vulnerabilities"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_SHOUTcast"><img alt="Code smells" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_SHOUTcast&metric=code_smells"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_SHOUTcast"><img alt="Duplicated lines" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_SHOUTcast&metric=duplicated_lines_density"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_SHOUTcast"><img alt="Lines of code" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_SHOUTcast&metric=ncloc"></a>
    </td>
  </tr>
  <tr>
    <td><b>📦 Releases</b></td>
    <td>
      <a href="https://github.com/oe-alliance-plugins/SHOUTcast/tags"><img alt="Latest version" src="https://img.shields.io/github/v/tag/oe-alliance-plugins/SHOUTcast?label=Latest%20version&color=darkviolet"></a>
      <a href="https://github.com/oe-alliance-plugins/SHOUTcast/releases/latest"><img alt="Release date" src="https://img.shields.io/github/release-date/oe-alliance-plugins/SHOUTcast?label=From&color=darkviolet"></a>
    </td>
  </tr>
  <tr>
    <td><b>📈 Activity</b></td>
    <td>
      <a href="https://github.com/oe-alliance-plugins/SHOUTcast/commits"><img alt="Last commit" src="https://img.shields.io/github/last-commit/oe-alliance-plugins/SHOUTcast"></a>
      <a href="https://github.com/oe-alliance-plugins/SHOUTcast/commits"><img alt="Commits per year" src="https://img.shields.io/github/commit-activity/y/oe-alliance-plugins/SHOUTcast.svg?label=commits%2Fyear"></a>
      <a href="https://github.com/oe-alliance-plugins/SHOUTcast/commits"><img alt="Commits per month" src="https://img.shields.io/github/commit-activity/m/oe-alliance-plugins/SHOUTcast.svg?label=commits%2Fmonth"></a>
      <a href="https://github.com/oe-alliance-plugins/SHOUTcast/graphs/contributors"><img alt="Contributors" src="https://img.shields.io/github/contributors/oe-alliance-plugins/SHOUTcast?style=flat"></a>
    </td>
  </tr>
  <tr>
    <td><b>🤝 Community</b></td>
    <td>
      <a href="https://github.com/oe-alliance-plugins/SHOUTcast/stargazers"><img alt="Stars" src="https://img.shields.io/github/stars/oe-alliance-plugins/SHOUTcast?style=flat"></a>
      <a href="https://github.com/oe-alliance-plugins/SHOUTcast/forks"><img alt="Forks" src="https://img.shields.io/github/forks/oe-alliance-plugins/SHOUTcast?style=flat"></a>
      <a href="https://github.com/oe-alliance-plugins/SHOUTcast/issues"><img alt="Issues" src="https://img.shields.io/github/issues/oe-alliance-plugins/SHOUTcast?color=blue&style=flat"></a>
      <a href="https://github.com/oe-alliance-plugins/SHOUTcast/pulls"><img alt="Pull requests welcome" src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat"></a>
    </td>
  </tr>
  <tr>
    <td><b>🧾 Project</b></td>
    <td>
      <a href="LICENSE.txt"><img alt="License CC BY-NC-SA 3.0" src="https://img.shields.io/badge/License-CC%20BY--NC--SA%203.0-lightgrey.svg"></a>
      <img alt="Platform Enigma2" src="https://img.shields.io/badge/Platform-Enigma2-orange.svg">
      <a href="https://python.org"><img alt="Python 3" src="https://img.shields.io/badge/Python-3.x-darkviolet.svg?style=flat"></a>
    </td>
  </tr>
</table>
<a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_SHOUTcast"><img alt="SonarQube Cloud" src="https://sonarcloud.io/images/project_badges/sonarcloud-light.svg"></a>
</div>

---

### 📜 License Information [![License: CC BY-NC-SA 3.0](https://img.shields.io/badge/License-CC%20BY--NC--SA%203.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc-sa/3.0/)

This plugin is NOT free software. It is open source and licensed under the Creative Commons Attribution-NonCommercial-ShareAlike 3.0 Unported License.

This plugin is released under CC BY-NC-SA 3.0. See [LICENSE](LICENSE.txt) for full details.

---

### 🙏 Credits

**🧑‍💻 Author**
- Original idea and created by **Dr.Best**

**Special thanks**
- OpenPLi team, Dima73 and Stan for many fixes
- All contributors and testers
- Open source community
- Enigma2 developers

---

### 🤝 Contributing & Contact

SHOUTcast is created by users for users and we welcome every contribution. There are no highly paid developers. There are only users who have seen a problem and done their best to fix it. This means SHOUTcast will always need the contributions of users like you. How can you get involved?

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
