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

from os import makedirs, unlink
from os.path import exists, join
from re import MULTILINE, search
from sys import maxsize
from twisted.internet.threads import deferToThread

from enigma import eActionMap, eConsoleAppContainer, eListbox, eListboxPythonMultiContent, ePicLoad, eServiceReference, eTimer, gFont, iPlayableService, iServiceInformation, RT_HALIGN_CENTER, RT_HALIGN_LEFT, RT_HALIGN_RIGHT, RT_VALIGN_CENTER

from skin import getSkinFactor, parameters
from Components.ActionMap import ActionMap
from Components.config import Config, config, configfile, ConfigInteger, ConfigSubList, ConfigSubsection, ConfigText
from Components.GUIComponent import GUIComponent
from Components.Input import Input
from Components.Label import Label
from Components.Pixmap import Pixmap
from Components.Sources.StaticText import StaticText
from Components.SystemInfo import BoxInfo
from Screens.ChoiceBox import ChoiceBox
from Screens.InfoBar import InfoBar
from Screens.InputBox import InputBox
from Screens.LocationBox import LocationBox
from Screens.MessageBox import MessageBox
from Screens.Screen import Screen, ScreenSummary
from Screens.Setup import Setup
from Screens.VirtualKeyBoard import VirtualKeyBoard
from Tools.Directories import scopeConfig

from . import _, PLUGINPATH, PluginLanguageDomain
from .directory import SHOUTcastDirectory, SHOUTcastGenre


class Favorite:
	def __init__(self, config_item=None, group="", count=0):
		self.config_item = config_item
		self.group = group  # Only for the rows without config_item: the group to open, "" = back to all favorites
		self.count = count


