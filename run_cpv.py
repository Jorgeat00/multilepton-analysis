# remove 2018 prefiring

import CMGRDF

from CMGRDF import *
from CMGRDF.collectionUtils import DefineMinMass, DefineSkimmedCollection, DefineP4
from data.btagWPs import _btagWPs
from data.trigger import trigger_definition_sequence
from utils.dataDriven import FlipRateDefine, FakeRateDefine
from data.datasets import data_3l
import ROOT
ROOT.EnableImplicitMT()

eras  = ["2018"]
addData=True
lumi = {'2018': 59.7}


run2eras=[ "2016APV", "2016", "2017", "2018"]


ROOT.gInterpreter.Declare(open( "functions.cc").read())

lepton_selection = [
    [Define( "bTagCut_loose" , "%f"%_btagWPs[f"DeepFlav_UL{era}_L"][1], eras=[era]) for era in run2eras],
    [Define( "bTagCut_medium", "%f"%_btagWPs[f"DeepFlav_UL{era}_M"][1], eras=[era]) for era in run2eras],
    Define(  "LepGood_conePt", "conept_TTH( LepGood_pdgId, LepGood_mediumId, LepGood_mvaTTHUL, LepGood_jetRelIso, LepGood_pt)"),
    Define(  "LepGood_ttH_idEmu_cuts_E3", "ttH_idEmu_cuts_E3( LepGood_pdgId, LepGood_hoe, LepGood_eta, LepGood_deltaEtaSC,LepGood_eInvMinusPInv,LepGood_sieie )"),
    Define(  "LepGood_isLoose", "isLoose( LepGood_miniPFRelIso_all, LepGood_sip3d, LepGood_pdgId, LepGood_lostHits, LepGood_looseId)"),
    Define(  "LepGood_isFO", "(LepGood_isLoose) & (isFO_TTH( LepGood_conePt, LepGood_jetBTagDeepFlav, LepGood_pdgId, LepGood_ttH_idEmu_cuts_E3, LepGood_mvaTTHUL, LepGood_pt, LepGood_jetRelIso, LepGood_mvaFall17V2noIso_WP90, bTagCut_loose, bTagCut_medium))"),
    Define(  "LepGood_isTight", "isTight( LepGood_isFO, LepGood_pdgId, LepGood_mediumId, LepGood_mvaTTHUL)"),
    DefineSkimmedCollection( "LepFO", "LepGood", mask="LepGood_isFO", members=( 'conePt',  'eta', 'phi','jetIdx', 'pdgId', 'convVeto', 'isTight','charge', 'lostHits', 'tightCharge', 'pt', 'mass'), optMembers=['genPartFlav']),
    DefineP4("LepFO"),
    DefineMinMass("minMllFO", "LepFO"),
    Define(  "nLepTight", "Sum(LepFO_isTight > 0)")
    
]

tau_selection=[
    [Define(f"LepLooseForTauCleaning_{x}", f"LepGood_{x}[(LepGood_miniPFRelIso_all < 0.4) & (LepGood_sip3d < 8) & ((abs(LepGood_pdgId)!=11) | (LepGood_lostHits<=1)) & ((abs(LepGood_pdgId)!=13) or (LepGood_looseId != 0))]") for x in [ 'eta', 'phi']],
    Define("Tau_isClean", "cleanByDR(Tau_eta, Tau_phi, LepLooseForTauCleaning_eta, LepLooseForTauCleaning_phi,0.3)"),
    Define("Tau_isSelFO", "(Tau_pt > 20) & (abs(Tau_eta) < 2.3) & (abs(Tau_dxy) < 1000) & (abs(Tau_dz) < 0.2) & ((Tau_idDeepTau2017v2p1VSjet  & 2) != 0)"),  # VVLoose WP
    Define("Tau_isFO", "(Tau_isClean & Tau_isSelFO)"),
    Define("TauFO_jetIdx", "Tau_jetIdx[Tau_isFO]"),
    Define("nTauFO", "Sum( Tau_isFO != 0)"),
    Define("TauFO_eta", "Tau_eta[Tau_isFO]"),
]

