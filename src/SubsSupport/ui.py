from Components.ActionMap import ActionMap
from Components.config import ConfigDirectory
from Components.Sources.List import List
from Screens.LocationBox import LocationBox
from Screens.Screen import Screen
from Screens.Setup import Setup

from . import PluginLanguageDomain, _, __version__
from .subtitles import E2SubsSeeker, SubsSearchSettings


class SubsSupportSetup(Setup):
	def __init__(self, session, setup="SubsSupport"):
		Setup.__init__(self, session, setup, "Extensions/SubsSupport", PluginLanguageDomain)

	def keySelect(self):
		item = self.getCurrentItem()
		if isinstance(item, ConfigDirectory):
			def pathSelected(path):
				if path:
					item.value = path
					self["config"].invalidateCurrent()

			self.session.openWithCallback(pathSelected, LocationBox, text=self.getCurrentEntry(), currDir=item.value)
		else:
			Setup.keySelect(self)


class SubsSupportSettings(Screen):
	skin = """
		<screen position="center,center" size="600,220" resolution="1280,720">
			<widget source="menuList" render="Listbox" scrollbarMode="showOnDemand" position="10,30" size="580,180" zPosition="3" transparent="1" >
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
		self["menuList"].setList([
			(_("Settings"), "settings"),
			(_("Providers"), "providers"),
			(_("Embedded subtitles settings"), "embedded"),
			(_("Search settings"), "search")])

	def confirmSelection(self):
		selection = self["menuList"].getCurrent()[1]
		if selection == "search":
			self.session.open(SubsSearchSettings, self.searchSettings, E2SubsSeeker(self.session, self.searchSettings, True), True)
		elif selection == "embedded":
			self.session.open(Setup, "Subtitle")
		elif selection == "providers":
			self.session.open(SubsSupportSetup, "SubsSupportProviders")
		else:
			self.session.open(SubsSupportSetup)
