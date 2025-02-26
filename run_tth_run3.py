# --- Import libraries --- #

# PYTHON LIBRARIES
import sys
import os

import argparse
import ROOT 

# CMGRDF SPECIFIC LIBRARIES
from CMGRDF import Processor, Flow, AddWeight
from CMGRDF.plots import Plot, PlotSetPrinter
from copy import deepcopy


def add_parsing_options():
    """ This is a custom parser that allows for passing options to the code """
    parser = argparse.ArgumentParser()
    parser.add_argument('--year', dest = "year", default = "2022PreEE", help = "Select year to analyse.")
    parser.add_argument('--outfolder', dest = "outfolder", default = "plots_tth", help = "Path where to store your plots.")
    parser.add_argument('--ncores', dest = "ncores", default = 12, type = int, help = "Number of threads to be used for running.")
    parser.add_argument('--unc', dest = "run_unc", default = False, action = "store_true", help = "Run with uncertainties or not.")
    parser.add_argument('--dryrun', dest = "dryrun", default = False, action = "store_true", help = "Just prepare everything that don't book the run.")

    # Analysis dependent
    parser.add_argument('--channel', dest = "channel", default = "inclusive", help = "Channel to run.")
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
    channel = opts.channel
    dryrun = opts.dryrun
    
    eras, lumi = get_lumi_eras( year )

    ROOT.EnableImplicitMT( ncores )

    # Load the .cc functions.
    ROOT.gInterpreter.Declare( open("functions.cc").read() )
    #ROOT.gInterpreter.Declare( open("functions_tth.cc").read() )
    
    # Get the list of datasets
    from utils.auxiliars import color_msg
    from data.tth.datasets_tth import get_cmgrdf_processes, list_of_processes, mcpath, datapath # Datasets
    processes = get_cmgrdf_processes( eras, list_of_processes, mcpath, datapath, run_unc )
    
    # Main sequence    
    import data.tth.collections_tth as tth_colls # Lepton, Jet and b tag collections
    import data.tth.corrections_tth as tth_corrs

    """
    1. Define the sequence of collections and corrections to be loaded
    """
    sequence = []; weights = ["puWeight"] # these lists are updated in each of the methods below.
    tth_colls.get_common_sequence( eras, sequence, doSyst = run_unc ) 
    tth_corrs.apply_jet_veto( eras, sequence, doSyst = run_unc ) 
    tth_corrs.correct_jets( eras, sequence, doSyst = run_unc  ) 
    
    # Trigger
    tth_colls.get_trigger_sequence( eras, sequence, doSyst = run_unc )
    
    # Leptons
    tth_colls.get_lepton_sequence( eras, sequence, doSyst = run_unc )
    tth_corrs.correct_leptons( eras = eras, seq = sequence, weights = weights, doSyst = run_unc, nlep = 3)

    # taus
    #tth_colls.get_tau_sequence( eras, sequence, doSyst = run_unc )

    # Jets and b tags
    tth_colls.get_jet_sequence( eras, sequence, doSyst = run_unc )
    tth_corrs.correct_btags( eras, sequence, weights, doSyst = run_unc )


    """
    2. Configure analysis specifics 
    """
    import data.tth.cuts_tth as tth_cuts 
    from data.tth.plots_tth import tth_plots


    sequence.append( AddWeight("Weight", "*".join( weights ), onData=False) )
    # Diverge sequences
    sequence_cr3l = deepcopy( sequence )
    sequence_sr3l = deepcopy( sequence )

    sequence_cr3l.extend( tth_cuts.get_cuts_cr3l( eras ) )
    sequence_sr3l.extend( tth_cuts.get_cuts_sr3l( eras ) )


    bookers = [
        ("cr3l", sequence_cr3l),
        ("sr3l", sequence_sr3l)
    ]

    """
    3. Book the processor: load plots, weight histograms and launch run.
    """

    if dryrun: 
        sys.exit( 0 )

    maker = Processor()
    for bookname, booksequence in bookers:
        analsys_flow = Flow(bookname, booksequence)
        flow_name = f"{bookname}_{channel}"
        maker.book(
            processes,
            lumi, 
            analsys_flow,
            tth_plots,
            eras = eras,
            withUncertainties = run_unc
        )

    # This creates the plots
    results=maker.runPlots( mergeEras = True )

    # This saves the plots in the `output folder`
    PlotSetPrinter(
        topRightText="%(lumi).1f fb^{-1} (13.6 TeV)",
        showErrors=run_unc
    ).printSet(results, outfolder + "/{flow}/" + f"{year}",
        maxRatioRange=(0.5, 1.5),
        showRatio=True
    )

