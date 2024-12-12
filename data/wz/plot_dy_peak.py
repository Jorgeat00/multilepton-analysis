"""
Script to generate b tagging, c tagging and light tagging maps in WZ analysis
"""

import ROOT
import argparse
import sys, os
sys.path.append( "/nfs/fanae/user/cvico/WorkSpace/wz-run3/multilepton-analysis" )

from data.btagWPs import _btagWPs
# CMGRDF SPECIFIC LIBRARIES
from CMGRDF import Define, Cut
from CMGRDF import Processor, Flow, AddWeight
from CMGRDF.plots import Plot, PlotSetPrinter
from CMGRDF import MCSample, Process


def add_parsing_options():
    """ This is a custom parser that allows for passing options to the code """
    parser = argparse.ArgumentParser()
    parser.add_argument('--year', dest = "year", default = "2022PostEE", help = "Select year to analyse.")
    parser.add_argument('--outfolder', dest = "outfolder", default = "plots_wz", help = "Path where to store your plots.")
    parser.add_argument('--ncores', dest = "ncores", default = 12, type = int, help = "Number of threads to be used for running.")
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
    if year in ["2023", "all"]:
        eras.extend(["2023"])
        lumi["2023"] = 17.8
        
    return eras, lumi

if __name__ == "__main__":
    # Load the parsed arguments
    opts = add_parsing_options()
    year = opts.year 
    outfolder = opts.outfolder
    ncores = opts.ncores

    eras, lumi = get_lumi_eras( year )

    ROOT.gInterpreter.Declare( open( "functions.cc").read() )
    ROOT.gInterpreter.Declare( open( "functions_wz.cc").read() )

    datapath = "/lustrefs/hdd_pool_dir/nanoAODv12/geq1l_2022Run3/mvaTTHSF_run3/TnP_ntuples/Electron/"
    mcpath = "/lustrefs/hdd_pool_dir/nanoAODv12/geq1l_2022Run3/mvaTTHSF_run3/TnP_ntuples/Electron/"

    list_of_processes = [
        { "procName" : "DY", "files" : [ ("MC/DYJetsToLL/DYJetsToLL_M_50_Chunk1", 6345.99) ], "is_data" : False, "is_signal" : True,  "color" : ROOT.TColor.GetColor(255,169,14) },
        { "procName" : "EGamma", "files" : [ ("allData/EGamma", "2023", "C") ], "is_data" : True },
        { "procName" : "MuonEG", "files" : [ ("allData/MuonEG", "2023", "C") ], "is_data" : True },
    ]

    
    import utils.datasets_utilities as ds_utils
    processes = ds_utils.get_cmgrdf_processes( eras, list_of_processes, mcpath, datapath )

    import data.wz.collections_wz as wz_colls # Lepton, Jet and b tag collections
    evaluate_function = lambda func, *args : f"{func}({','.join(*args)})"
    from CMGRDF.collectionUtils import DefineSkimmedCollection, DefineP4

    sequence = [         
        #wz_colls.get_common_sequence( eras, doSyst = False ),
        Define("mvaelwp", "0.9"),
        Define("mvamuwp", "0.64"),
        
        [Define( "bTagCut_loose" , "%f"%_btagWPs[f"DeepFlav_UL{era}_L"][1], eras=[era]) for era in eras],
        [Define( "bTagCut_medium", "%f"%_btagWPs[f"DeepFlav_UL{era}_M"][1], eras=[era]) for era in eras],
        [Define( "bTagCut_tight" , "%f"%_btagWPs[f"DeepFlav_UL{era}_T"][1], eras=[era]) for era in eras],  

        Define(
            "LepGood_conePt", 
            evaluate_function( 
                "conept_run3", # branch name
                ["LepGood_pdgId", "LepGood_mvaTTH_run3", "LepGood_jetRelIso", "LepGood_pt", "mvaelwp", "mvamuwp"] # inputs
            )
        ),
        
        # Iso cuts for electrons and muons        
        Define(
            "LepGood_ttH_idEmu_cuts_E3", 
            evaluate_function(
                "ttH_idEmu_cuts_E3",
                ["LepGood_pdgId", "LepGood_hoe", "LepGood_eta", "LepGood_deltaEtaSC", "LepGood_eInvMinusPInv", "LepGood_sieie"]       
            ), 
            eras = eras
        ),

        # Loose definition
        Define(
            "LepGood_isLoose", 
            evaluate_function(
                "isLoose_wz",    
                [
                    "LepGood_conePt", 
                    "LepGood_eta+LepGood_deltaEtaSC", 
                    "LepGood_sip3d",  
                    "LepGood_dxy", 
                    "LepGood_dz", 
                    "LepGood_miniPFRelIso_all", 
                    "LepGood_pdgId", 
                    "LepGood_lostHits", 
                    "LepGood_mediumId", 
                    "LepGood_isGlobal", 
                    "LepGood_isPFcand", 
                    "LepGood_isTracker"
                ]
            ),
            eras = eras
        ),
        
        # Fakeable definition
        Define(
            "LepGood_isFO", 
            evaluate_function(
                "isFO_wz",    
                [
                    "LepGood_isLoose", 
                    "LepGood_conePt", 
                    "LepGood_jetBTagDeepFlav", 
                    "LepGood_pdgId", 
                    "LepGood_ttH_idEmu_cuts_E3", 
                    "LepGood_mvaTTH_run3", 
                    "LepGood_pt", 
                    "LepGood_jetRelIso", 
                    "bTagCut_loose", 
                    "bTagCut_medium", 
                    "LepGood_lostHits", 
                    "LepGood_convVeto", 
                    "mvaelwp", 
                    "mvamuwp"
                ]
            ),
            eras = eras
        ),
        
        # Tight definition
        Define(
            "LepGood_isTight", 
            evaluate_function(
                "isTight_wz",    
                [
                    "LepGood_isFO",
                    "LepGood_pdgId",
                    "LepGood_mvaTTH_run3",
                    "mvaelwp",
                    "mvamuwp",
                    "LepGood_jetBTagDeepFlav",
                    "bTagCut_medium"
                ]
            ),
            eras = eras
        ),    
        
        # Now define the collections
        
        # Loose
        DefineSkimmedCollection(
            "LepLoose", 
            "LepGood", 
            mask="LepGood_isLoose", 
            members = ( 'conePt',  'eta', 'phi','jetIdx', 'pdgId', 'convVeto', 'charge', 'lostHits', 'tightCharge', 'pt', 'mass', 'jetRelIso'), 
            optMembers=['genPartFlav', 'genPartIdx']
        ),
        
        # Fakeable
        DefineSkimmedCollection(
            "LepFO", 
            "LepGood", 
            mask="LepGood_isFO", 
            members=( 'conePt',  'eta', 'phi','jetIdx', 'pdgId', 'convVeto', 'isTight','charge', 'lostHits', 'tightCharge', 'pt', 'mass', 'jetRelIso'), 
            optMembers=['genPartFlav', 'genPartIdx']
        ),
        
        # Tight
        DefineSkimmedCollection(
            "LepTight", 
            "LepGood", 
            mask="LepGood_isTight", 
            members=( 'conePt',  'eta', 'phi','jetIdx', 'pdgId', 'convVeto', 'charge', 'lostHits', 'tightCharge', 'pt', 'mass', 'jetRelIso'), 
            optMembers=['genPartFlav', 'genPartIdx']
        ),
        
        # Define 4 momentum
        DefineP4("LepLoose"),
        DefineP4("LepFO"),
        DefineP4("LepTight"),

        # Tag Z1 and Z2
        Define("SFOS_loose","pairsSFOS(LepLoose_pdgId)"),
        Define("SFOS","pairsSFOS(LepFO_pdgId)"),
        Define("lepZ", "bestPairByMass(SFOS, LepFO_p4, 91.16)"),
        Define("lepW", "getUntagLep_WZ(LepFO_pdgId, lepZ.first, lepZ.second, 0)"),
            

        #wz_colls.get_jet_sequence( eras, doSyst = False ),
        Cut("filters", "Flag_goodVertices && Flag_globalSuperTightHalo2016Filter && Flag_HBHENoiseFilter && Flag_HBHENoiseIsoFilter && Flag_EcalDeadCellTriggerPrimitiveFilter && Flag_BadPFMuonDzFilter && Flag_BadPFMuonFilter && Flag_ecalBadCalibFilter"),
        Cut("dilep", "nLepFO >= 2"),
        Cut("dilep_exactly", "nLepGood < 3"),
        Cut("dielec", "abs(LepFO_pdgId[0]) == 11 && abs(LepFO_pdgId[1]) == 11"),
        Cut("alltight", "LepFO_isTight[0] && LepFO_isTight[1] "),
        Cut("lep_pt", "LepFO_pt[0] > 25 && LepFO_pt[1] > 20 "),
        Define( "mll", "(LepFO_p4[0]+LepFO_p4[1]).M()"),
        Cut("mZ", "abs(mll-91.16) < 15"),
        Cut("OS", "(LepFO_pdgId[0]*LepFO_pdgId[1]) < 0"),

    ]
    
    from utils.leptonScaleFactors  import ElectronRecoSFDefine, LeptonScaleFactorDefine
    # Add corrections
    for era in eras:
        sequence.extend([
                # ID SF (electrons and muons)
                LeptonScaleFactorDefine( 
                    nlep =  2, 
                    doSyst = True, 
                    eras = [ era ], 
                    variationName = "CMS_SMP24005"
                ),
                
                # Reco SF (electrons)
                #ElectronRecoSFDefine( 
                #    nlep = 3, 
                #    doSyst = True, 
                #    eras = [ era ], 
                #    variationName = "CMS_SMP24005_el"
                #),
                
                # Trigger SFs
                Define( "triggerSF_3l", "1" )
            ],
        )
        
    sequence += [AddWeight("Weight", "leptonSF_weight_2l", onData=False)]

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
        f"data/wz/dy_val_plots/{year}/",
        maxRatioRange=(0.5, 1.5),
        showRatio=True
    )

