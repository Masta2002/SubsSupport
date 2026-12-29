from enigma import getDesktop

from Plugins.Plugin import PluginDescriptor

from . import _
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


def Plugins(**kwargs):
	screenwidth = getDesktop(0).size().width()
	if screenwidth >= 1920:  # FHD icons from FHD up
		iconSET = 'ss_set_FHD.png'
		iconDWN = 'ss_dwn_FHD.png'
		iconPLY = 'ss_ply_FHD.png'
	else:
		iconSET = 'ss_set_HD.png'
		iconDWN = 'ss_dwn_HD.png'
		iconPLY = 'ss_ply_HD.png'

	return [
		PluginDescriptor(name=_('SubsSupport settings'), icon=iconSET, description=_('Change subssupport settings'), where=PluginDescriptor.WHERE_PLUGINMENU, fnc=openSubsSupportSettings),
		PluginDescriptor(name=_('SubsSupport downloader'), icon=iconDWN, description=_('Download subtitles for your videos'), where=PluginDescriptor.WHERE_PLUGINMENU, fnc=openSubtitlesSearch),
		PluginDescriptor(name=_('SubsSupport DVB player'), icon=iconPLY, description=_('watch DVB broadcast with subtitles'), where=PluginDescriptor.WHERE_PLUGINMENU, fnc=openSubtitlesPlayer),
		PluginDescriptor(name=_('SubsSupport settings'), where=PluginDescriptor.WHERE_EXTENSIONSMENU, fnc=openSubsSupportSettings),
		PluginDescriptor(name=_('SubsSupport downloader'), where=PluginDescriptor.WHERE_EXTENSIONSMENU, fnc=openSubtitlesSearch),
		PluginDescriptor(name=_('SubsSupport DVB player'), where=PluginDescriptor.WHERE_EXTENSIONSMENU, fnc=openSubtitlesPlayer)
		]
