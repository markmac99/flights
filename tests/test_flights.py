# copyright Mark McIntyre, 2026

# test_flights.py

import os
import configparser

from getFlightData import getFlightData


cfg = configparser.ConfigParser()
cfg.read(os.path.join('.', 'config.ini'))
apiKey = cfg['flightaware']['apikey']


def test_getFlightData():
    res = getFlightData(apiKey, cfg)
    if '429' in res:
        assert True
    else:
        assert res