class SHOUTcastWidget(Screen):

	GENRELIST = 0
	STATIONLIST = 1
	FAVORITELIST = 2
	STATIONLOADING = 3

	STREAMRIPPER_BIN = "/usr/bin/streamripper"

	TOP_STATIONS = "top"  # Used like the number of a genre
	PLAYLIST_URL = "https://yp.shoutcast.com/sbin/tunein-station.pls?id="

	COVER_FILES = ("/tmp/.cover.ping", "/tmp/.cover.pong")
	LARGE_COVER_FILE = "/tmp/.cover.large"
	LOGO_FILE = "/tmp/.cover.logo"

	FAVORITE_FILE_DEFAULT = join(PLUGINPATH, "favorites")
	FAVORITE_FILE_OLD = join(PLUGINPATH, "favorites.user")
	FAVORITE_FILE = join(scopeConfig, "SHOUTcast.favorites")

	streamripper = None  # Shared, a recording goes on when the screen is closed.

	skin = f"""
	<screen name="SHOUTcastWidget" position="center,60" size="1190,570" title="SHOUTcast" resolution="1280,720">
		<eLabel position="10,14" size="6,26" backgroundColor="#00d02020" zPosition="4" />
		<widget source="key_red" render="Label" position="22,10" size="188,34" font="Regular;20" valign="center" noWrap="1" zPosition="5" />
		<eLabel position="220,14" size="6,26" backgroundColor="#0020a020" zPosition="4" />
		<widget source="key_green" render="Label" position="232,10" size="188,34" font="Regular;20" valign="center" noWrap="1" zPosition="5" />
		<eLabel position="430,14" size="6,26" backgroundColor="#00d0b000" zPosition="4" />
		<widget source="key_yellow" render="Label" position="442,10" size="188,34" font="Regular;20" valign="center" noWrap="1" zPosition="5" />
		<eLabel position="640,14" size="6,26" backgroundColor="#002060d0" zPosition="4" />
		<widget source="key_blue" render="Label" position="652,10" size="188,34" font="Regular;20" valign="center" noWrap="1" zPosition="5" />
		<ePixmap pixmap="{join(PLUGINPATH, "plugin.png")}" position="1080,6" size="100,40" alphatest="blend" scale="1" zPosition="4" />
		<widget name="headertext" position="10,50" size="1170,28" font="Regular;22" valign="center" noWrap="1" zPosition="1" />
		<widget name="statustext" position="10,84" size="1170,360" font="Regular;22" halign="center" valign="center" zPosition="1" />
		<widget name="list" position="10,84" size="1170,360" ownSizes="1" scrollbarMode="showOnDemand" zPosition="2" />
		<widget name="cover" position="10,454" size="110,110" alphatest="blend" zPosition="2" />
		<widget name="titel" position="135,454" size="1045,34" font="Regular;20" valign="center" noWrap="1" zPosition="1" />
		<widget name="station" position="135,491" size="1045,34" font="Regular;20" valign="center" noWrap="1" zPosition="1" />
		<widget name="console" position="135,528" size="1045,34" font="Regular;18" valign="center" noWrap="1" zPosition="1" />
	</screen>"""

	def __init__(self, session):
		Screen.__init__(self, session)
		self.directory = SHOUTcastDirectory()
		self.requests = {}  # Number of the latest request of each kind, older answers are ignored.
		self.oldtitle = ""
		self.currentcoverfile = 0
		self.playErrorShown = False
		self.CurrentService = self.session.nav.getCurrentlyPlayingServiceOrGroup()
		self.session.nav.stopService()
		self.session.nav.event.append(self.serviceEvent)
		self["cover"] = Cover()
		self["key_red"] = StaticText(_("Record"))
		self["key_green"] = StaticText(_("Genres"))
		self["key_yellow"] = StaticText(_("Stations"))
		self["key_blue"] = StaticText(_("Favorites"))
		self.mode = self.FAVORITELIST
		self["list"] = SHOUTcastList()
		self["statustext"] = Label()
		self["titel"] = Label()
		self["station"] = Label()
		self["headertext"] = Label()
		self["console"] = Label()
		self["actions"] = ActionMap(["WizardActions", "DirectionActions", "ColorActions", "EPGSelectActions", "InfoActions"], {
			"ok": self.ok_pressed,
			"info": self.openAbout,
			"back": self.back_pressed,
			"menu": self.menu_pressed,
			"red": self.red_pressed,
			"green": self.green_pressed,
			"yellow": self.yellow_pressed,
			"blue": self.blue_pressed,
			"nextBouquet": self.nextPipService,
			"prevBouquet": self.prevPipService
		}, -1)
		self.genre_list = []
		self.station_list = []
		self.indexes = {self.GENRELIST: 0, self.STATIONLIST: 0, self.FAVORITELIST: 0}  # Selected row of each list
		self.favoriteGroup = ""  # The opened group
		self.allStations = []  # Before the filter for the streaming rate
		self.stationListHeader = ""
		self.stationRequest = None  # Arguments of loadStationList() for the shown list
		self.pendingRequest = None  # The same for the list that is loading or could not be loaded
		self.loadedFormat = ""
		self.headerTextString = ""
		self.currentStreamingURL = ""
		self.currentStreamingStation = ""
		self.coverPath = ""
		self.coverUrl = ""  # The picture in full size
		self.largeCoverPath = ""
		self.logoUrl = ""
		self.logoPath = ""
		self.visible = True
		self.titleScreen = None  # The opened screen saver or large cover
		self.screenSaverTimer = eTimer()
		self.screenSaverTimer.callback.append(self.openScreenSaver)
		self.reloadStationListTimer = eTimer()
		self.reloadStationListTimer.callback.append(self.reloadStationList)
		self.onExecBegin.append(self.startKeyWatch)
		self.onExecEnd.append(self.stopKeyWatch)
		self.favoriteConfig = Config()
		self.favoriteConfig.loadFromFile(next((x for x in (self.FAVORITE_FILE, self.FAVORITE_FILE_OLD) if exists(x)), self.FAVORITE_FILE_DEFAULT))
		self.favoriteConfig.entriescount = ConfigInteger(0)
		self.favoriteConfig.Entries = ConfigSubList()
		for x in range(self.favoriteConfig.entriescount.value):
			self.initFavouriteEntryConfig()
		self.servicelist = InfoBar.instance and InfoBar.instance.servicelist
		self.pipAvailable = BoxInfo.getItem("NumVideoDecoders", 1) > 1 and hasattr(self.servicelist, "dopipzap")
		self.onClose.append(self.closeScreen)
		self.onLayoutFinish.append(self.getFavoriteList)
		if SHOUTcastWidget.streamripper is None:
			SHOUTcastWidget.streamripper = eConsoleAppContainer()
		self.streamripper.dataAvail.append(self.streamripperDataAvail)
		self.streamripper.appClosed.append(self.streamripperClosed)
		if self.streamripper.running():  # Listen to the recording that was started before.
			self["key_red"].setText(_("Stop recording"))
			self.currentStreamingStation = _("Station being recorded")
			self.playServiceStream("http://localhost:9191")
		else:
			self.onLayoutFinish.append(self.playStartFavorite)

	def runInThread(self, kind, callback, errback, function, *args):
		requests = self.requests  # The attributes of the screen are gone when the answer arrives after closing.
		requests[kind] = number = requests.get(kind, 0) + 1

		def whenCurrent(handler):
			return lambda result: handler(result) if requests.get(kind) == number else None

		deferToThread(function, *args).addCallback(whenCurrent(callback)).addErrback(whenCurrent(errback))

	def dropRequest(self, kind):
		self.requests[kind] = self.requests.get(kind, 0) + 1

	def openServiceList(self):
		if self.servicelist.dopipzap:
			self.session.execDialog(self.servicelist)
		else:
			self.showWindow()

	def activatePiP(self):
		options = []
		keys = []
		if self.session.pipshown:
			options.append((_("Zap focus to main screen") if self.servicelist.dopipzap else _("Zap focus to Picture in Picture"), self.togglePipFocus))
			options.append((_("Move Picture in Picture"), self.movePip))
			options.append((_("Disable Picture in Picture"), self.stopPip))
			keys = ["red", "green", "blue"]
		elif self.currentStreamingURL:
			options.append((_("Activate Picture in Picture"), self.startPip))
			keys = ["blue"]
		if options:
			self.session.openWithCallback(self.menuCallback, ChoiceBox, title=_("Choose action:"), list=options, keys=keys).setTitle(_("Menu PiP"))
		else:
			self.session.open(MessageBox, _("Start a station first!"), MessageBox.TYPE_INFO, timeout=5)

	def togglePipFocus(self):
		InfoBar.instance.togglePipzap()
		self.hideWindow()

	def movePip(self):
		InfoBar.instance.movePiP()

	def stopPip(self):
		if self.servicelist.dopipzap:
			self.servicelist.togglePipzap()
		if hasattr(self.session, "pip"):
			del self.session.pip
		self.session.pipshown = False

	def startPip(self):
		nav = self.session.nav
		playing = nav.getCurrentlyPlayingServiceReference()
		if playing:  # Otherwise the picture would show the radio stream.
			nav.currentlyPlayingServiceReference = None
		InfoBar.instance.showPiP()
		self.hideWindow()
		if playing:
			nav.currentlyPlayingServiceReference = playing
		if not self.servicelist.dopipzap and hasattr(self.session, "pip"):
			InfoBar.instance.togglePipzap()

	def nextPipService(self):
		self.zapPip(self.servicelistDown)

	def prevPipService(self):
		self.zapPip(self.servicelistUp)

	def servicelistDown(self):
		if config.usage.quickzap_bouquet_change.value and self.servicelist.inBouquet() and self.servicelist.atEnd():
			self.servicelist.nextBouquet()
		else:
			self.servicelist.moveDown()

	def servicelistUp(self):
		if config.usage.quickzap_bouquet_change.value and self.servicelist.inBouquet() and self.servicelist.atBegin():
			self.servicelist.prevBouquet()
		self.servicelist.moveUp()

	def zapPip(self, move):
		if self.pipAvailable and not self.visible and self.servicelist.dopipzap:
			start = self.servicelist.getCurrentSelection()
			if start:
				start = start.toString()
				move()
				current = self.servicelist.getCurrentSelection()
				while current and current.flags & eServiceReference.isMarker and current.toString() != start:
					move()
					current = self.servicelist.getCurrentSelection()
				self.servicelist.zap(enable_pipzap=True)

	def streamripperClosed(self, retval):
		if retval == 0:
			self["console"].setText("")
		self["key_red"].setText(_("Record"))

	def streamripperDataAvail(self, data):
		if isinstance(data, bytes):
			data = data.decode("UTF-8", "ignore")  # Titles can be cut off in the middle of a character.
		lines = [x for x in data.splitlines() if x.strip()]
		if lines:  # More than one status can arrive at once.
			self["console"].setText(lines[-1])

	def reloadStationList(self):
		self.reloadStationListTimer.stop()
		if self.mode == self.STATIONLIST:
			self.runInThread("list", self.stationListReloaded, self.stationListReloadFailed, self.directory.getStations, *self.stationRequest[1:3], config.plugins.shoutcast.audioformat.value)

	def stationListReloaded(self, allStations):
		selected = self["list"].getCurrent()
		stations = self.filterStations(allStations)
		if stations:
			self.allStations = allStations
			self.station_list = stations
			self.indexes[self.STATIONLIST] = next((i for i, x in enumerate(stations) if selected and x.id == selected.id), 0)
		self.showStationList()

	def stationListReloadFailed(self, error):  # Keep the list and try it again later.
		print(f"[SHOUTcast] reloading the stations failed: {error.getErrorMessage()}")
		self.startReloadTimer()

	def startReloadTimer(self):
		minutes = int(config.plugins.shoutcast.reloadstationlist.value)
		if minutes:
			self.reloadStationListTimer.start(minutes * 60000, True)

	def InputBoxStartRecordingCallback(self, return_value=None):
		if return_value:
			directory = config.plugins.shoutcast.dirname.value
			error = ""
			if not exists(self.STREAMRIPPER_BIN):
				error = _("streamripper not installed!")
			else:
				try:
					makedirs(directory, exist_ok=True)
				except OSError:
					error = _("Error creating directory %s!") % directory
			if error:
				self.session.open(MessageBox, error, MessageBox.TYPE_ERROR, timeout=10)
			else:
				seconds = min(int(return_value) * 60, 0x7FFFFFFF)  # streamripper stores it in 32 bits.
				args = [self.currentStreamingURL, "-d", directory, "-r", "9191", "-u", "WinampMPEG/5.63"]
				args.extend(f"--codeset-{x}=UTF-8" for x in ("metadata", "id3", "filesys", "relay"))
				if seconds:
					args.extend(("-l", str(seconds)))
				if config.plugins.shoutcast.riptosinglefile.value:
					args.extend(("-a", "-A"))
				if not config.plugins.shoutcast.createdirforeachstream.value:
					args.append("-s")
				if config.plugins.shoutcast.addsequenceoutputfile.value:
					args.append("-q")
				self.streamripper.execute(self.STREAMRIPPER_BIN, self.STREAMRIPPER_BIN, *args)
				self["key_red"].setText(_("Stop recording"))

	def deleteRecordingConfirmed(self, val):
		if val:
			self.streamripper.sendCtrlC()

	def red_pressed(self):
		if not self.visible:
			if self.pipAvailable:
				self.activatePiP()
			else:
				self.showWindow()
		elif self.streamripper.running():
			self.session.openWithCallback(self.deleteRecordingConfirmed, MessageBox, _("Do you really want to stop the recording?"))
		elif self.currentStreamingURL:
			self.session.openWithCallback(self.InputBoxStartRecordingCallback, InputBox, windowTitle=_("Recording length"), title=_("Enter in minutes (0 means unlimited)"), text="0", type=Input.NUMBER)
		else:
			self.session.open(MessageBox, _("Only running streams can be recorded!"), type=MessageBox.TYPE_INFO, timeout=20)

	def green_pressed(self):
		if self.visible:
			self.leaveList()
			if self.genre_list:
				self.showGenreList()
			else:
				self.getGenreList()
		else:
			self.showWindow()

	def yellow_pressed(self):
		if not self.visible:
			self.showWindow()
		elif self.mode != self.STATIONLIST and self.stationRequest:
			self.leaveList()
			if self.loadedFormat == config.plugins.shoutcast.audioformat.value:
				self.showStationList()
			else:
				self.loadStationList(*self.stationRequest)

	def blue_pressed(self):
		if self.visible:
			if self.mode != self.FAVORITELIST:
				self.leaveList()
				self.getFavoriteList()
		elif self.pipAvailable:
			self.openServiceList()
		else:
			self.showWindow()

	def leaveList(self):
		self.rememberIndex()
		self.reloadStationListTimer.stop()
		self.dropRequest("list")

	def rememberIndex(self):
		if self.mode in self.indexes:
			self.indexes[self.mode] = self["list"].getCurrentIndex()

	def showList(self, mode, items, header):
		self.mode = mode
		self.headerTextString = header
		self["headertext"].setText(header)
		self["statustext"].setText("")
		self["list"].setMode(mode)
		self["list"].setList([(x,) for x in items])
		self["list"].moveToIndex(max(0, min(self.indexes[mode], len(items) - 1)))
		self["list"].show()

	def showStatus(self, text):
		self["headertext"].setText("")
		self["statustext"].setText(text)
		self["list"].hide()

	def getFavoriteList(self):
		favorites = self.buildFavoriteList()
		self.showList(self.FAVORITELIST, favorites, _("Favorite list: %s") % self.favoriteGroup if self.favoriteGroup else _("Favorite list"))

	def getFavoriteGroups(self):
		return sorted({x.group.value for x in self.favoriteConfig.Entries if x.group.value}, key=str.lower)

	def buildFavoriteList(self):
		groups = self.getFavoriteGroups()
		if self.favoriteGroup not in groups:  # The last favorite of the group is gone.
			self.favoriteGroup = ""
		if self.favoriteGroup:
			rows = [Favorite()]
		else:
			rows = [Favorite(group=x, count=sum(1 for y in self.favoriteConfig.Entries if y.group.value == x)) for x in groups]
		return rows + [Favorite(config_item=x) for x in self.favoriteConfig.Entries if x.group.value == self.favoriteGroup]

	def openFavoriteGroup(self, group):
		previous = self.favoriteGroup
		self.favoriteGroup = group
		groups = self.getFavoriteGroups()
		self.indexes[self.FAVORITELIST] = groups.index(previous) if not group and previous in groups else 0
		self.getFavoriteList()

	def playStartFavorite(self):
		mode = config.plugins.shoutcast.autoplay.value
		playable = [x for x in self.favoriteConfig.Entries if x.type.value in ("url", "pls")]
		if mode == "selected":
			playable = [x for x in playable if x.text.value == config.plugins.shoutcast.startfavorite.value]
		if mode != "off" and playable:
			self.favoriteGroup = playable[0].group.value
			self.indexes[self.FAVORITELIST] = [x.config_item for x in self.buildFavoriteList()].index(playable[0])
			self.getFavoriteList()
			self.playFavorite(playable[0])

	def playFavorite(self, item):
		if item.type.value == "url":
			self.stopPlaying()
			self.logoUrl = item.logo.value
			self["headertext"].setText(self.headerTextString)
			self.currentStreamingStation = item.name.value
			self.playServiceStream(item.text.value)
		elif item.type.value == "pls":
			self.playPlaylist(item.name.value, item.text.value, item.logo.value)
		elif item.type.value == "genre":
			self.getStationList(item.name.value, item.text.value)

	def playPlaylist(self, name, url, logo):
		self.stopPlaying()
		self.logoUrl = logo
		self.showStatus(_("Getting stream data from\n%s") % name)
		self.currentStreamingStation = name
		self.runInThread("stream", self.callbackPLS, self.callbackStationListError, self.directory.fetchUrl, url)

	def back_pressed(self):
		if self.visible and self.mode == self.FAVORITELIST and self.favoriteGroup:
			self.openFavoriteGroup("")
		else:
			self.close()

	def startKeyWatch(self):
		eActionMap.getInstance().bindAction("", -maxsize - 1, self.keyWatch)
		self.keyWatch()

	def stopKeyWatch(self):
		eActionMap.getInstance().unbindAction("", self.keyWatch)
		self.screenSaverTimer.stop()

	def keyWatch(self, key=None, flag=None):
		minutes = int(config.plugins.shoutcast.screensaver.value)
		if minutes:
			self.screenSaverTimer.start(minutes * 60000, True)
		return 0  # The key is still handled by the others.

	def openScreenSaver(self):
		if self.visible and self.execing:
			from .screensaver import SHOUTcastScreensaver  # Only loaded when it is needed.
			self.openTitleScreen(SHOUTcastScreensaver)

	def openLargeCover(self):
		if self.coverPath:  # The title can change while the menu is open.
			from .largecover import SHOUTcastLargeCover  # Only loaded when it is needed.
			self.openTitleScreen(SHOUTcastLargeCover)
			self.loadLargeCover()

	def openTitleScreen(self, screen):
		self.titleScreen = self.session.openWithCallback(self.titleScreenClosed, screen)
		self.updateTitleScreen()

	def titleScreenClosed(self, *result):
		self.titleScreen = None
		self.dropRequest("largecover")

	def updateTitleScreen(self):
		if self.titleScreen:
			self.titleScreen.update(self["titel"].getText(), self["station"].getText(), self.largeCoverPath or self.coverPath or self.logoPath)

	def loadLargeCover(self):
		if self.titleScreen and self.titleScreen.LARGE_COVER and self.coverUrl and not self.largeCoverPath:
			self.runInThread("largecover", self.largeCoverFinished, self.largeCoverFailed, self.directory.fetchPicture, self.coverUrl)

	def largeCoverFinished(self, picture):
		self.largeCoverPath = self.LARGE_COVER_FILE
		with open(self.largeCoverPath, "wb") as f:
			f.write(picture)
		self.updateTitleScreen()

	def largeCoverFailed(self, error):  # The thumbnail stays.
		print(f"[SHOUTcast] no large cover: {error.getErrorMessage()}")

	def getGenreList(self):
		self.mode = self.GENRELIST
		self["list"].setList([])
		self.showStatus(_("Getting SHOUTcast genre list..."))
		self.runInThread("list", self.callbackGenreList, self.callbackGenreListError, self.directory.getGenres)

	def callbackGenreList(self, genres):
		self.genre_list = [SHOUTcastGenre(_("Top 500 stations"), self.TOP_STATIONS)] + genres
		self.indexes[self.GENRELIST] = 0
		self.showGenreList()

	def callbackGenreListError(self, error):
		self.showStatus(_("%s\nPress the green button to try again...") % error.getErrorMessage())

	def showGenreList(self):
		self.showList(self.GENRELIST, self.genre_list, _("SHOUTcast genre list"))

	def showStationList(self):
		self.showList(self.STATIONLIST, self.station_list, self.stationListHeader[:1].upper() + self.stationListHeader[1:])
		if not self.station_list:
			self["statustext"].setText(_("No stations found."))
			self["list"].hide()
		self.startReloadTimer()

	def ok_pressed(self):
		sel = self["list"].getCurrent()
		if not self.visible:
			self.showWindow()
		elif self.mode == self.STATIONLOADING:
			self.loadStationList(*self.pendingRequest)
		elif sel:
			self.rememberIndex()
			if self.mode == self.GENRELIST:
				self.getStationList(sel.name, sel.id)
			elif self.mode == self.STATIONLIST:
				self.playPlaylist(sel.name, self.PLAYLIST_URL + sel.id, sel.logo)
			elif sel.config_item:
				self.playFavorite(sel.config_item)
			else:
				self.openFavoriteGroup(sel.group)

	def stopPlaying(self):
		self.dropRequest("stream")
		self.currentStreamingURL = ""
		self.currentStreamingStation = ""
		self.dropRequest("logo")
		self.logoUrl = ""
		self.logoPath = ""
		self.forgetCover()
		for name in ("headertext", "titel", "station"):
			self[name].setText("")
		self.summaries.setText("")
		self["cover"].unload()
		self.session.nav.stopService()

	def callbackPLS(self, result):
		stream = search(r"^File1=(\S+)", result.decode("ISO-8859-1"), MULTILINE)
		self["headertext"].setText(self.headerTextString)
		if stream:
			self["statustext"].setText("")
			self["list"].show()
			self.playServiceStream(stream.group(1))
		else:
			self.currentStreamingStation = ""
			self["statustext"].setText(_("No stream data found..."))

	def getStationList(self, genre, genreId=""):
		header = _("genre %s") % genre
		if genreId == self.TOP_STATIONS:
			header = genre
			kind, text = "top", ""
		elif genreId.isdecimal():
			kind, text = "genre", genreId
		else:  # Favorites of older versions only have the name.
			kind, text = "search", genre
		self.loadStationList(header, kind, text, _("Getting %s") % _("SHOUTcast station list for %s") % header)

	def loadStationList(self, header, kind, text, status):
		def loaded(stations):
			self.stationRequest = request
			self.loadedFormat = audioformat
			self.stationListHeader = header
			self.allStations = stations
			self.station_list = self.filterStations(stations)
			self.indexes[self.STATIONLIST] = 0
			self.showStationList()

		request = (header, kind, text, status)
		audioformat = config.plugins.shoutcast.audioformat.value
		self.rememberIndex()
		self.mode = self.STATIONLOADING
		self.pendingRequest = request
		self.reloadStationListTimer.stop()
		self.showStatus(status)
		self.runInThread("list", loaded, self.callbackStationListError, self.directory.getStations, kind, text, audioformat)

	def filterStations(self, stations):
		lowest = int(config.plugins.shoutcast.streamingrate.value)
		return [x for x in stations if not lowest or x.bitrate.isdecimal() and int(x.bitrate) >= lowest]

	def menu_pressed(self):
		if not self.visible:
			self.showWindow()
		options = [(_("Settings"), self.openSetup), (_("Search"), self.search), (_("Search for a title that is playing now"), self.searchTitle)]
		sel = self["list"].getCurrent()
		if sel:
			if self.mode == self.FAVORITELIST:
				options.extend(self.getFavoriteOptions(sel))
			elif self.mode == self.GENRELIST:
				options.append((_("Add selected genre to favorites"), self.addGenreToFavorite))
			elif self.mode == self.STATIONLIST:
				options.append((_("Add selected station to favorites"), self.addStationToFavorite))
		if self.currentStreamingURL:
			options.append((_("Add current stream to favorites"), self.addCurrentStreamToFavorite))
		if self.coverPath:
			options.append((_("Show large cover"), self.openLargeCover))
		options.append((_("Hide"), self.hideWindow))
		if self.pipAvailable:
			options.append((_("Menu PiP"), self.activatePiP))
		options.append((_("About SHOUTcast"), self.openAbout))
		self.session.openWithCallback(self.menuCallback, ChoiceBox, list=options)

	def getFavoriteOptions(self, sel):
		options = []
		if sel.config_item:
			options.append((_("Rename selected favorite"), self.renameFavorite))
			options.append((_("Remove selected favorite"), self.removeFavorite))
			options.append((_("Move selected favorite to a group"), self.selectGroup))
			if sel.config_item.type.value in ("url", "pls"):
				options.append((_("Do not play this favorite at start") if self.isStartFavorite(sel.config_item) else _("Play this favorite at start"), self.toggleStartFavorite))
		elif sel.group:
			options.append((_("Rename group"), self.renameGroup))
			options.append((_("Dissolve group, keep the favorites"), self.dissolveGroup))
		return options

	def menuCallback(self, answer):
		if answer:
			answer[1]()

	def openAbout(self):
		if self.visible:
			from .about import SHOUTcastAbout  # Only loaded when it is opened.
			self.session.open(SHOUTcastAbout)
		else:
			self.showWindow()

	def hideWindow(self):
		self.visible = False
		self.hide()

	def showWindow(self):
		self.visible = True
		self.show()

	def addGenreToFavorite(self):
		sel = self["list"].getCurrent()
		self.addFavorite(name=sel.name, text=sel.id or sel.name, favoritetype="genre")

	def addStationToFavorite(self):
		sel = self["list"].getCurrent()
		self.addFavorite(name=sel.name, text=self.PLAYLIST_URL + sel.id, favoritetype="pls", audio=sel.audio, bitrate=sel.bitrate, logo=sel.logo)

	def addCurrentStreamToFavorite(self):
		self.addFavorite(name=self.currentStreamingStation, text=self.currentStreamingURL, favoritetype="url", logo=self.logoUrl)

	def addFavorite(self, name="", text="", favoritetype="", audio="", bitrate="", logo=""):
		newFavorite = self.initFavouriteEntryConfig()
		newFavorite.name.value = name
		newFavorite.text.value = text
		newFavorite.type.value = favoritetype
		newFavorite.audio.value = audio
		newFavorite.bitrate.value = bitrate
		newFavorite.logo.value = logo
		newFavorite.save()
		self.saveFavorites()

	def saveFavorites(self):
		self.favoriteConfig.entriescount.value = len(self.favoriteConfig.Entries)
		self.favoriteConfig.entriescount.save()
		self.favoriteConfig.saveToFile(self.FAVORITE_FILE)

	def renameFavorite(self):
		self.session.openWithCallback(self.renameFavoriteFinished, VirtualKeyBoard, title=_("Enter a new name for the favorite"), text=self["list"].getCurrent().config_item.name.value)

	def renameFavoriteFinished(self, text=None):
		if text:
			item = self["list"].getCurrent().config_item
			item.name.value = text
			item.save()
			self.saveFavorites()
			self.rememberIndex()
			self.getFavoriteList()

	def isStartFavorite(self, item):
		return config.plugins.shoutcast.autoplay.value == "selected" and config.plugins.shoutcast.startfavorite.value == item.text.value

	def toggleStartFavorite(self):
		item = self["list"].getCurrent().config_item
		active = self.isStartFavorite(item)
		config.plugins.shoutcast.autoplay.value = "off" if active else "selected"
		config.plugins.shoutcast.startfavorite.value = "" if active else item.text.value
		config.plugins.shoutcast.autoplay.save()
		config.plugins.shoutcast.startfavorite.save()
		configfile.save()

	def selectGroup(self):
		current = self["list"].getCurrent().config_item.group.value
		groups = [(x, x) for x in self.getFavoriteGroups() if x != current]
		if current:
			groups.append((_("No group"), ""))
		groups.append((_("New group"), None))
		self.session.openWithCallback(self.groupSelected, ChoiceBox, title=_("Select a group"), list=groups)

	def groupSelected(self, answer):
		if answer:
			if answer[1] is None:
				self.session.openWithCallback(self.newGroupEntered, VirtualKeyBoard, title=_("Enter the name of the group"))
			else:
				self.moveToGroup([self["list"].getCurrent().config_item], answer[1])

	def newGroupEntered(self, text=None):
		if text and text.strip():
			self.moveToGroup([self["list"].getCurrent().config_item], text.strip())

	def moveToGroup(self, items, group):
		for item in items:
			item.group.value = group
			item.group.save()
		self.saveFavorites()
		self.indexes[self.FAVORITELIST] = 0
		self.getFavoriteList()

	def getGroupItems(self):
		group = self["list"].getCurrent().group
		return [x for x in self.favoriteConfig.Entries if x.group.value == group]

	def renameGroup(self):
		self.session.openWithCallback(self.renameGroupFinished, VirtualKeyBoard, title=_("Enter the name of the group"), text=self["list"].getCurrent().group)

	def renameGroupFinished(self, text=None):
		if text and text.strip():
			self.moveToGroup(self.getGroupItems(), text.strip())

	def dissolveGroup(self):
		self.moveToGroup(self.getGroupItems(), "")

	def removeFavorite(self):
		self.favoriteConfig.Entries.remove(self["list"].getCurrent().config_item)
		self.saveFavorites()
		self.rememberIndex()
		self.getFavoriteList()

	def search(self):
		self.session.openWithCallback(self.searchSHOUTcast, VirtualKeyBoard, title=_("Enter text to search for"))

	def searchSHOUTcast(self, searchstring=None):
		if searchstring:
			self.loadStationList(_("search term %s") % searchstring, "search", searchstring, _("Searching SHOUTcast for %s...") % searchstring)

	def searchTitle(self):
		self.session.openWithCallback(self.searchPlayingTitle, VirtualKeyBoard, title=_("Enter an artist or a title"), text=self.oldtitle.split(" - ")[0])

	def searchPlayingTitle(self, searchstring=None):
		if searchstring:
			self.loadStationList(_("title %s") % searchstring, "playing", searchstring, _("Searching SHOUTcast for %s...") % searchstring)

	def openSetup(self):
		self.reloadStationListTimer.stop()
		self.session.openWithCallback(self.setupFinished, SHOUTcastSetup)

	def setupFinished(self, *result):  # Setup closes without a value when nothing was changed or saved.
		if config.plugins.shoutcast.showcover.value:
			if self.oldtitle and not self.coverPath:
				self.searchCover()
			if not self.logoPath:
				self.loadLogo()
		else:
			self.dropRequest("logo")
			self.logoPath = ""
			self.forgetCover()
			self.showPicture()
		self.station_list = self.filterStations(self.allStations)  # The streaming rate can be different now.
		if self.mode == self.STATIONLIST:
			if self.loadedFormat == config.plugins.shoutcast.audioformat.value:
				self.rememberIndex()
				self.showStationList()
			else:
				self.loadStationList(*self.stationRequest)

	def callbackStationListError(self, error):
		self.showStatus(_("%s\nPress OK to try again...") % error.getErrorMessage())

	def closeScreen(self):
		self.requests.clear()
		self.reloadStationListTimer.stop()
		for coverfile in (*self.COVER_FILES, self.LARGE_COVER_FILE, self.LOGO_FILE):
			if exists(coverfile):
				unlink(coverfile)
		self.session.nav.event.remove(self.serviceEvent)
		self.session.nav.playService(self.CurrentService)
		self.streamripper.dataAvail.remove(self.streamripperDataAvail)
		self.streamripper.appClosed.remove(self.streamripperClosed)

	def searchCover(self):
		self.runInThread("cover", self.coverDownloadFinished, self.coverDownloadFailed, self.directory.fetchCover, self.oldtitle)

	def coverDownloadFailed(self, error):
		print(f"[SHOUTcast] no cover: {error.getErrorMessage()}")
		self.forgetCover()
		self.showPicture()

	def coverDownloadFinished(self, result):
		self.coverUrl, picture = result
		self.currentcoverfile = (self.currentcoverfile + 1) % len(self.COVER_FILES)  # The other file can still be in use by the decoder.
		self.coverPath = self.COVER_FILES[self.currentcoverfile]
		with open(self.coverPath, "wb") as f:
			f.write(picture)
		self.showPicture()
		self.loadLargeCover()

	def forgetCover(self):
		self.dropRequest("cover")
		self.dropRequest("largecover")
		self.coverPath = ""
		self.coverUrl = ""
		self.largeCoverPath = ""

	def loadLogo(self):
		if self.logoUrl and config.plugins.shoutcast.showcover.value:
			self.runInThread("logo", self.logoFinished, self.logoFailed, self.directory.fetchPicture, self.logoUrl)

	def logoFinished(self, picture):
		self.logoPath = self.LOGO_FILE
		with open(self.logoPath, "wb") as f:
			f.write(picture)
		if not self.coverPath:
			self.showPicture()

	def logoFailed(self, error):  # Many stations have a dead link.
		print(f"[SHOUTcast] no logo: {error.getErrorMessage()}")

	def showPicture(self):  # The cover of the title or the logo of the station.
		path = self.coverPath or self.logoPath
		if path:
			self["cover"].load(path)
		else:
			self["cover"].unload()
		self.updateTitleScreen()

	def serviceEvent(self, ev):
		service = self.session.nav.getCurrentService() if self.currentStreamingURL else None  # OpenViX does not have it right after playService().
		if ev in (iPlayableService.evTuneFailed, iPlayableService.evEOF):
			print("[SHOUTcast] playback of stream stopped")
			self.currentStreamingURL = ""
			self["titel"].setText(_("The stream has ended, playback stopped!"))
			self.updateTitleScreen()
			self.session.nav.stopService()
		elif ev == iPlayableService.evUser + 10:  # The audio format cannot be decoded.
			self.showPlayError(service, _("This receiver cannot decode %s streams!"), iServiceInformation.sTagAudioCodec)
		elif ev == iPlayableService.evUser + 12:  # GStreamer error, for example a missing plugin
			self.showPlayError(service, "%s", iServiceInformation.sUser + 12)
		elif ev in (iPlayableService.evUpdatedInfo, iPlayableService.evUpdateTags) and service:
			self.updateTitle(service.info().getInfoString(iServiceInformation.sTagTitle).replace("Title:", "")[:155])

	def updateTitle(self, title):
		if title != self.oldtitle:
			self.oldtitle = title
			text = _("Title: %s") % (title or "n/a")
			self["titel"].setText(text)
			self.summaries.setText(text, self.currentStreamingStation)
			self.forgetCover()  # It belongs to the title before.
			if config.plugins.shoutcast.showcover.value and title:
				self.updateTitleScreen()
				self.searchCover()  # The old picture stays until the new one is there.
			else:
				self.showPicture()

	def showPlayError(self, service, text, infoId):
		if service and not self.playErrorShown:  # The event can come more than once for a stream.
			self.playErrorShown = True
			text = text % service.info().getInfoString(infoId)
			print(f"[SHOUTcast] {text}")
			self.session.open(MessageBox, text, MessageBox.TYPE_ERROR, timeout=20)

	def playServiceStream(self, url):
		self.oldtitle = ""
		self.playErrorShown = False
		self["titel"].setText(_("Title: n/a"))
		self["station"].setText(_("Station: %s") % self.currentStreamingStation)
		self.updateTitleScreen()
		path = url.replace(":", "%3a")
		self.currentStreamingURL = url
		self.session.nav.playService(eServiceReference(f"4097:0:0:0:0:0:0:0:0:0:{path}"), adjust=False)
		self.loadLogo()

	def createSummary(self):
		return SHOUTcastLCDScreen

	def initFavouriteEntryConfig(self):
		entry = ConfigSubsection()
		self.favoriteConfig.Entries.append(entry)  # First, the values are loaded when the options are added.
		for name in ("name", "text", "type", "audio", "bitrate", "group", "logo"):
			setattr(entry, name, ConfigText(default=""))
		return entry


