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
    from data.wz.datasets_wz import list_of_processes, mcpath, datapath, color_msg # Datasets
    import utils.datasets_utilities as ds_utils
    processes = ds_utils.get_cmgrdf_processes( eras, list_of_processes, mcpath, datapath )
    
    # Main sequence    
    sequence = []

    # Get the collection sequences (and add uncertainties if needed)
    import data.wz.collections_wz as wz_colls # Lepton, Jet and b tag collections
    sequence.extend( wz_colls.get_common_sequence( eras, doSyst = run_unc ) )
    sequence.extend( wz_colls.get_lepton_sequence( eras, doSyst = run_unc ) )
    sequence.extend( wz_colls.get_jet_sequence( eras, doSyst = run_unc ) )

    # Add normalization uncertainties to each process
    if run_unc:
        import data.wz.uncs_wz as wz_uncs
        common, procnorms = wz_uncs.get_norm_uncertainties( eras )
        
        for proc in processes:
            name = proc.name
            
            proc.normUncertainties += common
            if name not in procnorms:
                color_msg( f"ERROR: Process {name} has no norm uncertainties defined. You must at least define an empty list in the dictionaries.")
                sys.exit( 0 )
            
            proc.normUncertainties += procnorms[proc]
            
                
    
    # Define the cut sequences
    import data.wz.cuts_wz as wz_cuts # Lepton, Jet and bTag collections
    sequence.extend( wz_cuts.get_cuts_srwz( eras ) )

    # Now add additional event weight
    sequence.extend(
        [ AddWeight("Weight", "*".join( weights ), onData=False) ]
    )

    # Load plots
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

