# The config entries of the plugin. This module is loaded at the start of enigma2 (setup.xml and OpenWebif
# need the entries), so it must not import screens, providers, twisted.web or requests at the top.
from os import listdir
from os.path import basename, dirname, isdir, join, splitext
from re import search
from xml.etree.ElementTree import parse as parse_xml

from twisted.internet import reactor

from enigma import addFont, eEnv

from Components.config import KEY_ASCII, KEY_BACKSPACE, KEY_DELETE, KEY_TIMEOUT, ConfigDirectory, ConfigInteger, ConfigOnOff, ConfigPassword, ConfigSelection, ConfigSubsection, ConfigText, ConfigYesNo, NoSave, config, getConfigListEntry
from Components.Language import language
from Tools.Directories import SCOPE_SKIN, fileExists, resolveFilename

from . import _
from .cleanup import DEFAULT_OPTIONS
from .seekers import SUBTITLES_SEEKERS
from .seekers.utilities import N_

try:
	from enigma import getFontFaces
	from skin import onReload as skinOnReload
except ImportError:  # OpenViX needs a restart for another skin
	skinOnReload = None

# Encodings of Python, see https://docs.python.org/3/library/codecs.html#standard-encodings
# Common encodings for all languages
ALL_LANGUAGES_ENCODINGS = ['utf-8', 'utf-16']

# other encodings, sorted according usage
CENTRAL_EASTERN_EUROPE_ENCODINGS = ['windows-1250', 'iso-8859-2', 'maclatin2', 'IBM852']
WESTERN_EUROPE_ENCODINGS = ['windows-1252', 'iso-8859-15', 'macroman', 'ibm1140', 'IBM850']
RUSSIAN_ENCODINGS = ['windows-1251', 'cyrillic', 'maccyrillic', 'koi8_r', 'IBM866']
ARABIC_ENCODINGS = ['windows-1256', 'iso-8859-6', 'IBM864']
TURKISH_ENCODINGS = ['windows-1254', 'iso-8859-9', 'latin5', 'macturkish', 'ibm1026', 'IBM857']
GREEK_ENCODINGS = ['windows-1253', 'iso-8859-7', 'macgreek']
HEBREW_ENCODINGS = ['windows-1255', 'iso-8859-8', 'IBM862']

ENCODINGS = {N_("Central and Eastern Europe"): CENTRAL_EASTERN_EUROPE_ENCODINGS,
			N_("Western Europe"): WESTERN_EUROPE_ENCODINGS,
			N_("Russia"): RUSSIAN_ENCODINGS,
			N_("Arabic"): ARABIC_ENCODINGS,
			N_("Turkish"): TURKISH_ENCODINGS,
			N_("Greek"): GREEK_ENCODINGS,
			N_("Hebrew"): HEBREW_ENCODINGS}

FONTS = {}  # font name: file path ("" for the built-in Regular)


def getFonts():
	global FONTS
	if len(FONTS) > 0:
		return FONTS.keys()

	fontExts = (".ttf", ".otf")
	fontDir = eEnv.resolve("${datadir}/fonts/")
	print('[getFonts] fontDir: %s' % fontDir)
	allFonts = []
	if isdir(fontDir):
		for font in listdir(fontDir):
			fontPath = join(fontDir, font)
			if isdir(fontPath):
				allFonts.extend(join(fontPath, f) for f in listdir(fontPath) if f.lower().endswith(fontExts))
			elif font.lower().endswith(fontExts):
				allFonts.append(fontPath)

	skinFiles = ["skin_default.xml", "skin_subtitles.xml", "skin_user.xml"]
	fonts = {}
	for skinFile in skinFiles:
		skinPath = resolveFilename(SCOPE_SKIN, skinFile)
		if fileExists(skinPath):
			try:
				skin = parse_xml(skinPath).getroot()
			except Exception as e:
				print(e)
				continue
			for c in skin.findall("fonts"):
				for font in c.findall("font"):
					get_attr = font.attrib.get
					filename = get_attr("filename", "")
					name = get_attr("name", "Regular")
					fonts[filename] = name
					print('[getFonts] find font %s in %s' % (name, skinFile))

	for fontFilepath in allFonts:
		fontFilename = basename(fontFilepath)
		if fontFilename in fonts:  # already added by the skin
			FONTS[fonts[fontFilename]] = fontFilepath
			continue
		fontName = splitext(fontFilename)[0]
		addFont(fontFilepath, fontName, 100, False)
		FONTS[fontName] = fontFilepath

	if "Regular" not in FONTS:
		FONTS["Regular"] = ""

	return FONTS.keys()