class Cover(Pixmap):
	def __init__(self):
		Pixmap.__init__(self)
		self.picload = ePicLoad()
		self.picload.PictureData.get().append(self.pictureDecoded)
		self.decoding = False
		self.waiting = None
		self.wanted = False
		self.hide()

	def load(self, filename):
		self.wanted = True
		self.waiting = filename
		if not self.decoding:
			self.decodeWaiting()

	def unload(self):
		self.wanted = False
		self.waiting = None
		self.hide()

	def decodeWaiting(self):
		filename, self.waiting = self.waiting, None
		self.decoding = False
		if filename:
			size = self.instance.size()
			self.picload.setPara((size.width(), size.height(), 1, 1, False, 1, "#00000000"))
			self.decoding = self.picload.startDecode(filename) == 0
			if not self.decoding:
				print("[SHOUTcast] failed to start decoding the cover")

	def pictureDecoded(self, picInfo=None):
		pixmap = self.picload.getData()
		if pixmap is not None and self.wanted:
			self.instance.setPixmap(pixmap)
			self.show()
		self.decodeWaiting()


class SHOUTcastTitleScreen(Screen):
	"""Base of the screens that only show the current title. For skinners: "cover" is a pixmap, "titel" and "station" are labels."""

	LARGE_COVER = False  # Load the picture in full size.

	def __init__(self, session):
		Screen.__init__(self, session)
		self["cover"] = Cover()
		self["titel"] = Label()
		self["station"] = Label()
		self.coverPath = ""

	def update(self, title, station, cover):
		self["titel"].setText(title)
		self["station"].setText(station)
		if cover != self.coverPath:
			self.coverPath = cover
			if cover:
				self["cover"].load(cover)
			else:
				self["cover"].unload()


