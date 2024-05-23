# remove 2018 prefiring

import CMGRDF

from CMGRDF import *
from utils.dataDriven import FlipRateDefine, FakeRateDefine
from data.datasets import data_2lss, data_3l
import ROOT
ROOT.EnableImplicitMT()

eras  = ["2018"]
addData=True
lumi = {'2018': 59.7}




zee_veto = '''
if (abs(LepGood_pdgId[iLepFO_Recl[0]]) != 11) return true;
if (abs(LepGood_pdgId[iLepFO_Recl[1]]) != 11) return true;
TLorentzVector l1, l2;
l1.SetPtEtaPhiM( LepGood_pt[iLepFO_Recl[0]], LepGood_eta[iLepFO_Recl[0]], LepGood_phi[iLepFO_Recl[0]], 0.);
l2.SetPtEtaPhiM( LepGood_pt[iLepFO_Recl[1]], LepGood_eta[iLepFO_Recl[1]], LepGood_phi[iLepFO_Recl[1]], 0.);
return ( abs( (l1+l2).M() - 91.1) > 10.)'''

cuts_2lss = Flow("SR_2lss",
                 AddWeight("prescaleFromSkim", "prescaleFromSkim", onData=True, onDataDriven=True),
                 AddWeight("mcWeight", "leptonSF_2lss*triggerSF_2lss*btagSF*puWeight*L1PreFiringWeight_Nom", onData=False, onDataDriven=False),
                 Cut("trigger", "Trigger_2lss"),
                 Cut("filters", "Flag_goodVertices && Flag_globalSuperTightHalo2016Filter && Flag_HBHENoiseFilter && Flag_HBHENoiseIsoFilter && Flag_EcalDeadCellTriggerPrimitiveFilter && Flag_BadPFMuonDzFilter && Flag_BadPFMuonFilter"),
                 Cut("filters_no2016", "Flag_ecalBadCalibFilter", eras=[2016]),
                 Cut("filters_data", "Flag_eeBadScFilter", onMC=False),
                 Cut("cleanup", "minMllAFAS_Recl > 12"),
                 Cut("dilep", "nLepFO_Recl>=2"),
                 Cut("pt2515", " LepGood_conePt[iLepFO_Recl[0]]>25 && LepGood_conePt[iLepFO_Recl[1]]>15"),
                 Cut("TT", " LepGood_isLepTight_Recl[iLepFO_Recl[0]] && LepGood_isLepTight_Recl[iLepFO_Recl[1]]"),
                 Cut("exclusive", " nLepTight_Recl<=2"),
                 Cut("same-sign", "LepGood_charge[iLepFO_Recl[0]]*LepGood_charge[iLepFO_Recl[1]] > 0") ,
                 Define( "zee_veto", zee_veto),
                 Cut("Zee_veto", "zee_veto"),
                 Cut("metLDee", "abs(LepGood_pdgId[iLepFO_Recl[0]])!=11 || abs(LepGood_pdgId[iLepFO_Recl[1]]) != 11 || MET_pt*0.6 + mhtJet25_Recl*0.4 > 30"),
                 Cut("Z_veto", "abs(mZ1_Recl-91.2)>10"),
                 Cut("eleID", "(abs(LepGood_pdgId[iLepFO_Recl[0]])!=11 || (LepGood_convVeto[iLepFO_Recl[0]] && LepGood_lostHits[iLepFO_Recl[0]]==0 && LepGood_tightCharge[iLepFO_Recl[0]]>=2)) && (abs(LepGood_pdgId[iLepFO_Recl[1]])!=11 || (LepGood_convVeto[iLepFO_Recl[1]] && LepGood_lostHits[iLepFO_Recl[1]]==0 && LepGood_tightCharge[iLepFO_Recl[1]]>=2))"), 
                 Cut("muTightCharge", " (abs(LepGood_pdgId[iLepFO_Recl[0]])!=13 || LepGood_tightCharge[iLepFO_Recl[1]]>=1) && (abs(LepGood_pdgId[iLepFO_Recl[1]])!=13 || LepGood_tightCharge[iLepFO_Recl[1]]>=1)"),
                 
)

cuts_3l = Flow("SR_3l",
               AddWeight("prescaleFromSkim", "prescaleFromSkim", onData=True, onDataDriven=True),
               AddWeight("mcWeight", "leptonSF_3l*triggerSF_3l*btagSF*puWeight*L1PreFiringWeight_Nom", onData=False, onDataDriven=False),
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
)

plots_2lss = [
    Plot("tot_weight", "1", (1,0.5,1.5), xTitle="One", showErrors=True),
    Plot("nJet25", "nJet25_Recl", (8, -0.5, 7.5), xTitle="Number of jets (p_{T} > 40)", logy=True, moreY=10),
    Plot("met", "MET_pt", (40, 0, 400), xTitle="p_{T}^{miss} (GeV)", logy=True, moreY=10),
    Plot("lep_pdgId", "(abs( LepGood_pdgId[iLepFO_Recl[0]])==13) + (abs( LepGood_pdgId[iLepFO_Recl[1]])==13)" , (3, -0.5, 2.5), xTitle="Number of muons")
]

plots_3l = [
    Plot("tot_weight", "1", (1,0.5,1.5), xTitle="One"),
    Plot("nJet25", "nJet25_Recl", (8, -0.5, 7.5), xTitle="Number of jets (p_{T} > 40)", logy=True, moreY=10),
    Plot("met", "MET_pt", (40, 0, 400), xTitle="p_{T}^{miss} (GeV)", logy=True, moreY=10),
    Plot("lep_pdgId", "(abs( LepGood_pdgId[iLepFO_Recl[0]])==13) + (abs( LepGood_pdgId[iLepFO_Recl[1]])==13) + (abs( LepGood_pdgId[iLepFO_Recl[2]])==13)" , (4, -0.5, 3.5), xTitle="Number of muons"),
]





maker = Processor()
maker.book(data_2lss, lumi, cuts_2lss, plots_2lss, eras=eras, withUncertainties=True)
maker.book(data_3l  , lumi, cuts_3l  , plots_3l  , eras=eras, withUncertainties=True)
results=maker.runPlots()
PlotSetPrinter(topRightText="L = %(lumi).1f fb^{-1} (13 TeV)", showErrors=True).printSet(results, "plots_{flow}/{era}")
