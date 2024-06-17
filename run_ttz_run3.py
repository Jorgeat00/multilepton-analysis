# remove 2018 prefiring

import CMGRDF

from CMGRDF import *
from CMGRDF.collectionUtils import DefineMinMass, DefineSkimmedCollection, DefineP4

from data.trigger import trigger_definition_sequence
from utils.dataDriven import FlipRateDefine, FakeRateDefine
from data.datasets_run3 import all_data
import ROOT
ROOT.EnableImplicitMT(16)

from data.common_selections import lepton_selection, tau_selection, jet_selection_notau
eras  = ["2022", "2022EE"]
addData=True
lumi = {'2022': 8.0, "2022EE" : 26.7}




#verbosity = ROOT.Experimental.RLogScopedVerbosity(ROOT.Detail.RDF.RDFLogChannel(), ROOT.Experimental.ELogLevel.kInfo) 

ROOT.gInterpreter.Declare(open( "functions.cc").read())

                         
                         

cuts=[         AddWeight("prescaleFromSkim", "prescaleFromSkim", onData=True, onDataDriven=True),
               Cut("filters", "Flag_goodVertices && Flag_globalSuperTightHalo2016Filter && Flag_HBHENoiseFilter && Flag_HBHENoiseIsoFilter && Flag_EcalDeadCellTriggerPrimitiveFilter && Flag_BadPFMuonDzFilter && Flag_BadPFMuonFilter && Flag_ecalBadCalibFilter"),
               Cut("filters_data", "Flag_eeBadScFilter", onMC=False),
               trigger_definition_sequence, 
               Cut("trigger", "Trigger_2lss"),
               lepton_selection,
               Cut("dilep", "nLepFO>=2"),
               Cut("cleanup", "minMllFO > 20"),
               Cut("pt2515", "(LepFO_conePt[0] > 25) && (LepFO_conePt[1] > 15)"),
               Cut("TT", "(LepFO_isTight[0]) && (LepFO_isTight[1])"),
               Define( "Z_candidate_pair", "bestPairByMass( allPairs(nLepFO), LepFO_p4, 91.2)"), # gets the indices of the pair closest to 91.2
               Define( "mZ1_FO", "(LepFO_p4[Z_candidate_pair.first]+LepFO_p4[Z_candidate_pair.second]).M()"),
               Define( "nMuons", "(abs(LepFO_pdgId[0]) == 13) +(abs(LepFO_pdgId[1]) == 13) "),
               jet_selection_notau,
               Define( "NlooseLep", "Sum( LepGood_isLoose != 0)"), 
               Cut( "thirdleptonveto", "NlooseLep == 2"),
               Cut( "zpeak", "TMath::Abs( mZ1_FO - 91.16) < 15"),
               Cut( "OS", "(LepFO_pdgId[0]*LepFO_pdgId[1]) < 0"),
               AddWeight("mcWeight", "leptonSF_weight*leptonSFreco_weight*puWeight", onData=False, onDataDriven=False), #  
]

cuts_2l = Flow("SR_2l", cuts)

cuts_2l_ee = Flow("SR_2l_ee",
                  cuts,
                  Cut("ee", "nMuons==0"),
                  )
cuts_2l_em = Flow("SR_2l_em",
                  cuts,
                  Cut("em", "nMuons==1"),
                  )
cuts_2l_mm = Flow("SR_2l_mm",
                  cuts,
                  Cut("mm", "nMuons==2"),
                  )

plots_3l = [
#    Plot("nLepFO"     , "nLepFO"     , (7,-0.5,6.5), xTitle="nLepFO"),
    Plot("nJet25", "nJet25", (7,-0.5,6.5)),
    Plot("nJet30", "nJet30", (7,-0.5,6.5)),
#    Plot("mZ1_FO", "mZ1_FO", (50,0,200),logy=True),
#    Plot("mZ1_FO_onz", "mZ1_FO", (60,75,105)),
#    Plot("nMuons", "nMuons", (3,-0.5,2.5)),
#    Plot("PuppiMET_pt", "PuppiMET_pt", (50,0,200)),
    Plot("PuppiMET_corrected_pt", "PuppiMET_T1.pt(0)", (50,0,200)),
    Plot("Lep1_pt", "LepFO_pt[0]", (50,0,200)),
    Plot("Lep2_pt", "LepFO_pt[1]", (15,10,180)),
    Plot("LepFO_convVeto", "LepFO_convVeto[LepFO_isTight]", (5,-0.5,4.5)),
    Plot("LepFO_lostHits", "LepFO_lostHits[LepFO_isTight]", (5,-0.5,4.5)),
    Plot("LepFO_jetRelIso", "LepFO_jetRelIso[LepFO_isTight]", (50,0, 10)),
#    Plot("Lep2_pt_fine", "LepFO_pt[1]", (50,0,200)),
#    Plot("Lep1_eta", "LepFO_eta[0]", (50,-2.4,2.4)),
#    Plot("Lep2_eta", "LepFO_eta[1]", (50,-2.4,2.4)),

#    Plot("lepSF1", "leptonSF_weight", (50,0.7,1.3)),
#    Plot("lepSF2", "leptonSFreco_weight", (50,0.7,1.3)),

]


maker = Processor()
maker.book(all_data  , lumi, cuts_2l  , plots_3l  , eras=eras, withUncertainties=True)
maker.book(all_data  , lumi, cuts_2l_ee  , plots_3l  , eras=eras, withUncertainties=True)
maker.book(all_data  , lumi, cuts_2l_em  , plots_3l  , eras=eras, withUncertainties=True)
maker.book(all_data  , lumi, cuts_2l_mm  , plots_3l  , eras=eras, withUncertainties=True)
results=maker.runPlots()
PlotSetPrinter(topRightText="L = %(lumi).1f fb^{-1} (13 TeV)", showErrors=True).printSet(results, "plots_lepsf_{flow}/{era}",  maxRatioRange=(0.5,1.5), showRatio=True) 


