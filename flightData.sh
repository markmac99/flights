#!/bin/bash

here="$( cd "$(dirname "$0")" >/dev/null 2>&1 ; pwd -P )"

source ~/miniconda3/etc/profile.d/conda.sh
conda activate flights

cd $here
python $here/gui.py