class SHOUTcastList(GUIComponent):
	GUI_WIDGET = eListbox

	def __init__(self):
		GUIComponent.__init__(self)
		self.l = eListboxPythonMultiContent()
		self.mode = SHOUTcastWidget.GENRELIST
		self.audioText = _("Audio: %s")
		self.bitrateText = _("Bit rate: %s kbps")
		self.listenersText = _("Listeners: %s")

	def setMode(self, mode):
		self.mode = mode
		self.l.setItemHeight(self.rowHeight if mode == SHOUTcastWidget.GENRELIST else self.stationRowHeight)

	def buildEntry(self, item):
		if self.mode == SHOUTcastWidget.GENRELIST:
			if item.parentId != "0":
				name = f"     {item.name}"
			elif item.hasChilds == "true":
				name = f"+ {item.name}"
			else:
				name = item.name
			res = self.buildLine(name, self.genreLineHeight)
		elif self.mode == SHOUTcastWidget.STATIONLIST:
			res = self.buildStation(item.name, item.title, item.audio, item.bitrate, item.listeners)
		elif item.config_item:
			favorite = item.config_item
			details = favorite.name.value if favorite.type.value == "genre" else favorite.text.value
			res = self.buildStation(favorite.name.value, f"{details} ({favorite.type.value})", favorite.audio.value, favorite.bitrate.value)
		else:
			res = self.buildLine(f"+ {item.group} ({item.count})" if item.group else _("Back to all favorites"), self.stationRowHeight)
		return res

	def buildLine(self, text, height):
		return [None, (eListboxPythonMultiContent.TYPE_TEXT, 0, 0, self.l.getItemSize().width(), height, 0, RT_HALIGN_LEFT | RT_VALIGN_CENTER, text)]

	def buildStation(self, name, details, audio, bitrate, listeners=""):
		width = self.l.getItemSize().width()
		column = width // 3
		res = [
			None,
			(eListboxPythonMultiContent.TYPE_TEXT, 0, 3, width, self.lineHeight, 1, RT_HALIGN_LEFT | RT_VALIGN_CENTER, name),
			(eListboxPythonMultiContent.TYPE_TEXT, 0, self.secondLine, width, self.lineHeight, 1, RT_HALIGN_LEFT | RT_VALIGN_CENTER, details)
		]
		if audio:
			res.append((eListboxPythonMultiContent.TYPE_TEXT, 0, self.thirdLine, column, self.lineHeight, 1, RT_HALIGN_LEFT | RT_VALIGN_CENTER, self.audioText % audio))
		if listeners:
			res.append((eListboxPythonMultiContent.TYPE_TEXT, column, self.thirdLine, column, self.lineHeight, 1, RT_HALIGN_CENTER | RT_VALIGN_CENTER, self.listenersText % listeners))
		if bitrate:
			res.append((eListboxPythonMultiContent.TYPE_TEXT, width - column, self.thirdLine, column, self.lineHeight, 1, RT_HALIGN_RIGHT | RT_VALIGN_CENTER, self.bitrateText % bitrate))
		return res

	def getCurrent(self):
		cur = self.l.getCurrentSelection()
		return cur and cur[0]

	def postWidgetCreate(self, instance):
		instance.setContent(self.l)
		instance.setWrapAround(True)

	def preWidgetRemove(self, instance):
		instance.setContent(None)

	def moveToIndex(self, index):
		self.instance.moveSelectionTo(index)

	def getCurrentIndex(self):
		return self.instance.getCurrentIndex()

	def setList(self, items):
		self.l.setList(items)

	def applySkin(self, desktop, parent):
		attributes = dict(self.skinAttributes)
		font = attributes.get("font", "Regular").split(";")[0]
		self.skinAttributes = [x for x in self.skinAttributes if x[0] not in ("font", "ownSizes")]
		sizes = tuple(int(x * getSkinFactor()) for x in (20, 18, 30, 72, 22, 25, 47, 30))
		if "ownSizes" not in attributes:  # The skin of the plugin does not use the sizes for other skins, OpenViX always has some.
			sizes = parameters.get("SHOUTcastListItem", sizes)
		self.largeFont, self.smallFont, self.rowHeight, self.stationRowHeight, self.lineHeight, self.secondLine, self.thirdLine, self.genreLineHeight = sizes
		self.l.setFont(0, gFont(font, self.largeFont))
		self.l.setFont(1, gFont(font, self.smallFont))
		self.l.setBuildFunc(self.buildEntry)
		self.setMode(self.mode)
		return GUIComponent.applySkin(self, desktop, parent)