jet_selection=[
    Define("Jet_isSelected", "(Jet_pt > 20) & (cleanByIndex(nJet,LepFO_jetIdx>=0, LepFO_jetIdx)) & (cleanByIndex(nJet,TauFO_jetIdx>=0,TauFO_jetIdx)) & (Jet_jetId > 0)"),
    Define("nJet25", "Sum( (Jet_isSelected & (Jet_pt>25) & (abs(Jet_eta) < 2.4)) > 0)"),
    [Define(f"SelJet_{x}", f"Jet_{x}[Jet_isSelected & (Jet_pt>25) & (abs(Jet_eta) < 2.4)]") for x in  [ 'eta', 'phi', 'pt']],
]
                         
                         
event_selection_3l=[
    Cut("trilep", "nLepFO>=3"),
    Cut("exclusive", "nLepTight <= 3"),
    Cut("cleanup", "minMllFO > 12"),
    Cut("trigger", "Trigger_3l"),
    Cut("filters", "Flag_goodVertices && Flag_globalSuperTightHalo2016Filter && Flag_HBHENoiseFilter && Flag_HBHENoiseIsoFilter && Flag_EcalDeadCellTriggerPrimitiveFilter && Flag_BadPFMuonDzFilter && Flag_BadPFMuonFilter"),
    Cut("filters_no2016", "Flag_ecalBadCalibFilter", eras=[2016]),
    Cut("filters_data", "Flag_eeBadScFilter", onMC=False),
    Cut("pt251515", "LepFO_conePt[0]>25  && LepFO_conePt[1]>15  && LepFO_conePt[2]>15"),
    Cut("TTT", " LepFO_isTight[0] && LepFO_isTight[1] && LepFO_isTight[2]"),
    Define( "Z_candidate_pair", "bestPairByMass( allPairs(nLepFO), LepFO_p4, 91.2)"), # gets the indices of the pair closest to 91.2
    Define( "mZ1_FO", "(LepFO_p4[Z_candidate_pair.first]+LepFO_p4[Z_candidate_pair.second]).M()"),
    #Cut("Z_veto", "abs(mZ1_FO-91.2)>10"),
    #Cut("met LD", "nJet25 >= 4 || MET_pt > 30 + 15*(mZ1_Recl > 0)"),
    Cut("q1", "abs(LepFO_charge[0]+LepFO_charge[1]+LepFO_charge[2]) == 1"),
    Cut("ele conv cuts", "(abs(LepFO_pdgId[0])!=11 || (LepFO_convVeto[0] && LepFO_lostHits[0]==0)) && (abs(LepFO_pdgId[1])!=11 || (LepFO_convVeto[1] && LepFO_lostHits[1]==0)) && (abs(LepFO_pdgId[2])!=11 || (LepFO_convVeto[2] && LepFO_lostHits[2]==0))"),
]

cuts_3l = Flow("SR_3l",
               AddWeight("prescaleFromSkim", "prescaleFromSkim", onData=True, onDataDriven=True),
               AddWeight("mcWeight", "leptonSF_3l*triggerSF_3l*btagSF*puWeight*L1PreFiringWeight_Nom", onData=False, onDataDriven=False),
               trigger_definition_sequence, 
               lepton_selection,
               tau_selection,
               jet_selection,
               event_selection_3l,
)


plots_3l = [
    Plot("nLepFO"     , "nLepFO"     , (7,-0.5,6.5), xTitle="nLepFO"),
    Plot("nJet25", "nJet25", (7,-0.5,6.5)),
    Plot("Jet_isSelected", "Jet_isSelected", (2,-0.5,1.5)),
    Plot("mZ1_FO", "mZ1_FO", (50,0,200)),

]





maker = Processor()
maker.book(data_3l  , lumi, cuts_3l  , plots_3l  , eras=eras, withUncertainties=True)
results=maker.runPlots()
PlotSetPrinter(topRightText="L = %(lumi).1f fb^{-1} (13 TeV)", showErrors=True).printSet(results, "plots_{flow}/{era}")


