#!/bin/bash

# copyright Mark McIntyre, 2023-

# install service 

here="$( cd "$(dirname "$0")" >/dev/null 2>&1 ; pwd -P )"
cd $here

sudo cp flightdata.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable flightdata
sudo systemctl start flightdata
