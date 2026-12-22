import os
import sys
import logging
import logging.handlers
import datetime
import configparser
import platform
import subprocess

import tkinter as tk
from tkinter import Frame, Listbox, Menu, Entry
from tkinter.ttk import Style, Scrollbar
import tkinter.messagebox as tkMessageBox

from getFlightData import getFlightData

appversion = "2026.12.0"

favorites_name = 'favorites.txt'
global_bg = "Black"
global_fg = "Gray"

log = logging.getLogger('fbcollector')


class StyledEntry(Entry):
    """ Entry box with style. 
    """
    def __init__(self, *args, **kwargs):
        Entry.__init__(self, *args, **kwargs)

        self.configure(foreground = global_fg, background = global_bg, insertbackground = global_fg, disabledbackground = global_bg, disabledforeground = "DimGray")

class flightsUI(Frame):

    def __init__(self, parent, cfg):
        Frame.__init__(self, parent, bg = global_bg)
        parent.configure(bg = global_bg)  # Set backgound color
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(0, weight=1)

        self.grid(sticky="NSEW")  # Expand frame to all directions
        self.parent = parent

        self.cfg = cfg
        self.delay = int(cfg['source']['delay']) * 1000
        self.maxrows = int(cfg['source']['maxrows'])
        self.maxcols = 100

        self.data = []

        self.initUI()
        self.updateListbox()

        # Update UI changes
        parent.update_idletasks()
        parent.update()

        return 

    def quitApplication(self):
        log.info('quitting')
        quitApp()

    def initUI(self):
        """ Initialize GUI elements.
        """

        self.parent.title("Local Flight Information")

        # Configure the style of each element
        s = Style()
        s.configure("TButton", padding=(0, 5, 0, 5), font='serif 10') 
        s.configure('TLabelframe.Label', foreground=global_fg, background=global_bg)
        s.configure('TLabelframe', foreground =global_fg, background=global_bg, padding=(3, 3, 3, 3))
        s.configure("TRadiobutton", foreground = global_fg, background = global_bg)
        s.configure("TLabel", foreground = global_fg, background = global_bg)
        s.configure("TCheckbutton", foreground = global_fg, background = global_bg)
        s.configure("Vertical.TScrollbar", background=global_bg, troughcolor = global_bg)

        self.columnconfigure(0, pad=3)
        self.rowconfigure(0, pad=3)

        # Make menu
        self.menuBar = Menu(self.parent)
        self.parent.config(menu=self.menuBar)

        # File menu
        fileMenu = Menu(self.menuBar, tearoff=0)
        fileMenu.add_command(label="Update Favorites", command=self.updateFavorites)
        fileMenu.add_separator()
        fileMenu.add_command(label="Exit", command=self.quitApplication)
        self.menuBar.add_cascade(label="File", underline=0, menu=fileMenu)

        # Listbox
        self.scrollbar = Scrollbar(self)
        self.listbox = Listbox(self, yscrollcommand=self.scrollbar.set, exportselection=0, activestyle = "none", bg = global_bg, fg = global_fg)
        self.listbox.config(height = self.maxcols)  # Listbox size
        self.listbox.config(height = self.maxrows)  # Listbox size
        self.listbox.grid(row = 0, column = 0, sticky = "NS")  # Listbox position

        self.listbox.bind('<<ListboxSelect>>', self.viewData)
        self.scrollbar.config(command = self.listbox.yview)

        if sys.platform == 'win32':
            self.listbox.config(font=('Doto',16))
        else:
            self.listbox.config(font=('Courier',16))
        self.listbox.pack(fill=tk.BOTH, expand=1)

        log.info('initUI completed')

    def updateFavorites(self):
        editTextFile()
        return 
    
    def viewData(self, rw):
        # get current row, allowing for headers
        currentrow = self.listbox.curselection()[0] - 2
        if currentrow < 0:
            return 

        currentdata = self.data[currentrow]

        alti = 0 if not currentdata['altitude'] else int(round(float(currentdata['altitude']),0))
        speed = 0 if not currentdata['ground_speed'] else int(round(float(currentdata['ground_speed']),0))

        msgstr = f'Aircraft:  {currentdata["reg_id"]}\n' \
                 f'Callsign:  {currentdata["call_sign"]}\n' \
                 f'Ident:     {currentdata["hex_ident"]}\n' \
                 f'Type:      {currentdata["type_desc"]}\n' \
                 f'Traveling  {currentdata["track"]} at {speed}kts at {alti}ft\n\n' \
                 f'Direction: {currentdata["bearing"]}\n' \
                 f'Distance:  {currentdata["dist"]}km\n\n' \
                 f'From:      {currentdata["origin"]}/{currentdata["origin_name"]}\n' \
                 f'To:        {currentdata["destination"]}/{currentdata["dest_name"]}' 

        label = tk.Label(root, text=msgstr, anchor='w', justify='left', width=35,
                     background="black", foreground="white", relief='raised', borderwidth=4)
        if sys.platform == 'win32':
            label.config(font=('Doto',16))
        else:
            label.config(font=('Courier',16))

        label.place(anchor="n", relx=0.5, y=0.1)

        label.after(5000, label.destroy)
        return 
    
    def updateListbox(self):
        """ Updates the listbox with the current entries.
        """
        try:
            log.info('getting data')
            self.data = getFlightData(self.cfg)

            if len(self.data) > 0:
                favoritesfile = os.path.join(here, favorites_name)
                favorites = open(favoritesfile,'r').readlines()
                favorites = [x.strip() for x in favorites]

                self.listbox.delete(0, tk.END)
                now = datetime.datetime.now(tz=datetime.timezone.utc)
                nowstr = now.strftime('%Y-%m-%d %H:%M:%S UTC')

                self.listbox.insert('end', f'Updated at: {nowstr}')
                self.listbox.insert('end',f'{"Code":<8s} {"From":<13s} {"To":>13s} {"Type":<17s} {"Speed":<4s}(kt) {"Alti":<4s}(ft)  ' \
                            f'{"Head":>4s} Dist Dir {"Last Seen":<10s}')

                for i, flt in enumerate(self.data):
                    secsago = min(int(now.timestamp() - float(flt['dt_logged'])),999999)
                    alti = 0 if not flt['altitude'] else int(round(float(flt['altitude']),0))
                    speed = 0 if not flt['ground_speed'] else int(round(float(flt['ground_speed']),0))
                    frm = flt['origin'] + '/' + flt['origin_name'] if flt['origin'] !='N' else''
                    dest = flt['destination'] + '/' + flt['dest_name'] if flt['destination'] !='N' else''
                    thisplane = f"{flt['call_sign']:<8s} {frm[:13].strip():<13s} {dest[:13].strip():>13s} " \
                        f"{flt['type_desc'][:17]:<17s} {speed:>4d}       {alti:>5d}    {flt['track']:>4s} " \
                        f"{flt['dist']:>5.1f} {flt['bearing']:>4s} {secsago:>7d}\n"
                    if flt['reg_id'] in favorites or flt['call_sign'] in favorites:
                        self.listbox.insert('end', thisplane)
                        self.listbox.itemconfig('end', fg='black', bg='sky blue')
                    else:
                        tag='red' if i%2 else 'green'
                        self.listbox.insert('end', thisplane)
                        self.listbox.itemconfig('end', fg=tag)
                    if i >= (self.maxrows-1):
                        break
                log.info(f'inserted {i+1} rows')
        except Exception as e:
            print(e)

        self.after(self.delay, self.updateListbox)


