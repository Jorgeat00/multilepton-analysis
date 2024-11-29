cards=$1
what=$2 # run or collect

pushd $cards

if [ "$what" == "run" ]; then
    for op in ctWI ctZI; do
        for wps in wps wps_quad; do
            combineTool.py -M Impacts -d ${wps}.root --doInitialFit --robustFit 1  -t -1 -m 1 -n ${op}_${wps}  --redefineSignalPOIs ${op}
            combineTool.py -M Impacts -d ${wps}.root --doFits       --robustFit 1  -t -1 -m 1 -n ${op}_${wps}  --redefineSignalPOIs ${op} --task-name impacts_${op}_${wps}  --job-mode condor --sub-opts='+MaxRuntime=1000 \n +AccountingGroup = "group_u_CMST3.all"' # --parallel 16  #
        done
    done
            
        
elif [ "$what" == "collect" ]; then
    for op in ctWI ctZI; do
        for wps in wps wps_quad; do
            combineTool.py -M Impacts -d ${wps}.root -o impacts_${op}_${wps}.json -t -1 -m 1 -n ${op}_${wps} --redefineSignalPOIs ${op}
            plotImpacts.py -i impacts_${op}_${wps}.json -o impacts_${op}_${wps}
        done
    done
fi
