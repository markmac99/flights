# copyright Mark McIntyre, 2026

# GUI for getFlightData

import configparser
import os
import sys
from getFlightData import readAircraftTypeFile, getFlightData
import tkinter as tk
import datetime
import time


if 'DISPLAY' not in os.environ and sys.platform != 'win32':
    print('application GUI must be run in a Terminal window\n')
    print('Try running \"python ./getFlightData.py\" to get a terminal version\n')
    exit(0)
cfg = configparser.ConfigParser()
here = os.path.split(__file__)[0]
cfg.read(os.path.join(here, './config.ini'))
acmaps = readAircraftTypeFile()
apiKey = cfg['flightaware']['apikey']

root = tk.Tk()
root.configure(background='black')
root.title('Local Flight Information')

screen_dims = cfg['hardware']['windowsize']
print(f'screen dimensions {screen_dims}')
root.geometry(f'{screen_dims}')

if sys.platform == 'win32':
    labl = tk.Text(root, background='black', font=('Doto',16))
else:
    labl = tk.Text(root, background='black', font=('Courier',16))
labl.pack(fill=tk.BOTH, expand=1)
labl.tag_configure("up", foreground="green")
labl.tag_configure("down", foreground="red")
labl.tag_configure("norm", foreground="white")

delay = int(cfg['flightaware']['delay']) * 1000

def shif():
    try:
        data = getFlightData(apiKey,cfg)

        labl.delete('1.0', tk.END)
        now = datetime.datetime.now(tz=datetime.timezone.utc)
        nowstr = now.strftime('%Y-%m-%d %H:%M:%S UTC')
        labl.insert('end', f'Updated at: {nowstr}\n', 'norm')
        if len(data) > 0:
            if 'No aircraft' in data[0]['id']:
                labl.insert('end','No aircraft currently in search zone\n', 'up')
            else:
                for i, flt in enumerate(data):
                    thisplane = f"{flt['id']:7s} From {flt['from'][:15].strip():15s} to {flt['to'][:15].strip():15s} " \
                        f"{flt['type'][:17]:17s} Spd/Dir/Alt: {flt['spd']:3d} / {flt['heading']:3d} / {flt['alti']:5d}\n"
                    tag='up' if i%2 else 'down'
                    labl.insert('end',thisplane, tag)
                    if flt['id'] == flt['type']:
                        print('unknown type:', flt)
    except Exception as e:
        print(e)
    root.after(delay, shif)

labl.insert('end','Fetching data from FlightAware....\n')
time.sleep(2)
shif()
labl.pack()
root.mainloop()
