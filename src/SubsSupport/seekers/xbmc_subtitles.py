'''
Created on Feb 10, 2014

@author: marko
'''
from importlib import import_module
import os

from .seeker import BaseSeeker, SubtitlesErrors, SubtitlesSearchError
from .utilities import languageTranslate, allLang

from . import _


class XBMCSubtitlesAdapter(BaseSeeker):
    package = None  # folder of the provider
    module = None  # its service.py, see loadModule
    error = None

    @classmethod
    def loadModule(cls):
        """Imports the provider on first use, the classes alone are loaded at the start of enigma2 (settings)."""
        if cls.module is None and cls.error is None:
            try:
                cls.module = import_module(".%s.service" % cls.package, __package__)
            except ImportError as e:  # a missing python package, shown in the provider list
                cls.error = e

    def __init__(self, tmp_path, download_path, settings=None, settings_provider=None, captcha_cb=None, delay_cb=None, message_cb=None):
        self.loadModule()
        assert self.module is not None, 'you have to provide xbmc-subtitles module'
        logo = os.path.join(os.path.dirname(self.module.__file__), 'logo.png')
        BaseSeeker.__init__(self, tmp_path, download_path, settings, settings_provider, logo)
        self.module.captcha_cb = captcha_cb
        self.module.delay_cb = delay_cb
        self.module.message_cb = message_cb
        # xbmc-subtitles module can use maximum of three different languages
        # we will fill default languages from supported langs  in case no languages
        # were provided. If provider has more than 3 supported languages this just
        # gets first three languages in supported_langs list, so most of the time its
        # best to pass languages which will be used for searching
        self.lang1, self.lang2, self.lang3 = self._lang_names(self.supported_langs)

    @staticmethod
    def _lang_names(langs):
        """Names of the first three languages, repeated to fill lang1-lang3 ([a, b] -> [a, b, a])."""
        names = [languageTranslate(lang, 2, 0) for lang in langs[:3]]
        return (names * 3)[:3]

    # settings keys which must be filled in before searching (API keys)
    required_settings = ()

    def test_credentials(self):
        """Checks the configured credentials in a thread, returns a Deferred firing with a message."""
        from twisted.internet import threads

        def check():
            self.module.settings_provider = self.settings_provider
            return self.module.test_credentials()
        return threads.deferToThread(check)

    def _search(self, title, filepath, langs, season, episode, tvshow, year):
        missing = [self.default_settings[key]['label'] for key in self.required_settings if not self.settings_provider.getSetting(key).strip()]
        if missing:
            raise SubtitlesSearchError(SubtitlesErrors.NO_CREDENTIALS_ERROR, _("%s requires: %s") % (self.provider_name, ", ".join(missing)))
        file_original_path = filepath or ""
        title = title or file_original_path
        season = season if season else 0
        episode = episode if episode else 0
        tvshow = tvshow if tvshow else ""
        year = year if year else ""
        if len(langs) > 3:
            self.log.info('more then three languages provided, only first three will be selected')
        if langs:
            lang1, lang2, lang3 = self._lang_names(langs)
        else:
            self.log.info('no languages provided will use default ones')
            lang1, lang2, lang3 = self.lang1, self.lang2, self.lang3
        self.log.info('using langs %s %s %s' % (lang1, lang2, lang3))
        self.module.settings_provider = self.settings_provider
        # Standard output -
        # subtitles list
        # session id (e.g a cookie string, passed on to download_subtitles),
        # message to print back to the user
        # return subtitlesList, "", msg
        subtitles_list, session_id, msg = self.module.search_subtitles(file_original_path, title, tvshow, year, season, episode, set_temp=False, rar=False, lang1=lang1, lang2=lang2, lang3=lang3, stack=None)
        return {'list': subtitles_list, 'session_id': session_id, 'msg': msg}

    def _download(self, subtitles, selected_subtitle, path=None):
        subtitles_list = subtitles['list']
        session_id = subtitles['session_id']
        pos = subtitles_list.index(selected_subtitle)
        zip_subs = os.path.join(self.tmp_path, selected_subtitle['filename'])
        tmp_sub_dir = self.tmp_path
        os.makedirs(tmp_sub_dir, exist_ok=True)
        if path is not None:
            sub_folder = path
        else:
            sub_folder = self.tmp_path
        self.module.settings_provider = self.settings_provider
        # Standard output -
        # True if the file is packed as zip: addon will automatically unpack it.
        # language of subtitles,
        # Name of subtitles file if not packed (or if we unpacked it ourselves)
        # return False, language, subs_file
        compressed, language, filepath = self.module.download_subtitles(subtitles_list, pos, zip_subs, tmp_sub_dir, sub_folder, session_id)
        if compressed is not False:
            if compressed is True or compressed == "":
                compressed = "zip"
            else:
                compressed = filepath
            if not os.path.isfile(filepath):
                filepath = zip_subs
        else:
            if isinstance(sub_folder, bytes):
                sub_folder = sub_folder.decode()
            filepath = os.path.join(sub_folder, filepath)
        return compressed, language, filepath

    def close(self):
        try:
            del self.module.captcha_cb
            del self.module.message_cb
            del self.module.delay_cb
            del self.module.settings_provider
        except Exception:
            pass


