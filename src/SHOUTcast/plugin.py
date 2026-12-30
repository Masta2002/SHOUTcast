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

from Components.config import config, ConfigDirectory, ConfigSelection, ConfigSubsection, ConfigText, ConfigYesNo
from Plugins.Plugin import PluginDescriptor

from . import _

config.plugins.shoutcast = ConfigSubsection()
config.plugins.shoutcast.showcover = ConfigYesNo(default=False)
config.plugins.shoutcast.showinextensions = ConfigYesNo(default=False)
config.plugins.shoutcast.streamingrate = ConfigSelection(default="0", choices=[("0", _("All")), ("64", _(">= 64 kbps")), ("128", _(">= 128 kbps")), ("192", _(">= 192 kbps")), ("256", _(">= 256 kbps"))])
config.plugins.shoutcast.audioformat = ConfigSelection(default="", choices=[("", _("All")), ("audio/mpeg", "MP3"), ("audio/aacp", "AAC+")])
config.plugins.shoutcast.reloadstationlist = ConfigSelection(default="0", choices=[("0", _("Off")), ("1", _("every minute")), ("3", _("every three minutes")), ("5", _("every five minutes"))])
config.plugins.shoutcast.autoplay = ConfigSelection(default="off", choices=[("off", _("Off")), ("first", _("First favorite")), ("selected", _("Selected favorite"))])
config.plugins.shoutcast.startfavorite = ConfigText(default="")
config.plugins.shoutcast.screensaver = ConfigSelection(default="0", choices=[("0", _("Off"))] + [(str(x), _("%d minutes") % x) for x in (3, 5, 10, 15, 30)])
config.plugins.shoutcast.dirname = ConfigDirectory(default="/media/hdd/streamripper/")
config.plugins.shoutcast.riptosinglefile = ConfigYesNo(default=False)
config.plugins.shoutcast.createdirforeachstream = ConfigYesNo(default=True)
config.plugins.shoutcast.addsequenceoutputfile = ConfigYesNo(default=False)


def main(session, **kwargs):
	from .ui import SHOUTcastWidget  # Only loaded when the plugin is opened, keeps the start of Enigma2 fast.
	session.open(SHOUTcastWidget)


def Plugins(**kwargs):
	plist = [PluginDescriptor(name="SHOUTcast", description=_("Listen to SHOUTcast internet radio"), where=[PluginDescriptor.WHERE_PLUGINMENU], icon="plugin.png", fnc=main)]  # always show in plugin menu
	if config.plugins.shoutcast.showinextensions.value:
		plist.append(PluginDescriptor(name="SHOUTcast", description=_("Listen to SHOUTcast internet radio"), where=[PluginDescriptor.WHERE_EXTENSIONSMENU], fnc=main))
	return plist
