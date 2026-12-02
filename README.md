# Instructions

**With a gitlab account:**

Clone this repository with the `--recursive` option, so `cmgrdf-prototype` is also cloned.

HTTPS: `git clone https://github.com/Jorgeat00/multilepton-analysis.git --recursive`

SSH: `git clone git@github.com:Jorgeat00/multilepton-analysis.git --recursive`

cmgrdf repository: https://gitlab.cern.ch/cms-analysis/general/cmgrdf/cmgrdf

**Without a gitlab account:** 

If you don't have a gitlab account clone the repository using the following steps:

Clone the repository without the submodules:

`git clone git@github.com:uniovi-hepex/multilepton-analysis.git`(or https)

`cd multilepton-analysis`

Initialize the main submodule:

`git submodule update --init cmgrdf-prototype`

Deactivate the conflictive submodule:

`git -C cmgrdf-prototype config submodule.externals/RoccoR.update none`

Initialize the rest of submodules:

`git -C cmgrdf-prototype submodule update --init --recursive`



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

