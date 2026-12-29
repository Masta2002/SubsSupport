# PYTHON IMPORTS
from gettext import bindtextdomain, dgettext, gettext, translation
from os.path import join

# ENIGMA IMPORTS
from Components.Language import language
from Tools.Directories import resolveFilename, SCOPE_PLUGINS

PluginLanguageDomain = "SubsSupport"
PLUGINPATH = resolveFilename(SCOPE_PLUGINS, f"Extensions/{PluginLanguageDomain}/")


def localeInit():
	bindtextdomain(PluginLanguageDomain, join(PLUGINPATH, "locale"))


def pluginCatalog():
	# The plugin's own catalogue for the current language ({} without one); gettext caches the file.
	return getattr(translation(PluginLanguageDomain, join(PLUGINPATH, "locale"), fallback=True), "_catalog", {})


def _(txt):
	if not txt:  # gettext("") returns the header of the catalogue
		return txt
	t = dgettext(PluginLanguageDomain, txt)
	if t == txt and txt not in pluginCatalog():
		# Only strings the plugin does not translate fall back to enigma2's catalogue: a translation
		# equal to the English text (German "Action") must not become enigma2's own one ("Aktion").
		t = gettext(txt)
	return t


localeInit()
language.addCallback(localeInit)

__version__ = "2.2.0"


def __getattr__(name):
	# Other plugins (MediaPlayer2, KodiExt) import these names from the package: loaded on first use, not at the start.
	if name == "initSubsSettings":
		from .settings import initSubsSettings
		return initSubsSettings
	if name in ("SubsSupport", "SubsSupportStatus"):
		from . import subtitles
		return getattr(subtitles, name)
	raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
