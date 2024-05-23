# remove 2018 prefiring

import CMGRDF

from CMGRDF import *
from data.btagWPs import _btagWPs
from utils.dataDriven import FlipRateDefine, FakeRateDefine
from data.datasets import data_3l
import ROOT
ROOT.EnableImplicitMT()

eras  = ["2018"]
addData=True
lumi = {'2018': 59.7}


run2eras=[ "2016APV", "2016", "2017", "2018"]

P0 ="/eos/cms/store/user/sesanche/NanoTrees_UL_v2_060422_newfts_skim2lss/"
P = P0 + "/{era}/{name}.root"
PFs   = [ P0 + f"/{{era}}/{friend}/{{name}}_Friend.root" for friend in [ '1_recl_nominal_fordebug'  ]]
PMCs = [ P0 + f"/{{era}}/{friend}/{{name}}_Friend.root" for friend in [ '0_jmeUnc_v1', '2_btagSF_fixedWP', '2_scalefactors_lep'] ]


ROOT.gInterpreter.Declare(open( "functions.cc").read())

lepton_selection = [
    [Define( "bTagCut_loose" , "%f"%_btagWPs[f"DeepFlav_UL{era}_L"][1], eras=[era]) for era in run2eras],
    [Define( "bTagCut_medium", "%f"%_btagWPs[f"DeepFlav_UL{era}_M"][1], eras=[era]) for era in run2eras],
    Define(  "LepGood_conePt2", "conept_TTH( LepGood_pdgId, LepGood_mediumId, LepGood_mvaTTHUL, LepGood_jetRelIso, LepGood_pt)"),
    Define(  "LepGood_ttH_idEmu_cuts_E3", "ttH_idEmu_cuts_E3( LepGood_pdgId, LepGood_hoe, LepGood_eta, LepGood_deltaEtaSC,LepGood_eInvMinusPInv,LepGood_sieie )"),
    Define(  "LepGood_isPreFO", "isFO_TTH( LepGood_conePt, LepGood_jetBTagDeepFlav, LepGood_pdgId, LepGood_ttH_idEmu_cuts_E3, LepGood_mvaTTHUL, LepGood_pt, LepGood_jetRelIso, LepGood_mvaFall17V2noIso_WP90, bTagCut_loose, bTagCut_medium)"),
    ## now clean electrons with muons
    ## [ Define(  f"Muon_forElCleaning_{x}", f"LepGood_{x}[ (abs(LepGood_pdgId) == 13)]") for x in  [ 'eta', 'phi'] ],
    ## Define(  "LepGood_isFO", "LepGood_isPreFO & ( ( abs(LepGood_pdgId) == 13) | cleanByDR( LepGood_eta, LepGood_phi, Muon_forElCleaning_eta, Muon_forElCleaning_phi, 0.3))"),
    Define(  "LepGood_isFO", "LepGood_isPreFO"),
    Define(  "LepGood_isTight", "isTight( LepGood_isFO, LepGood_pdgId, LepGood_mediumId, LepGood_mvaTTHUL)"),
    Define(  "nLepFO", "Sum(LepGood_isFO > 0)"),
    Define(  "nLepFO_fromRecl", "nLepFO_Recl"),
    
    [Define( f"LepFO_{x}", f"LepGood_{x}[LepGood_isFO]") for x in ( 'conePt',  'eta', 'phi','jetIdx', 'pdgId', 'convVeto', 'isTight','charge', 'lostHits', 'tightCharge')],

    Define("nJet25_fromRecl", "nJet25_Recl"),
    [Define(f"Jet_fromRecl_{x}", f"JetSel_Recl_{x}") for x in [ 'eta', 'phi', 'pt']],
    
]

tau_selection=[
    [Define(f"LepLooseForTauCleaning_{x}", f"LepGood_{x}[(LepGood_miniPFRelIso_all < 0.4) & (LepGood_sip3d < 8) & ((abs(LepGood_pdgId)!=11) | (LepGood_lostHits<=1)) & ((abs(LepGood_pdgId)!=13) or (LepGood_looseId != 0))]") for x in [ 'eta', 'phi']],
    Define("Tau_isClean", "cleanByDR(Tau_eta, Tau_phi, LepLooseForTauCleaning_eta, LepLooseForTauCleaning_phi,0.3)"),
    Define("Tau_isSelFO", "(Tau_pt > 20) & (abs(Tau_eta) < 2.3) & (abs(Tau_dxy) < 1000) & (abs(Tau_dz) < 0.2) & ((Tau_idDeepTau2017v2p1VSjet  & 2) != 0)"),  # VVLoose WP
    Define("Tau_isFO", "(Tau_isClean & Tau_isSelFO)"),
    Define("TauFO_jetIdx", "Tau_jetIdx[Tau_isFO]"),
    Define("nTauFO", "Sum( Tau_isFO != 0)"),
    Define("nTauFO_fromRecl", "nTauSel_Recl"),
    Define("TauFO_eta", "Tau_eta[Tau_isFO]"),
    Define("TauFO_fromRecl_eta", "TauSel_Recl_eta"),
]

