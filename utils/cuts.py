
import ROOT
import CMGRDF
from CMGRDF import Cut, AddWeight, AddWeightUncertainty, Define

from CMGRDF.collectionUtils import DefineMinMass, DefineSkimmedCollection, DefineP4
from data.collections.common_selections import lepton_selection, jet_selection_notau
from data.trigger import trigger_definition_sequence
from utils.puWeightProducer import pu_sequences
from utils.leptonScaleFactors  import leptonSFsequences#, triggerSF_3l_sequences, triggerSF_2l_sequences
from utils.btagSF              import btagsf_sequences
from CMGRDF.cms.eras import run2eras, run3eras


# Central SFs
from CMGRDF.cms.puReweighting import PileupWeight

cuts_3l = [
    AddWeight("prescaleFromSkim", "prescaleFromSkim", onData=False, onDataDriven=False),
    Cut("filters", "Flag_goodVertices && Flag_eeBadScFilter && Flag_globalSuperTightHalo2016Filter && Flag_HBHENoiseFilter && Flag_HBHENoiseIsoFilter && Flag_EcalDeadCellTriggerPrimitiveFilter && Flag_BadPFMuonFilter"),
    trigger_definition_sequence,
    #jme_sequences,
    PileupWeight(eras=run3eras),
    Cut("trigger", "Trigger_3l"),
    lepton_selection,
    Cut("trilep", "nLepFO==3"),
    Cut("TTT", "(LepFO_isTight[0]) && (LepFO_isTight[1]) && (LepFO_isTight[2])"),
    DefineMinMass("minMllAFAS","LepFO"),
    Cut("cleanup","minMllAFAS > 30"),
    Cut("LepPt", "LepFO_conePt[0]>25 && LepFO_conePt[1]>15 && LepFO_conePt[2]>15"),
    Define("Z_candidate_pair","bestPairByMass(pairsSFOS(LepFO_pdgId), LepFO_p4, 91.2)"),
    Define("mZ_FO", "(LepFO_p4[Z_candidate_pair.first]+LepFO_p4[Z_candidate_pair.second]).M()"),
    Cut("Zveto", "abs(mZ_FO-91.2) > 15"),
    Cut("charge", "abs(LepFO1_charge + LepFO2_charge + LepFO3_charge) == 1"),
    jet_selection_notau,
    Cut("nJets","nJet25>=2"),
    Cut("nBJets","nBJetMedium25 >=1"),
    Cut("eleconv","(abs(LepFO_pdgId[0])!=11 || (LepFO_convVeto[0] && LepFO_lostHits[0]==0)) && (abs(LepFO_pdgId[1])!=11 || (LepFO_convVeto[1] && LepFO_lostHits[1]==0)) && (abs(LepFO_pdgId[2])!=11 || (LepFO_convVeto[2] && LepFO_lostHits[2]==0))"),
    leptonSFsequences,
    btagsf_sequences,
    AddWeight("Weight", "PileupWeight*leptonSF_weight_3l*leptonSFreco_weight_3l*btagSF_fixedWP", onData=False, onDataDriven=False),
    ]

cuts_ttbar = [
    AddWeight("prescaleFromSkim", "prescaleFromSkim", onData=False, onDataDriven=False),
    Cut("filters", "Flag_goodVertices && Flag_eeBadScFilter && Flag_globalSuperTightHalo2016Filter && Flag_HBHENoiseFilter && Flag_HBHENoiseIsoFilter && Flag_EcalDeadCellTriggerPrimitiveFilter && Flag_BadPFMuonFilter"),
    trigger_definition_sequence,
    #jme_sequences,
    #pu_sequences,
    PileupWeight(eras=run3eras),
    lepton_selection,
    Cut("dilep", "nLepFO>=2"),
    Cut("OS", "(LepFO_pdgId[0]*LepFO_pdgId[1]) < 0"),
    Cut("dilep", "nLepGood<3"),
    #Cut("em", "(abs(LepFO_pdgId[0])==11) && (abs(LepFO_pdgId[1])==13) || (abs(LepFO_pdgId[0])==13) && (abs(LepFO_pdgId[1])==11)"),
    Cut("TT", "(LepFO_isTight[0]) && (LepFO_isTight[1])"),
    Cut("LepPt", "LepFO_conePt[0]>25 && LepFO_conePt[1]>15 "),
    Define( "mll", "(LepFO_p4[0]+LepFO_p4[1]).M()"),
    Cut("mZ", "abs(mll-91.16) > 15"),
    Define("SFOS_loose","pairsSFOS(LepLoose_pdgId)"), #Add
    Define("minMllSFOS","minPairMass(SFOS_loose, LepLoose_p4)"), #Add
    Cut("minmllsfos", "minMllSFOS>20"),
    jet_selection_notau,
    Cut("njet", "nJet25>= 2"),
    Cut("nBjet", "nBJetMedium25>=1"),
    leptonSFsequences,
    btagsf_sequences,
    AddWeight("Weight", "PileupWeight*leptonSF_weight_2l*leptonSFreco_weight_2l*btagSF_fixedWP", onData=False, onDataDriven=False),
        ]


