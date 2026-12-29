from Components.ActionMap import ActionMap
from Components.config import ConfigDirectory, getConfigListEntry
from Components.Sources.List import List
from Components.Sources.StaticText import StaticText
from Screens.LocationBox import LocationBox
from Screens.Screen import Screen
from Screens.Setup import Setup, setupDom

from . import PluginLanguageDomain, _, __version__
from .settings import ConfigFinalText


class SubsSupportSetup(Setup):
	"""One page of setup.xml. The search page also has the languages, they are chosen from a list and not shown in OpenWebif."""

	def __init__(self, session, setup="SubsSupport", searchSettings=None):
		self.searchSettings = searchSettings
		if searchSettings:
			from .subtitles import E2SubsSeeker, SearchParamsHelper  # Loads all providers, only this page needs them.
			SearchParamsHelper(E2SubsSeeker(session, searchSettings), searchSettings).updateProviders()  # Offer the enabled ones.
		Setup.__init__(self, session, setup, "Extensions/SubsSupport", PluginLanguageDomain)

	def createSetup(self, appendItems=None, prependItems=None):
		if self.searchSettings:
			description = _("Press OK to choose the language.")
			prependItems = [
				getConfigListEntry(f"{_('Preferred subtitles language')} {i}", x, description)
				for i, x in enumerate((self.searchSettings.lang1, self.searchSettings.lang2, self.searchSettings.lang3), 1)
			]
		Setup.createSetup(self, appendItems=appendItems, prependItems=prependItems)

	def addItem(self, element, *args, **kwargs):
		Setup.addItem(self, element, *args, **kwargs)
		data = element.get("data")
		if data and self.list and isinstance(self.list[-1][0], str) and "%s" in self.list[-1][0]:  # OpenViX does not know the attribute "data".
			self.list[-1] = tuple(x.replace("%s", data) if isinstance(x, str) else x for x in self.list[-1])

	def keySelect(self):
		item = self.getCurrentItem()

		def valueSelected(value=None):
			if value:
				item.value = value
				self["config"].invalidateCurrent()

		if isinstance(item, ConfigDirectory):
			self.session.openWithCallback(valueSelected, LocationBox, text=self.getCurrentEntry(), currDir=item.value)
		elif isinstance(item, ConfigFinalText):
			from .e2_utils import MyLanguageSelection  # Only needed here, loads twisted.web.
			self.session.openWithCallback(valueSelected, MyLanguageSelection, item.value)
		else:
			Setup.keySelect(self)

	def keyText(self):
		if isinstance(self.getCurrentItem(), ConfigFinalText):
			self.keySelect()  # Only languages of the list are valid.
		else:
			Setup.keyText(self)


