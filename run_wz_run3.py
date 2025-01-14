# --- Import libraries --- #

# PYTHON LIBRARIES
import sys
import argparse
import ROOT 

# CMGRDF SPECIFIC LIBRARIES
from CMGRDF import Processor, Flow, AddWeight
from CMGRDF.plots import Plot, PlotSetPrinter

def add_parsing_options():
    """ This is a custom parser that allows for passing options to the code """
    parser = argparse.ArgumentParser()
    parser.add_argument('--year', dest = "year", default = "2022PostEE", help = "Select year to analyse.")
    parser.add_argument('--outfolder', dest = "outfolder", default = "plots_wz", help = "Path where to store your plots.")
    parser.add_argument('--ncores', dest = "ncores", default = 12, type = int, help = "Number of threads to be used for running.")
    parser.add_argument('--runUnc', dest = "run_unc", default = False, action = "store_true", help = "Run with uncertainties or not.")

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
    #if year in ["2023", "all"]:
    #    eras.extend(["2023"])
    #    lumi["2023"] = 17.8
        
    return eras, lumi

# ----- Code actually starts here ----- # 
if __name__ == "__main__":
    # Load the parsed arguments
    opts = add_parsing_options()
    year = opts.year 
    outfolder = opts.outfolder
    ncores = opts.ncores
    run_unc = opts.run_unc
    
    eras, lumi = get_lumi_eras( year )

    weights = ["puWeight", "leptonSF_weight_3l", "leptonSFreco_weight_3l"]
    ROOT.EnableImplicitMT( ncores )

    # Load the .cc functions.
    ROOT.gInterpreter.Declare( open("functions.cc").read() )
    ROOT.gInterpreter.Declare( open("functions_wz.cc").read() )
    
    # Get the list of datasets
    from data.wz.datasets_wz import list_of_processes, mcpath, datapath # Datasets
    import utils.datasets_utilities as ds_utils
    processes = ds_utils.get_cmgrdf_processes( eras, list_of_processes, mcpath, datapath )
    
    # Main sequence    
    import data.wz.collections_wz as wz_colls # Lepton, Jet and b tag collections
    import data.wz.corrections_wz as wz_corrs
    """
    1. Define the sequence of collections and corrections to be loaded
    """
    sequence = []
    sequence.extend( wz_colls.get_common_sequence( eras, doSyst = run_unc ) )
    sequence.extend( wz_corrs.apply_jet_veto( eras, doSyst = True) )
    sequence.extend( wz_corrs.correct_jets( eras, doSyst = True ) )
    
    # Leptons
    sequence.extend( wz_colls.get_lepton_sequence( eras, doSyst = run_unc ) )
    sequence.extend( wz_corrs.correct_leptons( eras = eras, doSyst = True, nlep = 3)) 
    
    # Jets and b tags
    sequence.extend( wz_colls.get_jet_sequence( eras, doSyst = run_unc ) )
    #sequence.extend( wz_corrs.correct_btags( eras, doSyst = run_unc ) )

    """
    2. Define the sequence of cuts to define the selection
    """
    import data.wz.cuts_wz as wz_cuts 
    sequence.extend( wz_cuts.get_cuts_srwz( eras ) )

    
    """
    3. Book the processor: load plots, weight histograms and launch run.
    """
    sequence.append( AddWeight("Weight", "*".join( weights ), onData=False) )

    from data.wz.plots_wz import plots_wz
    flow_srwz = Flow("srwz", sequence)

    maker = Processor()

    maker.book(
        processes,
        lumi, 
        flow_srwz,
        plots_wz,
        eras = eras,
        withUncertainties = run_unc
    )

    # This creates the plots
    results=maker.runPlots( mergeEras = True )


    # This saves the plots in the `output folder`
    # One can find more about this in `cmgrdf-prototype/python/CMGRDF/plots.py`.
    PlotSetPrinter(
        topRightText="%(lumi).1f fb^{-1} (13.6 TeV)",
        showErrors=run_unc
    ).printSet(results, outfolder + f"/{year}/",
        maxRatioRange=(0.5, 1.5),
        showRatio=True
    )

