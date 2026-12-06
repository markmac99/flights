# README for flights

This application retrieves flight data from my local ADSB receiver within a specified box and prints a list of aircraft
details onscreen refreshing every 15 seconds.

Note: you cant really use it outside my network as you need access to my ADSB receiver and an API key for my api.

Sorry.

However, i am sure you can figure out from this, and from the associated repo.

## Installation

Next extract all files from the repo.
Copy `config.ini.sample` to `config.ini`.
Edit the config file, add the api key, and set your latitude and longitude.
The search range and refresh period can be left as-is.

## Font Installation

If you're installing on Linux or Raspberry Pi a Courier font will be used.

For other OSes follow the standard instructions for that OS to install the Doto font.

* [MacOS](https://support.apple.com/en-us/HT201749)
* [Windows](https://support.microsoft.com/en-us/help/314960/how-to-install-or-remove-a-font-in-windows)

## Run the application

Open a Terminal window, navigate to ~/source/flights, and type

``` bash
./flightData.sh
```