def restoreFonts():
	# After a change of the skin without a restart enigma2 only knows the fonts of the new skin.
	known = getFontFaces()
	for name, path in FONTS.items():
		if path and name not in known:
			addFont(path, name, 100, False)


if skinOnReload is not None:
	skinOnReload.append(restoreFonts)


def getSearchLanguage(locale):
	"""Language code of the providers for a locale: de_DE -> de, pt_BR -> pt-br, nb_NO -> no"""
	return "pt-br" if locale == "pt_BR" else {"nb": "no", "nn": "no"}.get(locale[:2], locale[:2])


def getDefaultFont(fontType):
	ubuntu = None
	openpli = None
	for f in getFonts():
		if fontType == "regular":
			if f == "Subs":
				openpli = f
			elif f == "Ubuntu-M":
				ubuntu = f
		elif fontType == "italic":
			if f == "Subsi":
				openpli = f
			elif f == "Ubuntu-MI":
				ubuntu = f
		elif fontType == "bold":
			if f == "Subsb":
				openpli = f
			elif f == "Ubuntu-B":
				ubuntu = f
	if ubuntu:
		return ubuntu
	if openpli:
		return openpli
	return "Regular"


class ConfigFinalText(ConfigText):
	def __init__(self, default="", visible_width=60):
		ConfigText.__init__(self, default, fixed_size=True, visible_width=visible_width)

	def handleKey(self, key, callback=None):
		pass

	def onSelect(self, session):
		self.allmarked = (self.value != "")


class E2SettingsProvider(dict):
	def __init__(self, providerName, configSubSection, defaults):
		providerName = providerName.replace('.', '_')
		self.__providerName = providerName
		if getattr(configSubSection, providerName, None) is None:  # created once, setup.xml and OpenWebif use the same entries
			setattr(configSubSection, providerName, ConfigSubsection())
		self.__rootConfigListEntry = getattr(configSubSection, providerName)
		self.__defaults = defaults
		self.createSettings()

	def __repr__(self):
		return '[E2SettingsProvider-%s]' % self.__providerName

	def __setitem__(self, key, value):
		self.setSetting(key, value)

	def __getitem__(self, key):
		return self.getSetting(key)

	def update(self, *args, **kwargs):
		if args:
			if len(args) > 1:
				raise TypeError("update expected at most 1 arguments, "
								"got %d" % len(args))
			other = dict(args[0])
			for key in other:
				self[key] = other[key]
		for key in kwargs:
			self[key] = kwargs[key]

	def setdefault(self, key, value=None):
		if key not in self:
			self[key] = value
		return self[key]

	def getSettingsDict(self):
		return dict((key, self.getConfigEntry(key).value) for key in self.__defaults.keys())

	def createSettings(self):
		for name, value in self.__defaults.items():
			if self.getConfigEntry(name) is None:
				self.createConfigEntry(name, value['type'], value['default'])

	def createConfigEntry(self, name, type, default, *args, **kwargs):
		if type == 'text':
			setattr(self.__rootConfigListEntry, name, ConfigText(default=default, fixed_size=False))
		elif type == 'directory':
			setattr(self.__rootConfigListEntry, name, ConfigDirectory(default=default))
		elif type == 'yesno':
			setattr(self.__rootConfigListEntry, name, ConfigYesNo(default=default))
		elif type == 'password':
			setattr(self.__rootConfigListEntry, name, ConfigPassword(default=default))
		else:
			print(repr(self), 'cannot create entry of unknown type:', type)

	def getConfigEntry(self, key):
		try:
			return getattr(self.__rootConfigListEntry, key)
		except Exception:
			return None

	def getE2Settings(self):
		settingList = []
		sortList = self.__defaults.items()
		sortedList = sorted(sortList, key=lambda x: x[1]['pos'])
		for name, value in sortedList:
			settingList.append(getConfigListEntry(value['label'], self.getConfigEntry(name)))
		return settingList

	def getSetting(self, key):
		try:
			return self.getConfigEntry(key).value
		except Exception as e:
			print(repr(self), e, 'returning empty string for key:', key)
			return ""

	def setSetting(self, key, val):
		try:
			self.getConfigEntry(key).value = val
		except Exception as e:
			print(repr(self), e, 'cannot set setting:', key, ':', val)


