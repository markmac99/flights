# copyright Mark McIntyre, 2026

# GUI for getFlightData

import configparser
import os
import sys
from getFlightData import getFlightData
import tkinter as tk
import datetime
import time


if 'DISPLAY' not in os.environ and sys.platform != 'win32':
    print('application GUI must be run in a Terminal window\n')
    print('Try running \"python ./getFlightData.py\" to get a commandline version\n')
    exit(0)
cfg = configparser.ConfigParser()
here = os.path.split(__file__)[0]
cfg.read(os.path.join(here, './config.ini'))

apiKey = cfg['source']['apikey']
delay = int(cfg['source']['delay']) * 1000
maxrows = int(cfg['source']['maxrows'])

favoritesfile = os.path.join(here, 'favorites.txt')
favorites = ['C-JKOA']
if not os.path.isfile(favoritesfile):
    open(favoritesfile,'w').writelines('\n'.join(favorites))

root = tk.Tk()
root.configure(background='black')
root.title('Local Flight Information')

screen_dims = cfg['hardware']['windowsize']
root.geometry(f'{screen_dims}')

if sys.platform == 'win32':
    labl = tk.Text(root, background='black', font=('Doto',16))
else:
    labl = tk.Text(root, background='black', font=('Courier',16))
labl.pack(fill=tk.BOTH, expand=1)
labl.tag_configure("up", foreground="green")
labl.tag_configure("down", foreground="red")
labl.tag_configure("fav", foreground="black", background="sky blue")
labl.tag_configure("norm", foreground="white")

def shif():
    try:
        data = getFlightData(apiKey,cfg)

        favorites = open(favoritesfile,'r').readlines()
        favorites = [x.strip() for x in favorites]

        labl.delete('1.0', tk.END)
        now = datetime.datetime.now(tz=datetime.timezone.utc)
        nowstr = now.strftime('%Y-%m-%d %H:%M:%S UTC')
        labl.insert('end', f'Updated at: {nowstr}\n', 'norm')
        labl.insert('end',f'{"Code":<8s} {"From":<13s} {"To":>13s} {"Type":<17s} {"Speed":<4s}(kt) {"Alti":<4s}(ft)  ' \
                    f'{"Head":>4s} Dist Dir {"Last Seen":<10s}\n', 'norm')
        if len(data) == 0:
            labl.insert('end','No aircraft currently in search zone\n', 'up')
        else:
            for i, flt in enumerate(data):
                secsago = min(int(now.timestamp() - float(flt['dt_logged'])),999999)
                alti = 0 if not flt['altitude'] else int(round(float(flt['altitude']),0))
                speed = 0 if not flt['ground_speed'] else int(round(float(flt['ground_speed']),0))
                frm = flt['origin'] + '/' + flt['origin_name']
                dest = flt['destination'] + '/' + flt['dest_name']

                thisplane = f"{flt['call_sign']:<8s} {frm[:13].strip():<13s} {dest[:13].strip():>13s} " \
                    f"{flt['type_desc'][:17]:<17s} {speed:>4d}       {alti:>5d}    {flt['track']:>4s} " \
                    f"{flt['dist']:>5.1f} {flt['bearing']:>4s} {secsago:>7d}\n"
                if flt['reg_id'] in favorites or flt['call_sign'] in favorites:
                    tag = 'fav'
                else:
                    tag='up' if i%2 else 'down'
                labl.insert('end', thisplane, tag)
                if i >= (maxrows-1):
                    break
    except Exception as e:
        print(e)
    root.after(delay, shif)

labl.insert('end','Fetching data from FlightAware....\n')
shif()
labl.pack()
root.mainloop()
