from os.path import join

from Components.ActionMap import HelpableActionMap
from Components.Label import Label
from Components.Sources.StaticText import StaticText
from Screens.HelpMenu import HelpableScreen
from Screens.Screen import Screen

from . import PLUGINPATH, _, __version__
from .footer import Footer


class SubsSupportAbout(Screen, HelpableScreen):
	"""Version, description, license, authors and source. For skinners: description, names and values are labels, key_red is a source."""

	skin = f"""
	<screen name="SubsSupportAbout" position="center,center" size="760,330" resolution="1280,720">
		<ePixmap pixmap="{join(PLUGINPATH, "ss.png")}" position="20,18" size="100,40" alphatest="blend" scale="1" />
		<widget name="description" position="140,8" size="600,60" font="Regular;21" valign="center" />
		<eLabel position="5,77" size="750,1" backgroundColor="#999999" />
		<widget name="names" position="20,92" size="190,190" font="Regular;21" foregroundColor="#DAA520" noWrap="1" />
		<widget name="values" position="214,92" size="526,190" font="Regular;21" noWrap="1" />
		{Footer.skin(760, 296, ("red",), ("OK", "EXIT"))}
	</screen>"""

	def __init__(self, session):
		Screen.__init__(self, session)
		HelpableScreen.__init__(self)
		title = _("About SubsSupport")
		self.setTitle(title)
		lines = (
			(_("Version"), __version__),
			(_("License"), "GPLv2"),
			(_("Author"), "mx3L"),
			(_("Contributors"), "OE-Alliance, openATV Team"),
			("", "popking159, RAED"),
			(_("Source code"), "github.com/oe-alliance-plugins/SubsSupport")
		)
		self["description"] = Label(_("Searches, downloads and shows subtitles for movies, series, live TV and recordings."))
		self["names"] = Label("\n".join(x[0] for x in lines))
		self["values"] = Label("\n".join(x[1] for x in lines))
		self["key_red"] = StaticText(_("Close"))
		self["actions"] = HelpableActionMap(self, ["OkCancelActions", "ColorActions"], {
			"ok": (self.close, _("Close")),
			"cancel": (self.close, _("Close")),
			"red": (self.close, _("Close"))
		}, prio=-1, description=title)