class ConfigTextWithSuggestionsAndHistory(ConfigText):
	SUGGESTIONS_DELAY = 0.4  # s after the last key press, no request for every key

	def __init__(self, historyCfg, suggestionsCfg=None, default="", fixed_size=True, visible_width=False):
		ConfigText.__init__(self, default, fixed_size, visible_width)
		self.historyCfg = historyCfg
		self.suggestionsCfg = suggestionsCfg
		self.historyWindow = None
		self.__history = None
		self.suggestionsWindow = None
		self.__suggestions = None
		self.__suggestionsCall = None
		self.currentWindow = None

	def handleKey(self, key, callback=None):
		ConfigText.handleKey(self, key, callback)
		if key in [KEY_DELETE, KEY_BACKSPACE, KEY_ASCII, KEY_TIMEOUT]:
			self.cancelDelayedSuggestions()
			self.__suggestionsCall = reactor.callLater(self.SUGGESTIONS_DELAY, self.getSuggestions)

	def cancelDelayedSuggestions(self):
		if self.__suggestionsCall is not None and self.__suggestionsCall.active():
			self.__suggestionsCall.cancel()
		self.__suggestionsCall = None

	def onSelect(self, session):
		ConfigText.onSelect(self, session)
		if session is not None:
			from .subtitles import HistoryListScreen, SuggestionsListScreen  # Only with the search screen, not at the start.
			if self.suggestionsWindow is None:
				self.suggestionsWindow = session.instantiateDialog(SuggestionsListScreen, self)
			self.suggestionsWindow.deactivate()
			self.suggestionsWindow.show()
			if self.historyWindow is None:
				self.historyWindow = session.instantiateDialog(HistoryListScreen, self)
			self.historyWindow.deactivate()
			self.historyWindow.show()
		self.getSuggestions()
		self.getHistory()

	def onDeselect(self, session):
		self.cancelDelayedSuggestions()
		self.cancelGetSuggestions()
		self.cancelGetHistory()
		ConfigText.onDeselect(self, session)
		if self.suggestionsWindow is not None:
			self.suggestionsWindow.hide()
		if self.historyWindow is not None:
			self.historyWindow.hide()

	def currentListUp(self):
		if self.currentWindow.getlistlenght() > 0:
			self.value = self.currentWindow.up()

	def currentListDown(self):
		if self.currentWindow.getlistlenght() > 0:
			self.value = self.currentWindow.down()

	def currentListPageDown(self):
		if self.currentWindow.getlistlenght() > 0:
			self.value = self.currentWindow.pageDown()

	def currentListPageUp(self):
		if self.currentWindow.getlistlenght() > 0:
			self.value = self.currentWindow.pageUp()

	def propagateSuggestions(self, suggestionsList):
		self.cancelGetSuggestions()
		if self.suggestionsWindow:
			self.suggestionsWindow.update(suggestionsList)

	def propagateHistory(self, historyList):
		self.cancelGetHistory()
		if self.historyWindow:
			self.historyWindow.update(historyList)

	def enableSuggestions(self, value):
		if value:
			if self.suggestionsWindow:
				self.tmpValue = self.value
				selection = self.suggestionsWindow.activate()
				if selection is None:
					print('empty suggesstions list')
					return False
				self.value = selection
				self.currentWindow = self.suggestionsWindow
				return True
			else:
				print('Error - suggestionsWindow no longer exists')
				return False
		else:
			self.cancelGetSuggestions()
			if self.suggestionsWindow:
				self.suggestionsWindow.deactivate()
				self.currentWindow = None
				self.getSuggestions()
				return True
			else:
				print('Error - suggestionsWindow no longer exists')
				return False

	def enableHistory(self, value):
		if value:
			if self.historyWindow:
				self.tmpValue = self.value
				selection = self.historyWindow.activate()
				if selection is None:
					print("Error - empty history list")
					return False
				self.value = selection
				self.currentWindow = self.historyWindow
				return True
			else:
				print('Error - historyWindow no longer exists')
				return False
		else:
			self.cancelGetHistory()
			if self.historyWindow:
				self.historyWindow.deactivate()
				self.currentWindow = None
				self.getHistory()
				return True
			else:
				print('Error - historyWindow no longer exists')
				return False

	def cancelGetSuggestions(self):
		if self.__suggestions is not None:
			self.__suggestions.cancel()

	def cancelGetHistory(self):
		if self.__history is not None:
			self.__history.cancel()

	def gotSuggestionsError(self, val):
		print("[ConfigTextWithSuggestions] gotSuggestionsError:", val)
		if self.suggestionsWindow:
			self.suggestionsWindow.update([])

	def gotHistoryError(self, val):
		print("[ConfigTextWithSuggestions] gotHistoryError:", val)

	def getSuggestions(self):
		self.cancelDelayedSuggestions()
		self.cancelGetSuggestions()
		self.__suggestions = None
		suggestionsClass = None
		cfg = self.suggestionsCfg
		# OpenSubtitles needs an API key, IMDb does not
		if cfg is not None and cfg.enabled.value and (cfg.provider.value != "opensubtitles" or cfg.apiKey.value.strip()):
			from .subtitles import IMDbSuggestions, OpenSubtitlesSuggestions  # Only with the search screen, not at the start.
			suggestionsClass = {"imdb": IMDbSuggestions, "opensubtitles": OpenSubtitlesSuggestions}.get(cfg.provider.value)
		if suggestionsClass is None:
			if self.suggestionsWindow:
				self.suggestionsWindow.update([])
			return
		self.__suggestions = suggestionsClass(cfg)
		self.__suggestions.getSuggestions(self.value, self.propagateSuggestions, self.gotSuggestionsError)

	def getHistory(self):
		from .subtitles import HistorySuggestions  # Only with the search screen, not at the start.
		self.__history = HistorySuggestions(self.historyCfg).getSuggestions(self.value, self.propagateHistory, self.gotHistoryError)

	def cancelSuggestions(self):
		self.value = self.tmpValue
		self.enableSuggestions(False)
		self.enableHistory(False)