class SubtitlecatSeeker(XBMCSubtitlesAdapter):
    id = 'subtitlecat'
    package = 'Subtitlecat'
    provider_name = 'Subtitlecat'
    supported_langs = allLang()
    default_settings = {}


class YtssubsSeeker(XBMCSubtitlesAdapter):
    id = 'ytssubs'
    package = 'Ytssubs'
    provider_name = 'Ytssubs'
    supported_langs = allLang()
    default_settings = {}
    movie_search = True
    tvshow_search = False


class JustsubtitlesSeeker(XBMCSubtitlesAdapter):
    id = 'justsubtitles'
    package = 'Justsubtitles'
    provider_name = 'JustSubtitles'
    supported_langs = ['en', 'ar', 'de', 'it', 'id', 'ja', 'ko']
    default_settings = {}
    movie_search = True
    tvshow_search = False


class LocalDriveSeeker(XBMCSubtitlesAdapter):
    package = 'LocalDrive'
    id = 'localdrive'
    provider_name = 'LocalDrive'
    supported_langs = allLang()
    default_settings = {'LocalSearchPath': {'label': _("Search Path"), 'type': 'directory', 'default': "/media/hdd/subs", 'pos': 0}}


class Subf2mSeeker(XBMCSubtitlesAdapter):
    id = 'subf2m'
    package = 'Subf2m'
    provider_name = 'Subf2m'
    supported_langs = allLang()
    default_settings = {}


class Sub_Scene_comSeeker(XBMCSubtitlesAdapter):
    id = 'sub_scene_com'
    package = 'Sub_Scene_com'
    provider_name = 'Sub_Scene_com'
    supported_langs = allLang()
    default_settings = {}


class SubsourceSeeker(XBMCSubtitlesAdapter):
    id = 'subsource'
    package = 'Subsource'
    provider_name = 'Subsource'
    supported_langs = allLang()
    default_settings = {'SubSource_API_KEY': {'label': _("API key"), 'type': 'password', 'default': '', 'pos': 0}}
    required_settings = ('SubSource_API_KEY',)


class OpenSubtitles2Seeker(XBMCSubtitlesAdapter):
    package = 'OpenSubtitles2'
    id = 'opensubtitles.com'
    provider_name = 'OpenSubtitles.com'
    supported_langs = allLang()
    default_settings = {
        'OpenSubtitles_username': {'label': _("Username"), 'type': 'text', 'default': "", 'pos': 0},
        'OpenSubtitles_password': {'label': _("Password"), 'type': 'password', 'default': "", 'pos': 1},
        'OpenSubtitles_API_KEY': {'label': _("API key"), 'type': 'password', 'default': '', 'pos': 2}
    }
    required_settings = ('OpenSubtitles_API_KEY',)


class SubdlSeeker(XBMCSubtitlesAdapter):
    package = 'Subdl'
    id = 'subdl.com'
    provider_name = 'Subdl'
    supported_langs = allLang()
    default_settings = {'Subdl_API_KEY': {'label': _("API key"), 'type': 'password', 'default': '', 'pos': 0}}
    required_settings = ('Subdl_API_KEY',)


class WyzieSeeker(XBMCSubtitlesAdapter):
    package = 'Wyzie'
    id = 'wyzie'
    provider_name = 'Wyzie Subs'
    supported_langs = allLang()
    default_settings = {'Wyzie_API_KEY': {'label': _("API key"), 'type': 'password', 'default': '', 'pos': 0}}
    required_settings = ('Wyzie_API_KEY',)


