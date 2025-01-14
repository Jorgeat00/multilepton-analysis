"""
Script to generate validate lepton corrections
"""

import ROOT
import argparse
import sys, os
sys.path.append( "/nfs/fanae/user/cvico/WorkSpace/wz-run3/multilepton-analysis" )

from data.btagWPs import _btagWPs
from CMGRDF import Define, Cut
from CMGRDF import Processor, Flow, AddWeight
from CMGRDF.plots import Plot, PlotSetPrinter
from CMGRDF import MCSample, Process

from run_wz_run3 import get_lumi_eras

def add_parsing_options():
    """ This is a custom parser that allows for passing options to the code """
    parser = argparse.ArgumentParser()
    parser.add_argument('--year', dest = "year", default = "2022PostEE", help = "Select year to analyse.")
    parser.add_argument('--doMuon', dest = "doMuon", default = False, action = "store_true",  help = "Do muon or electron peak.")
    parser.add_argument('--outfolder', dest = "outfolder", default = "plots_wz", help = "Path where to store your plots.")
    parser.add_argument('--ncores', dest = "ncores", default = 12, type = int, help = "Number of threads to be used for running.")
    return parser.parse_args()

if __name__ == "__main__":
    # Load the parsed arguments
    opts = add_parsing_options()
    year = opts.year 
    outfolder = opts.outfolder
    doMuon = opts.doMuon
    ncores = opts.ncores

    ROOT.EnableImplicitMT( ncores )
    eras, lumi = get_lumi_eras( year )

    ROOT.gInterpreter.Declare( open( "functions.cc").read() )
    ROOT.gInterpreter.Declare( open( "functions_wz.cc").read() )

    # Get the list of datasets
    mcpath = "/lustrefs/hdd_pool_dir/nanoAODv12/wz-run3/trees_v5/skim_less3l/mc/"
    datapath = "/lustrefs/hdd_pool_dir/nanoAODv12/wz-run3/trees_v5/*/data/"


    list_of_processes = [
        # Data
        #  Process Name                                 Files to include   Era    Subera         is data?

        # 2022 (PreEE)
        { "procName" : "DoubleMuon_Run2022C", "files" : [ ("DoubleMuon_Run2022C", "2022", "C") ],   "is_data" : True  },
        { "procName" : "SingleMuon_Run2022C", "files" : [ ("SingleMuon_Run2022C", "2022", "C") ],   "is_data" : True  },
        { "procName" : "EGamma_Run2022C", "files" : [ ("EGamma_Run2022C", "2022", "C") ], "is_data" : True  },
        { "procName" : "EGamma_Run2022D", "files" : [ ("EGamma_Run2022D", "2022", "D") ], "is_data" : True  },
        { "procName" : "Muon_Run2022C",   "files" : [ ("Muon_Run2022C", "2022", "C") ],   "is_data" : True  },
        { "procName" : "Muon_Run2022D",   "files" : [ ("Muon_Run2022D", "2022", "D") ],   "is_data" : True  },
        { "procName" : "MuonEG_Run2022C", "files" : [ ("MuonEG_Run2022C", "2022", "C") ], "is_data" : True  },
        { "procName" : "MuonEG_Run2022D", "files" : [ ("MuonEG_Run2022D", "2022", "D") ], "is_data" : True  },

        # 2022 (PostEE)
        { "procName" : "EGamma_Run2022E", "files" : [ ("EGamma_Run2022E", "2022EE", "E") ], "is_data" : True  },
        { "procName" : "EGamma_Run2022F", "files" : [ ("EGamma_Run2022F", "2022EE", "F") ], "is_data" : True  },
        { "procName" : "EGamma_Run2022G", "files" : [ ("EGamma_Run2022G", "2022EE", "G") ], "is_data" : True  },
        { "procName" : "MuonEG_Run2022E", "files" : [ ("MuonEG_Run2022E", "2022EE", "E") ], "is_data" : True  },
        { "procName" : "MuonEG_Run2022F", "files" : [ ("MuonEG_Run2022F", "2022EE", "F") ], "is_data" : True  },
        { "procName" : "MuonEG_Run2022G", "files" : [ ("MuonEG_Run2022G", "2022EE", "G") ], "is_data" : True  },
        { "procName" : "Muon_Run2022E", "files" : [ ("Muon_Run2022E", "2022EE", "E") ], "is_data" : True  },
        { "procName" : "Muon_Run2022F", "files" : [ ("Muon_Run2022F", "2022EE", "F") ], "is_data" : True  },
        { "procName" : "Muon_Run2022G", "files" : [ ("Muon_Run2022G", "2022EE", "G") ], "is_data" : True  },

        {   
            "procName" : "DY", 
            "files" : [
                ("DYto2L_2Jets_MLL_50", 6345.99),
                ("DYto2L_2Jets_MLL_10to50", 19982.5),
            ], 
            "is_data" : False, "is_signal" : True,  "color" : ROOT.TColor.GetColor(113,117,129)
        }
    ]

    import utils.datasets_utilities as ds_utils
    processes = ds_utils.get_cmgrdf_processes( eras, list_of_processes, mcpath, datapath )
    
    # Main sequence    
    import data.wz.collections_wz as wz_colls # Lepton, Jet and b tag collections
    import data.wz.corrections_wz as wz_corrs
    
    """
    1. Define the sequence of collections and corrections to be loaded
    """
    sequence = []; weights = [] # these lists are updated in each of the methods below.
    wz_colls.get_common_sequence( eras, sequence, doSyst = False ) 
    wz_corrs.apply_jet_veto( eras, sequence, doSyst = True) 
    wz_corrs.correct_jets( eras, sequence, doSyst = True ) 
    
    # Leptons
    wz_colls.get_lepton_sequence( eras, sequence, doSyst = False )
    wz_corrs.correct_leptons( eras = eras, seq = sequence, weights = weights, doSyst = True, nlep = 2)
    
    # Jets and b tags
    wz_colls.get_jet_sequence( eras, sequence, doSyst = False )
    #sequence.extend( wz_corrs.correct_btags( eras, sequence, weights, doSyst = run_unc ) )

    # Add the weights as a string
    sequence += [ AddWeight("Weight", "*".join( weights ), onData = False)]

    import data.wz.cuts_wz as wz_cuts 
    sequence.extend( wz_cuts.get_cuts_dy( eras ) )

    if doMuon:
        sequence.append( Cut("flav_ee", "abs(LepFO_pdgId[0]) == 13 && abs(LepFO_pdgId[1]) == 13") )
    else:
        sequence.append( Cut("flav_ee", "abs(LepFO_pdgId[0]) == 11 && abs(LepFO_pdgId[1]) == 11") )
        
    
    flow = Flow('selection', sequence)

    plots = [
        Plot("zmass", "mll", (50, 75.0, 105.0)),
        Plot("lep1_pt", "LepFO_pt[0]", (20, 10.0, 180.0)),
        Plot("lep2_pt", "LepFO_pt[1]", (20, 10.0, 180.0)),
        Plot("lep1_eta", "LepFO_eta[0]", (20, -2.5, 2.5)),
        Plot("lep2_eta", "LepFO_eta[1]", (20, -2.5, 2.5)),
    ]

    maker = Processor()
    maker.book(
        processes, 
        lumi, 
        flow, 
        plots, 
        eras = eras
    )
    
    results=maker.runPlots()

    PlotSetPrinter(
        topRightText="%(lumi).1f fb^{-1} (13.6 TeV)",
        showErrors=True
    ).printSet(
        results, 
        f"data/wz/dy_val_plots/{year}/{'muon' if doMuon else 'electron'}",
        maxRatioRange=(0.5, 1.5),
        showRatio=True
    )