##########################################################################
# Non-Class functions
##########################################################################

def quitApp():
    # Cleanly exits the app
    root.quit()
    root.destroy()


def editTextFile(targfile=None):
    if targfile is None:
        here = os.path.split(__file__)[0]
        targfile = os.path.join(here, favorites_name)
    opencmd = 'open'
    if platform.system() == 'Windows':    # Windows has to be awkward
        opencmd = 'notepad.exe'
    subprocess.run([opencmd, targfile])
    return


def setupLogging(logdir, logname):
    log.setLevel(logging.INFO)

    os.makedirs(logdir, exist_ok=True)
    logname = f"{logname}_{datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.log"

    log_file = os.path.join(logdir, logname)
    handler = logging.handlers.TimedRotatingFileHandler(log_file, when='D', interval=1)  # Log to a different file each day
    handler.setLevel(logging.INFO)

    formatter = logging.Formatter(fmt='%(asctime)s-%(levelname)s-%(module)s-line:%(lineno)d - %(message)s', datefmt='%Y/%m/%d %H:%M:%S')
    handler.setFormatter(formatter)
    log.addHandler(handler)

    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.DEBUG)
    ch.setFormatter(formatter)
    log.addHandler(ch)

    return 

if __name__ == '__main__':
    cfg = configparser.ConfigParser()
    here = os.path.split(__file__)[0]
    cfg.read(os.path.join(here, './config.ini'))

    logdir = os.path.expanduser(cfg['hardware']['logdir'])
    setupLogging(logdir, 'flightsGui')

    # Log program start
    log.info("Program start")
    log.info(sys.version)
    log.info(f'app version {appversion}')

    favoritesfile = os.path.join(here, favorites_name)
    favorites = ['C-JKOA']
    if not os.path.isfile(favoritesfile):
        open(favoritesfile,'w').writelines('\n'.join(favorites))

    # Initialize main window
    root = tk.Tk()
    root.configure(background='black')
    root.title('Local Flight Information')

    screen_dims = cfg['hardware']['windowsize']
    root.geometry(f'{screen_dims}')

    app = flightsUI(root, cfg)
    root.protocol('WM_DELETE_WINDOW', app.quitApplication)

    root.mainloop()