class SubsSupportStart(Screen):
	"""Choice between downloader, DVB player and settings, stays open below the chosen one. For skinners: the source menuList has icon, name and description, key_red and key_blue are sources."""

	skin = """
		<screen position="center,center" size="600,250" resolution="1280,720">
			<eLabel position="14,212" size="5,26" backgroundColor="#00d02020" zPosition="1" />
			<widget source="key_red" render="Label" position="25,212" size="250,26" font="Regular;18" valign="center" noWrap="1" transparent="1" zPosition="2" />
			<eLabel position="304,212" size="5,26" backgroundColor="#002050d0" zPosition="1" />
			<widget source="key_blue" render="Label" position="315,212" size="250,26" font="Regular;18" valign="center" noWrap="1" transparent="1" zPosition="2" />
			<widget source="menuList" render="Listbox" scrollbarMode="showOnDemand" position="10,20" size="580,180" zPosition="3" transparent="1">
				<convert type="TemplatedMultiContent">
					{"template": [
						MultiContentEntryPixmapAlphaBlend(pos=(5, 10), size=(100, 40), png=1, flags=BT_SCALE),
						MultiContentEntryText(pos=(120, 5), size=(450, 28), font=0, flags=RT_HALIGN_LEFT|RT_VALIGN_CENTER, text=2),
						MultiContentEntryText(pos=(120, 33), size=(450, 22), font=1, flags=RT_HALIGN_LEFT|RT_VALIGN_CENTER, text=3)
						],
					"fonts": [gFont("Regular", 22), gFont("Regular", 17)],
					"itemHeight": 60
					}
				</convert>
			</widget>
		</screen>
		"""

	def __init__(self, session, descriptors):
		Screen.__init__(self, session)
		self.descriptors = descriptors
		self["menuList"] = List()
		self["key_red"] = StaticText(_("Close"))
		self["key_blue"] = StaticText(_("Info"))
		self["actionmap"] = ActionMap(["OkCancelActions", "DirectionActions", "ColorActions", "InfoActions"],
		{
			"up": self["menuList"].selectPrevious,
			"down": self["menuList"].selectNext,
			"ok": self.confirmSelection,
			"cancel": self.close,
			"red": self.close,
			"blue": self.openInfo,
			"info": self.openInfo,
		})
		self.onLayoutFinish.append(self.layoutFinished)
		self.setTitle("SubsSupport")

	def openInfo(self):
		from .about import SubsSupportAbout  # Loaded when it is opened.
		self.session.open(SubsSupportAbout)

	def layoutFinished(self):  # openATV only scales the rows of a list which is set after the layout.
		self["menuList"].setList([(x, x.icon, x.name, x.description) for x in self.descriptors])

	def confirmSelection(self):
		self["menuList"].getCurrent()[0](self.session)


class SubsSupportSettings(Screen):
	skin = """
		<screen position="center,center" size="600,280" resolution="1280,720">
			<widget source="menuList" render="Listbox" scrollbarMode="showOnDemand" position="10,20" size="580,240" zPosition="3" transparent="1" >
				<convert type="TemplatedMultiContent">
					{"templates":
						{"default": (30, [
							MultiContentEntryText(pos=(0, 0), size=(580, 30), font = 0, flags=RT_HALIGN_LEFT|RT_VALIGN_CENTER|RT_WRAP, text=0, color=0xFFFFFF)
						], True, "showOnDemand"),
						},
					"fonts": [gFont("Regular", 23)],
					"itemHeight": 30
					}
				</convert>
			</widget>
		</screen>
		"""

	def __init__(self, session, searchSettings):
		Screen.__init__(self, session)
		self.searchSettings = searchSettings
		self["menuList"] = List()
		self["actionmap"] = ActionMap(["OkCancelActions", "DirectionActions"],
		{
			"up": self["menuList"].selectPrevious,
			"down": self["menuList"].selectNext,
			"ok": self.confirmSelection,
			"cancel": self.close,
		})
		self.onLayoutFinish.append(self.layoutFinished)
		self.setTitle("%s (%s)" % (_("SubsSupport settings"), __version__))

	def layoutFinished(self):
		self["menuList"].setList([  # The second value is the key in setup.xml.
			(_("General settings"), "SubsSupport"),
			(_("Appearance"), "SubsSupportAppearance"),
			(_("Search and download"), "SubsSupportSearch"),
			(_("Providers"), "SubsSupportProviders"),
			(_("Playback and sync"), "SubsSupportPlayback"),
			(_("Clean up subtitles"), "SubsSupportCleanup"),
			(_("Embedded subtitles settings"), "embedded"),
			(_("Info"), "info")])

	def confirmSelection(self):
		selection = self["menuList"].getCurrent()[1]
		if selection == "info":
			from .about import SubsSupportAbout  # Loaded when it is opened.
			self.session.open(SubsSupportAbout)
		elif selection == "embedded":
			keys = [x.get("key") for x in setupDom().findall("setup")]
			self.session.open(Setup, "Subtitle" if "Subtitle" in keys else "subtitlesetup")  # The second one is the key of OpenViX.
		else:
			self.session.open(SubsSupportSetup, selection, self.searchSettings if selection == "SubsSupportSearch" else None)
