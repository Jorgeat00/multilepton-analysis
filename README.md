# Instructions

Clone this repository with the `--recursive` option, so `cmgrdf-prototype` is also cloned.

HTTPS: `git clone https://github.com/Jorgeat00/multilepton-analysis.git --recursive`

SSH: `git clone git@github.com:Jorgeat00/multilepton-analysis.git --recursive`

cmgrdf repository: https://gitlab.cern.ch/cms-analysis/general/cmgrdf/cmgrdf

# Installation
```bash
source /cvmfs/sft.cern.ch/lcg/views/LCG_110/x86_64-el9-gcc15-opt/setup.sh

cd multilepton-analysis
cd cmgrdf-prototype
make -j 8
eval $(make env)

cd -
```
# Code execution

To start with the DY tutorial run and follow this code:
`python run_dy.py`

To start with the ttbar analysis example run the following code:
`python run_analysis.py`

