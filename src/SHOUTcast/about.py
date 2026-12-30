#
#  SHOUTcast E2
#
#  Coded by Dr.Best (c) 2010
#  Support: www.dreambox-tools.info
#
#  This plugin is licensed under the Creative Commons
#  Attribution-NonCommercial-ShareAlike 3.0 Unported
#  License. To view a copy of this license, visit
#  http://creativecommons.org/licenses/by-nc-sa/3.0/ or send a letter to Creative
#  Commons, 559 Nathan Abbott Way, Stanford, California 94305, USA.
#
#  Alternatively, this plugin may be distributed and executed on hardware which
#  is licensed by Dream Multimedia GmbH.

#  This plugin is NOT free software. It is open source, you are allowed to
#  modify it (if you keep the license), but it may not be commercially
#  distributed other than under the conditions noted above.
#

from os.path import join

from Components.ActionMap import ActionMap
from Components.Label import Label
from Components.Sources.StaticText import StaticText
from Screens.Screen import Screen

from . import _, __version__, PLUGINPATH


class SHOUTcastAbout(Screen):
	"""Version, license and authors. For skinners: "title", "names" and "values" are labels, "key_red" is a source."""

	# Old names of the attributes: OpenViX does not know all of the new ones.
	skin = f"""
	<screen name="SHOUTcastAbout" position="center,center" size="800,440" title="About SHOUTcast" resolution="1280,720" flags="wfNoBorder" backgroundColor="#00101a26">
		<eLabel position="20,76" size="760,302" backgroundColor="#001c2a3a" cornerRadius="8" zPosition="0" />
		<ePixmap pixmap="{join(PLUGINPATH, "plugin.png")}" position="24,19" size="100,40" alphatest="blend" scale="1" zPosition="2" />
		<widget name="title" position="140,16" size="636,46" font="Regular;30" foregroundColor="#00ffffff" backgroundColor="#00101a26" valign="center" noWrap="1" transparent="1" zPosition="2" />
		<widget name="names" position="40,92" size="170,270" font="Regular;21" foregroundColor="#0090a4b8" backgroundColor="#001c2a3a" noWrap="1" transparent="1" zPosition="2" />
		<widget name="values" position="214,92" size="550,270" font="Regular;21" foregroundColor="#00ffffff" backgroundColor="#001c2a3a" noWrap="1" transparent="1" zPosition="2" />
		<eLabel position="24,396" size="6,26" backgroundColor="#00d02020" zPosition="1" />
		<widget source="key_red" render="Label" position="36,392" size="246,34" font="Regular;20" foregroundColor="#00ffffff" backgroundColor="#00101a26" valign="center" noWrap="1" transparent="1" zPosition="2" />
	</screen>"""

	def __init__(self, session):
		Screen.__init__(self, session)
		title = _("About SHOUTcast")
		self.setTitle(title)
		lines = (
			(_("Version"), __version__),
			(_("License"), "Creative Commons BY-NC-SA 3.0"),
			(_("Author"), "Dr.Best"),
			(_("Contributors"), "Andy Blackburn, MiLo, jbleyel, a4tech,"),
			("", "Mr.Servo, atvcaptain, Masta2002"),
			(_("Thanks to"), "OpenPLi team, Dima73, Stan"),
			(_("Station list"), "shoutcast.com"),
			(_("Recording"), "streamripper"),
			(_("Source code"), "github.com/oe-alliance-plugins/SHOUTcast")
		)
		self["title"] = Label(title)
		self["names"] = Label("\n".join(x[0] for x in lines))
		self["values"] = Label("\n".join(x[1] for x in lines))
		self["key_red"] = StaticText(_("Close"))
		self["actions"] = ActionMap(["OkCancelActions", "ColorActions"], {
			"ok": self.close,
			"cancel": self.close,
			"red": self.close
		}, -1)