jet_selection=[
    Define("Jet_isSelected", "(Jet_pt > 20) & (cleanByIndex(nJet,LepFO_jetIdx>=0, LepFO_jetIdx)) & (cleanByIndex(nJet,TauFO_jetIdx>=0,TauFO_jetIdx)) & (Jet_jetId > 0)"),
    #Define("dummy", "dummyPrint( Jet_isSelected, Jet_eta, Jet_phi)"),
    Define("nJet25", "Sum( (Jet_isSelected & (Jet_pt>25) & (abs(Jet_eta) < 2.4)) > 0)"),
    [Define(f"SelJet_{x}", f"Jet_{x}[Jet_isSelected & (Jet_pt>25) & (abs(Jet_eta) < 2.4)]") for x in  [ 'eta', 'phi', 'pt']],
]
                         
                         
event_selection_3l=[
    Cut("trilep", "nLepFO_Recl>=3"),
    Cut("exclusive", "nLepTight_Recl <= 3"),
    Cut("cleanup", "minMllAFAS_Recl > 12"),
    Cut("trigger", "Trigger_3l"),
    Cut("filters", "Flag_goodVertices && Flag_globalSuperTightHalo2016Filter && Flag_HBHENoiseFilter && Flag_HBHENoiseIsoFilter && Flag_EcalDeadCellTriggerPrimitiveFilter && Flag_BadPFMuonDzFilter && Flag_BadPFMuonFilter"),
    Cut("filters_no2016", "Flag_ecalBadCalibFilter", eras=[2016]),
    Cut("filters_data", "Flag_eeBadScFilter", onMC=False),
    Cut("pt251515", " LepGood_conePt[iLepFO_Recl[0]]>25  && LepGood_conePt[iLepFO_Recl[1]]>15  && LepGood_conePt[iLepFO_Recl[2]]>15"),
    Cut("TTT", " LepGood_isLepTight_Recl[iLepFO_Recl[0]] && LepGood_isLepTight_Recl[iLepFO_Recl[1]]  && LepGood_isLepTight_Recl[iLepFO_Recl[2]]"),
    Cut("Z_veto", "abs(mZ1_Recl-91.2)>10"),
    Cut("met LD", "nJet25_Recl >= 4 || MET_pt*0.6 + mhtJet25_Recl*0.4 > 30 + 15*(mZ1_Recl > 0)"),
    Cut("q1", "abs(LepGood_charge[iLepFO_Recl[0]]+LepGood_charge[iLepFO_Recl[1]]+LepGood_charge[iLepFO_Recl[2]]) == 1"),
    Cut("ele conv cuts", "(abs(LepGood_pdgId[iLepFO_Recl[0]])!=11 || (LepGood_convVeto[iLepFO_Recl[0]] && LepGood_lostHits[iLepFO_Recl[0]]==0)) && (abs(LepGood_pdgId[iLepFO_Recl[1]])!=11 || (LepGood_convVeto[iLepFO_Recl[1]] && LepGood_lostHits[iLepFO_Recl[1]]==0)) && (abs(LepGood_pdgId[iLepFO_Recl[2]])!=11 || (LepGood_convVeto[iLepFO_Recl[2]] && LepGood_lostHits[iLepFO_Recl[2]]==0))"),
]

cuts_3l = Flow("SR_3l",
               AddWeight("prescaleFromSkim", "prescaleFromSkim", onData=True, onDataDriven=True),
               AddWeight("mcWeight", "leptonSF_3l*triggerSF_3l*btagSF*puWeight*L1PreFiringWeight_Nom", onData=False, onDataDriven=False),
               lepton_selection,
               tau_selection,
               jet_selection,
               event_selection_3l,
)


plots_3l = [
    Plot("nLepFO"     , "nLepFO"     , (7,-0.5,6.5), xTitle="nLepFO"),
    Plot("nLepFO_Recl", "nLepFO_Recl", (7,-0.5,6.5), xTitle="nLepFO_Recl"),
    Plot("nJet25_Recl", "nJet25_Recl", (7,-0.5,6.5)),
    Plot("nJet25", "nJet25", (7,-0.5,6.5)),
    
    #Plot("LepGood_conePt2", "LepGood_conePt2", (50,0.,200.), xTitle="LepGood_conePt2"),
    #Plot("LepGood_conePt", "LepGood_conePt", (50,0.,200.), xTitle="LepGood_conePt"),
    Plot("Jet_isSelected", "Jet_isSelected", (2,-0.5,1.5)),
    #Plot("LepGood_ttH_idEmu_cuts_E3", "LepGood_ttH_idEmu_cuts_E3", (2,-0.5,1.5), xTitle="LepGood_ttH_idEmu_cuts_E3"),
    #Plot(  "nLep_passingTrigger", "Sum(LepGood_ttH_idEmu_cuts_E3)", (7,-0.5,6.5), xTitle="nLepFO"),

]





maker = Processor()
maker.book(data_3l  , lumi, cuts_3l  , plots_3l  , eras=eras, withUncertainties=True)
results=maker.runPlots()
PlotSetPrinter(topRightText="L = %(lumi).1f fb^{-1} (13 TeV)", showErrors=True).printSet(results, "plots_{flow}/{era}")


