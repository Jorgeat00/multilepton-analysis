# Instructions

Clone this repository with the `--recursive` option, so `cmgrdf-prototype` is also cloned.

git clone 

# Installation
`source /cvmfs/sft.cern.ch/lcg/views/LCG_110/x86_64-el9-gcc15-opt/setup.sh`

cd multilepton-analysis
cd cmgrdf-prototype
make -j 8
eval $(make env)

cd -

python run_dy.py

