""" Define the basic selections used in the WZ analysis """
from CMGRDF import Define, Cut
from CMGRDF.collectionUtils import DefineMinMass

def get_cuts_cr3l( eras ):
    """ Signal region """
    cuts = [
        Cut("filters", "Flag_goodVertices && Flag_eeBadScFilter && Flag_globalSuperTightHalo2016Filter && Flag_HBHENoiseFilter && Flag_HBHENoiseIsoFilter && Flag_EcalDeadCellTriggerPrimitiveFilter && Flag_BadPFMuonFilter"),
        Cut("trigger", "Trigger_3l"),
        Cut("trilep", "nLepFO == 3"), # Fakeable Object == FO
        Cut("TTT", "(LepFO_isTight[0]) && (LepFO_isTight[1]) && (LepFO_isTight[2])"),
        Cut("cleanup","minMllAFAS > 30"),
        Cut("LepPt", "LepFO_conePt[0]>25 && LepFO_conePt[1]>15 && LepFO_conePt[2]>15"),
        Cut("Zveto", "abs(mZ_FO-91.2) < 10"), #Inv.
        Cut("charge", "abs(LepFO_charge[0] + LepFO_charge[1] + LepFO_charge[2]) == 1"),
        Cut("eleconv","(abs(LepFO_pdgId[0])!=11 || (LepFO_convVeto[0] && LepFO_lostHits[0]==0)) && (abs(LepFO_pdgId[1])!=11 || (LepFO_convVeto[1] && LepFO_lostHits[1]==0)) && (abs(LepFO_pdgId[2])!=11 || (LepFO_convVeto[2] && LepFO_lostHits[2]==0))"),
    ]
    return cuts

def get_cuts_sr3l( eras ):
    cuts = [
        Cut("filters", "Flag_goodVertices && Flag_eeBadScFilter && Flag_globalSuperTightHalo2016Filter && Flag_HBHENoiseFilter && Flag_HBHENoiseIsoFilter && Flag_EcalDeadCellTriggerPrimitiveFilter && Flag_BadPFMuonFilter"),
        Cut("trigger", "Trigger_3l"),
        Cut("trilep", "nLepFO==3"),
        Cut("TTT", "(LepFO_isTight[0]) && (LepFO_isTight[1]) && (LepFO_isTight[2])"),
        Cut("cleanup","minMllAFAS > 30"),
        Cut("LepPt", "LepFO_conePt[0]>25 && LepFO_conePt[1]>15 && LepFO_conePt[2]>15"),
        Cut("Zveto", "abs(mZ_FO-91.2) > 10"),
        Cut("charge", "abs(LepFO_charge[0] + LepFO_charge[1] + LepFO_charge[2]) == 1"),
        Cut("nJets","nJet25>=2"),
        Cut("nBJets","nBJetMedium25 >=1"),
        Cut("eleconv","(abs(LepFO_pdgId[0])!=11 || (LepFO_convVeto[0] && LepFO_lostHits[0]==0)) && (abs(LepFO_pdgId[1])!=11 || (LepFO_convVeto[1] && LepFO_lostHits[1]==0)) && (abs(LepFO_pdgId[2])!=11 || (LepFO_convVeto[2] && LepFO_lostHits[2]==0))"),
    ] 
    return cuts
