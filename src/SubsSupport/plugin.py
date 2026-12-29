from bisect import insort
from os.path import join

from Components.config import config
from Components.PluginComponent import plugins
from Plugins.Plugin import PluginDescriptor

from . import PLUGINPATH, _
from .settings import initSubsSettings

# setup.xml and OpenWebif need the config entries before any plugin screen is opened
initSubsSettings()


def openSubtitlesSearch(session, **kwargs):
	from .subtitles import E2SubsSeeker, SubsSearch  # Loaded when the search is opened, not at the start.
	settings = initSubsSettings().search
	eventList = []
	eventNow = session.screen["Event_Now"].getEvent()
	eventNext = session.screen["Event_Next"].getEvent()
	if eventNow:
		eventList.append(eventNow.getEventName())
	if eventNext:
		eventList.append(eventNext.getEventName())
	session.open(SubsSearch, E2SubsSeeker(session, settings), settings, searchTitles=eventList, standAlone=True)


def openSubtitlesPlayer(session, **kwargs):
	from .subtitlesdvb import SubsSupportDVB  # Loaded when the player is opened, not at the start.
	SubsSupportDVB(session)


def openSubsSupportSettings(session, **kwargs):
	from .ui import SubsSupportSettings  # Loaded when the settings are opened, not at the start.
	session.open(SubsSupportSettings, initSubsSettings().search)


class CommonDescriptor(PluginDescriptor):
	"""The entry of the start window. Its path differs from the one of the others: the button setup numbers the entries of a path, so keys assigned to them stay valid."""

	path = property(lambda self: join(PLUGINPATH, ""), lambda self, value: None)  # with a slash at the end

	def __gt__(self, other):  # "other < self" of the base class would call this method again: endless recursion when enigma2 sorts.
		return (self.weight, self.name) > (other.weight, other.name)


class PluginEntries:
	"""The entries of the plugin menu and the extensions menu, the general settings change them without a restart."""

	def __init__(self):
		self.settings = config.plugins.subsSupport.extensions
		self.common = CommonDescriptor(name="SubsSupport", icon="ss.png", description=_("Search, download and show subtitles"), fnc=self.openStart)
		self.single = (
			(self.settings.downloader, PluginDescriptor(name=_("SubsSupport downloader"), icon="ss_dwn.png", description=_("Download subtitles for your videos"), fnc=openSubtitlesSearch)),
			(self.settings.player, PluginDescriptor(name=_("SubsSupport DVB player"), icon="ss_ply.png", description=_("watch DVB broadcast with subtitles"), fnc=openSubtitlesPlayer)),
			(self.settings.settings, PluginDescriptor(name=_("SubsSupport settings"), icon="ss_set.png", description=_("Change subssupport settings"), fnc=openSubsSupportSettings))
		)
		self.update()
		for x in (self.settings.combined, self.settings.common, self.settings.downloader, self.settings.player, self.settings.settings):
			x.addNotifier(self.update, initial_call=False)

	def openStart(self, session, **kwargs):
		from .ui import SubsSupportStart  # Loaded when the window is opened, not at the start.
		session.open(SubsSupportStart, self.getDescriptors()[1:])

	def getDescriptors(self):
		return [self.common] + [x[1] for x in self.single]

	def update(self, configElement=None):
		combined = self.settings.combined.value
		for enabled, descriptor, visible in [(self.settings.common, self.common, combined)] + [(x[0], x[1], not combined) for x in self.single]:
			where = [PluginDescriptor.WHERE_BUTTONSETUP]  # All entries can always be assigned to a key.
			if visible:
				where.append(PluginDescriptor.WHERE_PLUGINMENU)
				if enabled.value:
					where.append(PluginDescriptor.WHERE_EXTENSIONSMENU)
			if descriptor in plugins.pluginList:  # Already known to enigma2: move it between the menus.
				for x in descriptor.where:
					if x not in where:
						plugins.plugins[x].remove(descriptor)
				for x in where:
					if x not in descriptor.where:
						insort(plugins.plugins.setdefault(x, []), descriptor)
			descriptor.where = where


pluginEntries = PluginEntries()


def Plugins(**kwargs):
	return pluginEntries.getDescriptors()
