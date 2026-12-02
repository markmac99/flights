# copyright Mark McIntyre, 2026

# test_flights.py

import os
import configparser

from getFlightData import readAircraftTypeFile, saveAircraftTypeFile
from getFlightData import getAircraftTypeCode, getAircraftTypeName, getFlightData


cfg = configparser.ConfigParser()
cfg.read(os.path.join('.', 'config.ini'))
apiKey = cfg['flightaware']['apikey']


def test_loadAcFile():
    acmaps = readAircraftTypeFile()
    assert len(acmaps[0]) > 0
    assert len(acmaps[0]) == len(acmaps[1])

def test_saveEmptyAcFile():
    assert saveAircraftTypeFile([]) == 0

def test_saveEmptyAclist():
    assert saveAircraftTypeFile([[],[]]) == 0

def test_saveGoodAcFile():
    acmaps = readAircraftTypeFile()
    lenmaps = len(acmaps[0])
    assert saveAircraftTypeFile(acmaps) == lenmaps

def test_getGoodTypeCode():
    actype = 'B77'
    fa_flight_id = "GMILS-1796200734-adhoc-790p"
    assert getAircraftTypeCode(actype, fa_flight_id, apiKey) == 'B77'

def test_getMissingFlightInfo():
    actype = None
    fa_flight_id = "GMILS-1796200734-adhoc-790p"
    assert getAircraftTypeCode(actype, fa_flight_id, apiKey) == 'G-MILS'

def test_getMissingTypeCode():
    actype = None
    fa_flight_id = "RRR2227-1796071710-eb-280p"
    assert getAircraftTypeCode(actype, fa_flight_id, apiKey) == 'ZZ-336'

def test_getGoodAircraftTypeName():
    actype = 'B77'
    acmaps = readAircraftTypeFile()
    typename, acmaps = getAircraftTypeName(actype, acmaps, apiKey)
    assert typename == 'Boeing 777'

def test_getMissingAircraftTypeName():
    actype = 'XXX'
    acmaps = readAircraftTypeFile()
    orig_len = len(acmaps[0])
    typename, acmaps = getAircraftTypeName(actype, acmaps, apiKey)
    assert typename == 'Unknown'
    assert len(acmaps[0]) > orig_len
    assert acmaps[1][-1] == 'Unknown'

def test_getFlightData():
    res = getFlightData(apiKey, cfg)
    assert res
