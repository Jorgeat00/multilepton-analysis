""" Define the basic selections used in the WZ analysis """
from CMGRDF import Define, Cut


def get_cuts_srwz( eras ):
    """ Signal region """
    cuts = [
        Cut("dilep", "nLepFO >= 3"),
        Cut("exactly3L", "nLepGood < 4"),

        # We have to define it here so the code doesn't collapse with events with less than 2 leptons
        Define("mZ1", "(LepFO_p4[lepZ.first]+LepFO_p4[lepZ.second]).M()"),
        Define("m3Ll", "(LepFO_p4[lepZ.first]+LepFO_p4[lepZ.second]+LepFO_p4[lepW]).M()"),
        Define("minMllSFOS","minPairMass(SFOS_loose, LepLoose_p4)"),

        # Now for the cuts
        Cut("filters", "Flag_goodVertices && Flag_eeBadScFilter && Flag_globalSuperTightHalo2016Filter && Flag_HBHENoiseFilter && Flag_HBHENoiseIsoFilter && Flag_EcalDeadCellTriggerPrimitiveFilter && Flag_BadPFMuonFilter"),
        Cut("trigger", "Trigger_3l || HLT_Ele23_Ele12_CaloIdL_TrackIdL_IsoVL"),
        Cut("allTight", "LepFO_isTight[ lepZ.first ] && LepFO_isTight[ lepZ.second ] && LepFO_isTight[ lepW ]"),
        Cut("lepPt", "(LepFO_conePt[ lepZ.first ] > 25 ) && (LepFO_conePt[ lepZ.second ] > 15 ) && (LepFO_conePt[ lepW ] > 25 )"),
        Cut("BRevent", "abs(LepFO_pdgId[0]) < 15 && abs(LepFO_pdgId[1]) < 15 && abs(LepFO_pdgId[2]) < 15"),
        Cut("nOSSF", "SFOS.size() >= 1"),
        Cut("m3l", "m3Ll >= 100"),
        Cut("met", "PuppiMET_pt > 35"),
        Cut("btag", "nBJetTight25 == 0"),
        Cut("zPeak","abs(mZ1 - 91.16) < 15"),
        Cut("lowmass","minMllSFOS > 4 || minMllSFOS == -1"),
        Cut("Cha_Tight", "LepFO_tightCharge[0] == 2 && LepFO_tightCharge[1] == 2 &&  LepFO_tightCharge[2] == 2"),
    ]
    return cuts