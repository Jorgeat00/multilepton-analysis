# --- Import libraries --- #

# PYTHON LIBRARIES
import sys
import os

import argparse
import ROOT 
from copy import deepcopy 
from datetime import datetime

# CMGRDF SPECIFIC LIBRARIES
from CMGRDF import Processor, Flow, AddWeight
from CMGRDF.plots import Plot, PlotSetPrinter
from utils.auxiliars import color_msg


def add_parsing_options():
    """ This is a custom parser that allows for passing options to the code """
    parser = argparse.ArgumentParser()
    parser.add_argument('--year', dest = "year", default = "2022PreEE", help = "Select year to analyse.")
    parser.add_argument('--outfolder', dest = "outfolder", default = "plots_wz", help = "Path where to store your plots.")
    parser.add_argument('--ncores', dest = "ncores", default = 12, type = int, help = "Number of threads to be used for running.")
    parser.add_argument('--unc', dest = "run_unc", default = False, action = "store_true", help = "Run with uncertainties or not.")
    parser.add_argument('--dryrun', dest = "dryrun", default = False, action = "store_true", help = "Just prepare everything that don't book the run.")

    # Analysis dependent
    parser.add_argument('--channels', dest = "channels", default = ["inclusive"], action = "append", help = "Channels to plot.")
    parser.add_argument('--blind', dest = "blind", default = False, action = "store_true", help = "Blind data or no")
    return parser.parse_args()

def get_lumi_eras( year ):
    """ Return dictionary with inputs for eras and lumi norm """
    eras = []
    lumi = {}
    if year in ["2022PreEE", "all"] :
        eras.extend(["2022"])
        lumi["2022"] = 8.0
    if year in ["2022PostEE", "all"]:
        eras.extend(["2022EE"])
        lumi["2022EE"] = 26.7
    return eras, lumi

# ----- Code actually starts here ----- # 
if __name__ == "__main__":
    # Load the parsed arguments
    opts = add_parsing_options()
    year = opts.year 
    outfolder = opts.outfolder
    ncores = opts.ncores
    run_unc = opts.run_unc
    channels = opts.channels
    
    eras, lumi = get_lumi_eras( year )

    ROOT.EnableImplicitMT( ncores )

    # Load the .cc functions.
    ROOT.gInterpreter.Declare( open("functions.cc").read() )
    ROOT.gInterpreter.Declare( open("functions_wz.cc").read() )
    
    # Get the list of datasets
    from utils.auxiliars import color_msg
    from data.wz.datasets_wz import list_of_processes, mcpath, datapath
    from utils.dataset_utilities import get_cmgrdf_processes  # Datasets
    
    processes = get_cmgrdf_processes( eras, list_of_processes, mcpath, datapath, run_unc )
    
    # Main sequence    
    import data.wz.collections_wz as wz_colls # Lepton, Jet and b tag collections
    import data.wz.corrections_wz as wz_corrs

    """
    1. Define the sequence of collections and corrections to be loaded
    """
    main_sequence = []; weights = ["puWeight"] # these lists are updated in each of the methods below.
    wz_colls.get_common_sequence( eras, main_sequence, doSyst = run_unc ) 
    wz_corrs.apply_jet_veto( eras, main_sequence, doSyst = run_unc ) 
    wz_corrs.correct_jets( eras, main_sequence, doSyst = run_unc  ) 
    
    # Leptons
    wz_colls.get_lepton_sequence( eras, main_sequence, doSyst = run_unc )
    wz_corrs.correct_leptons( eras = eras, seq = main_sequence, weights = weights, doSyst = run_unc, nlep = 3)
 
    # Jets and b tags
    wz_colls.get_jet_sequence( eras, main_sequence, doSyst = run_unc )
    #wz_corrs.correct_btags( eras, main_sequence, weights, doSyst = run_unc )

    # Finally add the weights
    main_sequence.append( AddWeight("Weight", "*".join( weights ), onData=False) )

    """
    2. Configure each region of the analysis 
    """
    import data.wz.cuts_wz as wz_cuts 
    import data.wz.plots_wz as wz_plots

    
    bookers = [
        { 
            "region" : "srwz", 
            "cuts": wz_cuts.get_cuts_wz, 
            "plots" : wz_plots.srwz_plots
        },
        { 
            "region": "crzz", 
            "cuts": wz_cuts.get_cuts_wz, 
            "plots" : wz_plots.crzz_plots
        },
        { 
            "region": "crttz", 
            "cuts": wz_cuts.get_cuts_wz, 
            "plots" : wz_plots.crttz_plots
        },
        { 
            "region": "crxgamma", 
            "cuts": wz_cuts.get_cuts_wz, 
            "plots" : wz_plots.crxgamma_plots
        }
    ]
    
    maker = Processor()

    # Iterate over bookers
    for booker in bookers:
        
        region = booker["region"]
        cuts = booker["cuts"]
        plots = booker["plots"]
        
        for channel in channels:
            
            color_msg( f"Booking channel {channel}", color = "green")
            sequence_copy = deepcopy( main_sequence )

            flow_name = f"{region}/{channel}"
            
            cuts_ch = cuts( region = region, eras = eras, channel = channel )
            sequence_copy.extend( cuts_ch )
            analysis_flow = Flow( flow_name, sequence_copy )  
            maker.book(
                processes,
                lumi, 
                analysis_flow,
                list( plots.values() ),
                eras = eras,
                withUncertainties = run_unc
            )
        
        
    # This creates the plots
    results = maker.runPlots()# mergeEras = True )

    # This saves the plots in the `output folder`
    PlotSetPrinter(
        topRightText="%(lumi).1f fb^{-1} (13.6 TeV)",
        showErrors=run_unc
    ).printSet(
        results, 
        outfolder + "/{flow}/{era}",
        maxRatioRange=(0.5, 1.5),
        showRatio=True
    )