class SHOUTcastLCDScreen(ScreenSummary):  # OpenViX scales the fonts of other classes with the size of the TV screen.
	skin = """
	<screen position="0,0" size="132,64" title="SHOUTcast" resolution="132,64">
		<widget name="text1" position="2,0" size="128,14" font="Regular;10" halign="center" valign="center" noWrap="1"/>
		<widget name="text2" position="2,14" size="128,49" font="Regular;10" halign="center" valign="center"/>
	</screen>"""

	def __init__(self, session, parent):
		ScreenSummary.__init__(self, session, parent)
		self.updateSkinName()
		self["text1"] = Label("SHOUTcast")
		self["text2"] = Label("")

	def updateSkinName(self):  # Without the general ScreenSummary of the display skin.
		self.skinName = "SHOUTcastLCDScreen"

	def setText(self, text, station=""):
		self["text1"].setText((station or "SHOUTcast")[:39])
		self["text2"].setText(text[:70])


class SHOUTcastSetup(Setup):
	def __init__(self, session):
		Setup.__init__(self, session, "shoutcast", "Extensions/SHOUTcast", PluginLanguageDomain)

	def keySelect(self):
		current = self["config"].getCurrent()
		if current and current[1] is config.plugins.shoutcast.dirname:
			directory = config.plugins.shoutcast.dirname.value
			self.session.openWithCallback(self.pathSelected, LocationBox, text=_("Select the recording folder for streamripper"), currDir=directory if exists(directory) else "/media/", inhibitDirs=["/bin", "/boot", "/dev", "/etc", "/lib", "/proc", "/sbin", "/sys", "/usr", "/var"])
		else:
			Setup.keySelect(self)

	def pathSelected(self, path):
		if path:
			config.plugins.shoutcast.dirname.value = path
			self["config"].invalidateCurrent()

	def keySave(self):
		if config.plugins.shoutcast.dirname.value == "":
			config.plugins.shoutcast.dirname.value = config.plugins.shoutcast.dirname.default
		Setup.keySave(self)