GLOBAL_CONFIG_INIT = False

fontChoiceList = list(getFonts())
fontSizeChoiceList = [("%d" % i, "%d px" % i) for i in range(10, 101, 1)]
positionChoiceList = [("0", _("top"))]
positionChoiceList.extend([("%d" % i, "%d %%" % i) for i in range(1, 100, 1)])
positionChoiceList.append(("100", _("bottom")))
shadowSizeChoiceList = [("%d" % i, "%d px" % i) for i in range(1, 8, 1)]
shadowOffsetChoiceList = [("%d" % i, "%d px" % i) for i in range(-8, -1, 1)]
backgroundOffsetChoiceList = [("%d" % i, "%d px" % i) for i in range(5, 100, 1)]
colorChoiceList = []
colorChoiceList.append(("ff0000", _("red")))
colorChoiceList.append(("DCDCDC", _("grey")))
colorChoiceList.append(("00ff00", _("green")))
colorChoiceList.append(("a020f0", _("purple")))
colorChoiceList.append(("ffff00", _("yellow")))
colorChoiceList.append(("ffffff", _("white")))
colorChoiceList.append(("00ffff", _("blue")))
colorChoiceList.append(("000000", _("black")))
colorChoiceList.append(("ff8800", _("orange")))
colorChoiceList.append(("ff00ff", _("magenta")))
colorChoiceList.append(("0080ff", _("sky blue")))
colorChoiceList.append(("00ff80", _("spring green")))
colorChoiceList.append(("8b4513", _("brown")))
colorChoiceList.append(("808080", _("dark grey")))
colorChoiceList.append(("c0c0c0", _("silver")))
colorChoiceList.append(("ffd700", _("gold")))
colorChoiceList.append(("fff2cc", _("cream")))
colorChoiceList.append(("fffff0", _("ivory")))
colorChoiceList.append(("f5f5dc", _("beige")))
colorChoiceList.append(("ffff99", _("light yellow")))
colorChoiceList.append(("ffb000", _("amber")))
colorChoiceList.append(("99ff99", _("light green")))
colorChoiceList.append(("66ffcc", _("mint")))
colorChoiceList.append(("66b3ff", _("light blue")))
colorChoiceList.append(("00bfff", _("deep sky blue")))
colorChoiceList.append(("1e90ff", _("dodger blue")))
colorChoiceList.append(("ee82ee", _("violet")))
colorChoiceList.append(("ff66cc", _("pink")))
COLORFILE = join(dirname(__file__), 'colors.txt')
print('[SubsSupport] looking for custom colors in', COLORFILE)
try:
	with open(COLORFILE) as f:
		for line in f:
			color = search(r'^(\w+)\s+([0-9A-Fa-f]{6})$', line)
			if color is not None and color.group(2).lower() not in [c[0].lower() for c in colorChoiceList]:
				alias = color.group(1)
				hex_color = color.group(2)
				print('[SubsSupport] adding custom color', alias)
				colorChoiceList.append((hex_color, alias))
