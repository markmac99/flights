# README for flights

This application retrieves flight data within a specified box and prints a list of aircraft
details in a Tkinter window, refreshing every 15 seconds.

## Setup

Extract all files from the repo.
Rename `config.ini.sample` to `config.ini`, and `acnames.txt.sample` to `acnames.txt`
Add your FlightAware API key in `config.ini`, and set your latitude and longitude.
The search range can be left as-is.

Run the application

``` bash
./flightData.sh
```

## Troubleshooting

Sometimes, a flight will come up with the callsign instead of the Flight code and Type. This happens because
the flight is missing information in the feed from FlightAware.

You can work around this by adding a row in `acnames.txt` containing the callsign and aircraft type eg

``` bash
RRR2227 = KC2 Voyager
```
