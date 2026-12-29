try:
    from .. import _
except ImportError:  # searchsubs.py runs the seekers in its own process, without enigma2, LANGUAGE is the one of enigma2
    from gettext import translation
    from os.path import abspath, dirname, join
    _ = translation("SubsSupport", join(dirname(dirname(abspath(__file__))), "locale"), fallback=True).gettext

from .seeker import SubtitlesDownloadError, SubtitlesErrors, SubtitlesSearchError  # noqa: E402, F401
from .xbmc_subtitles import GestdownSeeker, IndexsubtitleSeeker, JustsubtitlesSeeker, LocalDriveSeeker, MoviesubtitlesSeeker, OpenSubtitles2Seeker, OpenSubtitlesOrgSeeker, PrijevodiOnlineSeeker, StremioOSSeeker, Sub_Scene_comSeeker, SubdlSeeker, Subf2mSeeker, SubsourceSeeker, SubtitlecatSeeker, SubtitlesmoraSeeker, TitloviSeeker, TitulkyComSeeker, WyzieSeeker, YtssubsSeeker  # noqa: E402

# my-subs.co / my-subs.net are down (Cloudflare 522 since 12/2026), add MySubsSeeker again when they are back
SUBTITLES_SEEKERS = [
    LocalDriveSeeker,
    SubsourceSeeker,
    SubdlSeeker,
    OpenSubtitles2Seeker,
    WyzieSeeker,
    OpenSubtitlesOrgSeeker,
    StremioOSSeeker,
    GestdownSeeker,
    SubtitlesmoraSeeker,
    YtssubsSeeker,
    JustsubtitlesSeeker,
    IndexsubtitleSeeker,
    MoviesubtitlesSeeker,
    SubtitlecatSeeker,
    Sub_Scene_comSeeker,
    Subf2mSeeker,
    TitulkyComSeeker,
    TitloviSeeker,
    PrijevodiOnlineSeeker,
]