except OSError as e:
	print('[SubsSupport] error while loading custom colors', str(e))

alphaChoiceList = [("00", _("opaque"))]
alphaChoiceList.extend([("%02x" % val, "%d %%" % (int(percent * 100 / float(32)))) for percent, val in enumerate(range(0, 256, 8)) if val != 0])
alphaChoiceList.append(("ff", _("transparent")))

TRANSLATE_MODE_CHOICES = [("off", _("Off")),
						("line", _("Line by line"))]
TRANSLATE_LANGUAGE_CHOICES = [
	("auto", _("Auto detect")),
	("ar", _("Arabic")),
	("bn", _("Bengali")),
	("zh", _("Chinese")),
	("cs", _("Czech")),
	("da", _("Danish")),
	("nl", _("Dutch")),
	("en", _("English")),
	("fi", _("Finnish")),
	("fr", _("French")),
	("de", _("German")),
	("el", _("Greek")),
	("hi", _("Hindi")),
	("hu", _("Hungarian")),
	("it", _("Italian")),
	("ja", _("Japanese")),
	("ko", _("Korean")),
	("pl", _("Polish")),
	("pt", _("Portuguese")),
	("ro", _("Romanian")),
	("ru", _("Russian")),
	("es", _("Spanish")),
	("sv", _("Swedish")),
	("ta", _("Tamil")),
	("te", _("Telugu")),
	("th", _("Thai")),
	("tr", _("Turkish")),
	("uk", _("Ukrainian")),
	("ur", _("Urdu")),
	("vi", _("Vietnamese")),
]

config.plugins.subsSupport = ConfigSubsection()
config.plugins.subsSupport.extensions = ConfigSubsection()  # the entries in the plugin menu and the extensions menu
config.plugins.subsSupport.extensions.combined = ConfigYesNo(default=True)
config.plugins.subsSupport.extensions.common = ConfigYesNo(default=True)
config.plugins.subsSupport.extensions.settings = ConfigYesNo(default=True)
config.plugins.subsSupport.extensions.downloader = ConfigYesNo(default=True)
config.plugins.subsSupport.extensions.player = ConfigYesNo(default=True)
config.plugins.subsSupport.dvb = ConfigSubsection()
config.plugins.subsSupport.dvb.autoSync = ConfigOnOff(default=True)
config.plugins.subsSupport.dvb.fpsDriftEnable = ConfigOnOff(default=False)
config.plugins.subsSupport.dvb.savedDelay = ConfigOnOff(default=True)

config.plugins.subsSupport.dvb.fpsRatio_23_976 = ConfigText(default="1.0000", fixed_size=False)
config.plugins.subsSupport.dvb.fpsRatio_24_000 = ConfigText(default="1.0000", fixed_size=False)
config.plugins.subsSupport.dvb.fpsRatio_25_000 = ConfigText(default="1.0000", fixed_size=False)
config.plugins.subsSupport.dvb.fpsRatio_29_970 = ConfigText(default="1.0000", fixed_size=False)
config.plugins.subsSupport.dvb.fpsRatio_30_000 = ConfigText(default="1.0000", fixed_size=False)


def initGeneralSettings(configsubsection):
	configsubsection.pauseVideoOnSubtitlesMenu = ConfigYesNo(default=True)
	configsubsection.encodingsGroup = ConfigSelection(default="Central and Eastern Europe", choices=[(e, _(e)) for e in ENCODINGS.keys()])
	configsubsection.settingsTMDBDataPath = ConfigDirectory(default="/etc/enigma2/subssupport")