class OpenSubtitlesOrgSeeker(XBMCSubtitlesAdapter):
    package = 'OpenSubtitlesOrg'
    id = 'opensubtitles.org'
    provider_name = 'OpenSubtitles.org'
    supported_langs = allLang()
    default_settings = {
        'OpenSubtitlesOrg_username': {'label': _("Username"), 'type': 'text', 'default': "", 'pos': 0},
        'OpenSubtitlesOrg_password': {'label': _("Password"), 'type': 'password', 'default': "", 'pos': 1}
    }


class StremioOSSeeker(XBMCSubtitlesAdapter):
    package = 'StremioOS'
    id = 'opensubtitles.stremio'
    provider_name = 'OpenSubtitles (Stremio)'
    supported_langs = allLang()
    default_settings = {}


class GestdownSeeker(XBMCSubtitlesAdapter):
    package = 'Gestdown'
    id = 'gestdown'
    provider_name = 'Gestdown (Addic7ed)'
    supported_langs = ['en', 'fr', 'de', 'es', 'it', 'pt', 'pt-br', 'nl', 'pl', 'ro', 'el', 'hu', 'cs', 'sk', 'sv', 'da', 'no',
                       'fi', 'tr', 'ru', 'uk', 'bg', 'hr', 'sr', 'sl', 'bs', 'mk', 'ar', 'he', 'fa', 'ca', 'zh', 'ja', 'ko', 'id', 'ms', 'vi', 'th']
    default_settings = {}
    movie_search = False
    tvshow_search = True


class SubtitlesmoraSeeker(XBMCSubtitlesAdapter):
    package = 'Subtitlesmora'
    id = 'archive.org'
    provider_name = 'Subtitlesmora'
    supported_langs = ['ar']
    default_settings = {}
    movie_search = True
    tvshow_search = True


class TitloviSeeker(XBMCSubtitlesAdapter):
    package = 'Titlovi'
    id = 'titlovi'
    provider_name = 'Titlovi'
    supported_langs = ['bs', 'hr', 'en', 'mk', 'sr', 'sl']
    default_settings = {'username': {'label': _("Username"), 'type': 'text', 'default': "", 'pos': 0},
                        'password': {'label': _("Password"), 'type': 'password', 'default': "", 'pos': 1}}
    required_settings = ('username', 'password')
    movie_search = True
    tvshow_search = True


class PrijevodiOnlineSeeker(XBMCSubtitlesAdapter):
    package = 'PrijevodiOnline'
    id = 'prijevodionline'
    provider_name = 'Prijevodi-Online'
    supported_langs = ['bs', 'hr', 'sr', 'mk', 'en']
    # searching works without, downloads need the key
    default_settings = {'PrijevodiOnline_API_KEY': {'label': _("API key"), 'type': 'password', 'default': '', 'pos': 0}}
    movie_search = True
    tvshow_search = True


class MySubsSeeker(XBMCSubtitlesAdapter):
    id = 'mysubs'
    package = 'MySubs'
    provider_name = 'Mysubs'
    supported_langs = allLang()
    default_settings = {}


class TitulkyComSeeker(XBMCSubtitlesAdapter):
    package = 'Titulky'
    id = 'titulky.com'
    provider_name = 'Titulky.com'
    supported_langs = ['sk', 'cs']
    default_settings = {'Titulkyuser': {'label': _("Username"), 'type': 'text', 'default': "", 'pos': 0},
                        'Titulkypass': {'label': _("Password"), 'type': 'password', 'default': "", 'pos': 1}, }


class MoviesubtitlesSeeker(XBMCSubtitlesAdapter):
    id = 'moviesubtitles'
    package = 'Moviesubtitles'
    provider_name = 'Moviesubtitles.org'
    supported_langs = ['en', 'fr', 'de', 'es', 'it', 'pl', 'ru', 'uk', 'hu', 'tr', 'el', 'ar', 'pt-br']
    default_settings = {}
    movie_search = True
    tvshow_search = False


class IndexsubtitleSeeker(XBMCSubtitlesAdapter):
    id = 'indexsubtitle'
    package = 'Indexsubtitle'
    provider_name = 'Indexsubtitle.cc'
    supported_langs = allLang()
    default_settings = {}