def initExternalSettings(configsubsection):
	configsubsection.position = ConfigSelection(default="98", choices=positionChoiceList)
	configsubsection.font = ConfigSubsection()
	configsubsection.font.regular = ConfigSubsection()
	configsubsection.font.regular.type = ConfigSelection(default=getDefaultFont("regular"), choices=fontChoiceList)
	configsubsection.font.regular.alpha = ConfigSelection(default="00", choices=alphaChoiceList)
	configsubsection.font.regular.color = ConfigSelection(default="ffff00", choices=colorChoiceList)
	configsubsection.font.italic = ConfigSubsection()
	configsubsection.font.italic.type = ConfigSelection(default=getDefaultFont("italic"), choices=fontChoiceList)
	configsubsection.font.italic.alpha = ConfigSelection(default="00", choices=alphaChoiceList)
	configsubsection.font.italic.color = ConfigSelection(default="ffff00", choices=colorChoiceList)
	configsubsection.font.bold = ConfigSubsection()
	configsubsection.font.bold.type = ConfigSelection(default=getDefaultFont("bold"), choices=fontChoiceList)
	configsubsection.font.bold.alpha = ConfigSelection(default="00", choices=alphaChoiceList)
	configsubsection.font.bold.color = ConfigSelection(default="ffff00", choices=colorChoiceList)
	configsubsection.font.size = ConfigSelection(default="75", choices=fontSizeChoiceList)
	configsubsection.font.ownStyles = ConfigYesNo(default=False)
	configsubsection.font.ownStyles.save_forced = True
	if configsubsection.font.ownStyles.saved_value is None:  # First start with this option: keep the look of changed styles.
		regular = configsubsection.font.regular
		configsubsection.font.ownStyles.value = any(
			x.type.value != x.type.default or x.color.value != regular.color.value or x.alpha.value != regular.alpha.value
			for x in (configsubsection.font.italic, configsubsection.font.bold)
		)
		configsubsection.font.ownStyles.save()
	configsubsection.shadow = ConfigSubsection()
	configsubsection.shadow.enabled = ConfigOnOff(default=True)
	configsubsection.shadow.type = ConfigSelection(default="border", choices=[("offset", _("offset")), ("border", _('border'))])
	configsubsection.shadow.color = ConfigSelection(default="000000", choices=colorChoiceList)
	configsubsection.shadow.size = ConfigSelection(default="3", choices=shadowSizeChoiceList)
	configsubsection.shadow.xOffset = ConfigSelection(default="-3", choices=shadowOffsetChoiceList)
	configsubsection.shadow.yOffset = ConfigSelection(default="-3", choices=shadowOffsetChoiceList)
	configsubsection.background = ConfigSubsection()
	configsubsection.background.enabled = ConfigOnOff(default=True)
	configsubsection.background.type = ConfigSelection(default="dynamic", choices=[("dynamic", _("dynamic")), ("static", _("static")), ("fixed", _("fixed"))])
	configsubsection.background.xOffset = ConfigSelection(default="5", choices=backgroundOffsetChoiceList)
	configsubsection.background.yOffset = ConfigSelection(default="5", choices=backgroundOffsetChoiceList)
	configsubsection.background.color = ConfigSelection(default="000000", choices=colorChoiceList)
	configsubsection.background.alpha = ConfigSelection(default="80", choices=alphaChoiceList)
	configsubsection.background.height = ConfigSelection(default="4", choices=["2", "3", "4", "5", "6", "7", "8"])
	configsubsection.translate = ConfigSubsection()
	configsubsection.translate.mode = ConfigSelection(default="off", choices=TRANSLATE_MODE_CHOICES)
	configsubsection.translate.source = ConfigSelection(default="auto", choices=TRANSLATE_LANGUAGE_CHOICES)
	target = language.getLanguage()[:2]
	if target not in dict(TRANSLATE_LANGUAGE_CHOICES):
		target = "en"
	configsubsection.translate.target = ConfigSelection(default=target, choices=TRANSLATE_LANGUAGE_CHOICES[1:])


def initEmbeddedSettings(configsubsection):
	configsubsection.position = ConfigSelection(default="94", choices=positionChoiceList)
	configsubsection.font = ConfigSubsection()
	configsubsection.font.regular = ConfigSubsection()
	configsubsection.font.regular.type = ConfigSelection(default=getDefaultFont("regular"), choices=fontChoiceList)
	configsubsection.font.italic = ConfigSubsection()
	configsubsection.font.italic.type = ConfigSelection(default=getDefaultFont("italic"), choices=fontChoiceList)
	configsubsection.font.bold = ConfigSubsection()
	configsubsection.font.bold.type = ConfigSelection(default=getDefaultFont("bold"), choices=fontChoiceList)
	configsubsection.font.size = ConfigSelection(default="34", choices=fontSizeChoiceList)
	configsubsection.color = ConfigSelection(default="ffffff", choices=colorChoiceList)
	configsubsection.shadow = ConfigSubsection()
	configsubsection.shadow.size = ConfigSelection(default="3", choices=shadowSizeChoiceList)
	configsubsection.shadow.color = ConfigSelection(default="000000", choices=colorChoiceList)
	configsubsection.shadow.xOffset = ConfigSelection(default="-3", choices=shadowOffsetChoiceList)
	configsubsection.shadow.yOffset = ConfigSelection(default="-3", choices=shadowOffsetChoiceList)


def initEngineSettings(configsubsection):
	configsubsection.expert = ConfigSubsection()
	configsubsection.expert.show = NoSave(ConfigYesNo(default=False))
	configsubsection.expert.playerDelay = ConfigSelection(default="0", choices=[("%d" % i, "%d ms" % i) for i in range(-20000, 20000, 200)])
	configsubsection.expert.startDelay = ConfigSelection(default="1200", choices=[("%d" % i, "%d ms" % i) for i in range(0, 1500, 100)])
	configsubsection.expert.hideDelay = ConfigSelection(default="200", choices=[("%d" % i, "%d ms" % i) for i in range(0, 1000, 50)])
	configsubsection.expert.ptsDelayCheck = ConfigSelection(default="200", choices=[("%d" % i, "%d ms" % i) for i in range(100, 1000, 100)])
	configsubsection.expert.syncDelay = ConfigSelection(default="300", choices=[("%d" % i, "%d ms" % i) for i in range(100, 1000, 100)])
	configsubsection.expert.refreshDelay = ConfigSelection(default="1000", choices=[("%d" % i, "%d ms" % i) for i in range(200, 3000, 200)])


def initCleanupSettings(configsubsection):
	for name, default in DEFAULT_OPTIONS.items():
		setattr(configsubsection, name, ConfigYesNo(default=default))


def initSearchSettings(configsubsection):
	configsubsection.downloadHistory = ConfigSubsection()
	configsubsection.downloadHistory.enabled = ConfigYesNo(default=True)
	configsubsection.downloadHistory.limit = ConfigInteger(default=50, limits=(2, 200))
	configsubsection.downloadHistory.path = ConfigDirectory(default=eEnv.resolve("$localstatedir/lib/subssupport"), visible_width=30)
	configsubsection.downloadHistory.removeAction = ConfigSelection(default='list', choices=[('list', _("List")), ('file', _("List + File"))])
	configsubsection.downloadHistory.removeActionAsk = ConfigYesNo(default=True)
	configsubsection.downloadPath = ConfigDirectory(default="/tmp/")
	configsubsection.tmpPath = ConfigDirectory(default="/tmp/")
	configsubsection.lang1 = ConfigFinalText(default=getSearchLanguage(language.getLanguage()))
	configsubsection.lang2 = ConfigFinalText(default=getSearchLanguage(language.getLanguage()))
	configsubsection.lang3 = ConfigFinalText(default=getSearchLanguage(language.getLanguage()))
	configsubsection.timeout = ConfigSelection(default="20", choices=[("%d" % i, "%d s" % i) for i in [*range(5, 20), *range(20, 65, 5)]])
	configsubsection.history = ConfigText(default="")
	configsubsection.movieProvider = ConfigSelection(default="all", choices=[("all", _("All"))] + [(x.id, x.provider_name) for x in SUBTITLES_SEEKERS if getattr(x, "movie_search", True)])  # all of them, otherwise the saved one is lost
	configsubsection.tvshowProvider = ConfigSelection(default="all", choices=[("all", _("All"))] + [(x.id, x.provider_name) for x in SUBTITLES_SEEKERS if getattr(x, "tvshow_search", True)])
	configsubsection.manualSearch = ConfigYesNo(default=False)
	configsubsection.defaultSort = ConfigSelection(default='lang', choices=[('lang', _("Language")), ('provider', _("Provider")), ('rank', _("Best match"))])
	configsubsection.saveAs = ConfigSelection(default='video', choices=[('default', _("Default")), ('version', _("Release")), ('video', _("Video filename"))])
	configsubsection.saveAsFallback = ConfigSelection(default='version', choices=[('default', _("Default")), ('version', _("Release"))])
	configsubsection.saveTo = ConfigSelection(default='video', choices=[('custom', _('User defined')), ('video', _('Next to video'))])
	configsubsection.addLangToSubsFilename = ConfigYesNo(default=False)
	configsubsection.askOverwriteExistingSubs = ConfigYesNo(default=True)
	configsubsection.loadSubtitlesAfterDownload = ConfigYesNo(default=True)
	configsubsection.autoDownload = ConfigSelection(default='off', choices=[('off', _("Off")), ('ask', _("Ask")), ('auto', _("Automatic"))])
	configsubsection.autoDownloadMinRank = ConfigSelection(default='50', choices=[("%d" % i, "%d %%" % i) for i in range(0, 100, 10)])
	configsubsection.openParamsDialogOnSearch = ConfigYesNo(default=True)
	configsubsection.showProvidersErrorMessage = ConfigYesNo(default=True)
	configsubsection.suggestions = ConfigSubsection()
	configsubsection.suggestions.enabled = ConfigYesNo(default=False)
	configsubsection.suggestions.provider = ConfigSelection(
		default="imdb",
		choices=[("imdb", _("IMDb")), ("opensubtitles", _("OpenSubtitles"))]
	)
	configsubsection.suggestions.apiKey = ConfigPassword(default="", fixed_size=False)
	# session settings
	configsubsection.title = ConfigTextWithSuggestionsAndHistory(configsubsection.history, configsubsection.suggestions, default="", fixed_size=False)
	configsubsection.type = ConfigSelection(default="movie", choices=[("tv_show", _("TV show")), ("movie", _("Movie"))])
	configsubsection.year = ConfigInteger(default=0, limits=(0, 2100))
	configsubsection.season = ConfigInteger(default=0, limits=(0, 100))
	configsubsection.episode = ConfigInteger(default=0, limits=(0, 100))
	configsubsection.provider = ConfigSelection(default="all", choices=[("all", _("All")), ])
	configsubsection.useFilePath = ConfigYesNo(default=True)


def initProviderSettings(configsubsection):
	for seeker in SUBTITLES_SEEKERS:
		seeker.default_settings['enabled'] = {'type': 'yesno', 'default': True, 'label': _('Enabled'), 'pos': -1}
		E2SettingsProvider(seeker.id, configsubsection, seeker.default_settings)


def initSubsSettings(configSubsection=None):
	global GLOBAL_CONFIG_INIT
	if configSubsection:
		print('[SubsSupport] using provided ConfigSubsection to store config')
		subtitles_settings = configSubsection
	elif GLOBAL_CONFIG_INIT:
		print("[SubsSupport] using global config (already initialized)")
		return config.plugins.subtitlesSupport
	else:
		print("[SubsSupport] using global config")
		config.plugins.subtitlesSupport = ConfigSubsection()
		subtitles_settings = config.plugins.subtitlesSupport
		GLOBAL_CONFIG_INIT = True

	initGeneralSettings(subtitles_settings)
	subtitles_settings.external = ConfigSubsection()
	initExternalSettings(subtitles_settings.external)
	subtitles_settings.embedded = ConfigSubsection()
	initEmbeddedSettings(subtitles_settings.embedded)
	subtitles_settings.engine = ConfigSubsection()
	initEngineSettings(subtitles_settings.engine)
	subtitles_settings.search = ConfigSubsection()
	initSearchSettings(subtitles_settings.search)
	initProviderSettings(subtitles_settings.search)
	subtitles_settings.cleanup = ConfigSubsection()
	initCleanupSettings(subtitles_settings.cleanup)
	return subtitles_settings
