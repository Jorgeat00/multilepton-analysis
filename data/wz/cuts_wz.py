""" Define the basic selections used in the WZ analysis """
from CMGRDF import Define, Cut
from utils.auxiliars import color_msg
import sys

def get_cuts_wz( region, eras, channel ):
    """ Define a common function to retrieve cuts for different regions """
    cuts = [
            Cut("filters", "Flag_goodVertices && Flag_eeBadScFilter && Flag_globalSuperTightHalo2016Filter && Flag_HBHENoiseFilter && Flag_HBHENoiseIsoFilter && Flag_EcalDeadCellTriggerPrimitiveFilter && Flag_BadPFMuonFilter"),
            Cut("trigger", "Trigger_3l"),
            Cut("trilep", "nLepFO >= 3"),
            Cut("allTight", "LepFO_isTight[ lepZ.first ] && LepFO_isTight[ lepZ.second ] && LepFO_isTight[ lepW ]"),

            ## We have to define it here so the code doesn't collapse with events with less than 2 leptons
            Define("mZ1", "(LepFO_p4[lepZ.first]+LepFO_p4[lepZ.second]).M()"),
            Define("m3L", "(LepFO_p4[lepZ.first]+LepFO_p4[lepZ.second]+LepFO_p4[lepW]).M()"),
            Define("minMllSFOS","minPairMass(SFOS_loose, LepLoose_p4)"),

            ## Now for the cuts
            Cut("lepPt", "(LepFO_conePt[ lepZ.first ] >= 25 ) && (LepFO_conePt[ lepZ.second ] >= 15 ) && (LepFO_conePt[ lepW ] >= 25 )"),
            Cut("BRevent", "abs(LepFO_pdgId[0]) < 15 && abs(LepFO_pdgId[1]) < 15 && abs(LepFO_pdgId[2]) < 15"),
            Cut("nOSSF", "SFOS.size() >= 1"),
            Cut("lowmass","minMllSFOS > 4 || minMllSFOS == -1"),
            Cut("Cha_Tight", "LepFO_tightCharge[ lepZ.first ] == 2 && LepFO_tightCharge[ lepZ.second ] == 2 &&  LepFO_tightCharge[ lepW ] == 2"),
    ]
    
        
    if region == "srwz":
        cuts.extend(
            [      
                Cut("exactly3L", "nLepGood < 4"),      
                Cut("m3l", "m3L >= 100"),
                Cut("met", "PuppiMET_pt > 35"),
                Cut("btag", "nBJetTight25 == 0"),
                Cut("zPeak","abs(mZ1 - 91.16) < 15")
            ]
        )
    elif region == "crttz":
        cuts.extend(
            [   
                Cut("exactly3L", "nLepGood < 4"),
                Cut("m3l", "m3L >= 100"),
                Cut("met", "PuppiMET_pt > 35"),
                Cut("btag", "nBJetTight25 > 0"),
                Cut("zPeak","abs(mZ1 - 91.16) < 15")
            ]
        )
    elif region == "crxgamma":
        cuts.extend(
            [            
                Cut("exactly3L", "nLepGood < 4"),
                Cut("m3l", "m3L < 100"),
                Cut("met", "PuppiMET_pt <= 35"),
                Cut("btag", "nBJetTight25 == 0"),
            ]
        )
    elif region == "crzz":
        cuts.extend(
            [            
                Cut("exactly3L", "nLepFO == 4"),
                Cut("lepFourIsTight", " LepFO_pdgId[ lep4 ]"),
                Cut("lepFourPt", " LepFO_conePt[ lep4 ] >= 15"),
                Cut("lepFourCharge", " LepFO_tightCharge[ lep4 ] == 2"),
                Cut("lepFourBR", " abs(LepFO_pdgId[ lep4 ]) < 15"),
                Cut("RemoveEmu", "((abs(LepFO_pdgId[0]) + abs(LepFO_pdgId[1]) + abs(LepFO_pdgId[2]) + abs(LepFO_pdgId[3]) - 44)/2)%2 == 0"),
                Cut("m3l", "m3L > 100"),
                Cut("met", "PuppiMET_pt > 35"),
                Cut("btag", "nBJetTight25 == 0"),
            ]
        )
    else:
        color_msg( f"Region {region} not defined in the analysis. ")
        sys.exit( 0 )
        
    if channel in [ "eee", "eem", "mme", "mmm" ]:
        channel_ids = {
            "eee" : 0,
            "eem" : 1,
            "mme" : 2,
            "mmm" : 3
        }        
        ch_id = channel_ids[ channel ]
        cuts.append( Cut(f"flav_{channel}", f"(abs( LepFO_pdgId[ lepZ.first ] )+abs( LepFO_pdgId[ lepZ.second ] )+abs( LepFO_pdgId[ lepW ] )-33)/2 == {ch_id}") )
    
    return cuts

def get_cuts_dy( eras ):
    cuts = [
        Cut("filters", "Flag_goodVertices && Flag_globalSuperTightHalo2016Filter && Flag_HBHENoiseFilter && Flag_HBHENoiseIsoFilter && Flag_EcalDeadCellTriggerPrimitiveFilter && Flag_BadPFMuonDzFilter && Flag_BadPFMuonFilter && Flag_ecalBadCalibFilter"),
        Cut("trigger", "Trigger_ee || Trigger_em || Trigger_mm || Trigger_se || Trigger_sm"),
        Cut("dilep", "nLepFO >= 2"),
        Cut("dilep_exactly", "nLepGood < 3"),
        Cut("alltight", "LepFO_isTight[0] && LepFO_isTight[1] "),
        Cut("OS", "(LepFO_pdgId[0]*LepFO_pdgId[1]) < 0"),
        Cut("lep_pt", "LepFO_pt[0] > 25 && LepFO_pt[1] > 15 "),
        Define( "mll", "(LepFO_p4[0]+LepFO_p4[1]).M()"),
        Cut("mZ", "abs(mll-91.16) < 15"),
        Cut("lowmass","minMllSFOS > 20 || minMllSFOS == -1"),
    ]
    return cuts

def get_cuts_btag( eras ):
    cuts = [
        Cut("filters", "Flag_goodVertices && Flag_globalSuperTightHalo2016Filter && Flag_HBHENoiseFilter && Flag_HBHENoiseIsoFilter && Flag_EcalDeadCellTriggerPrimitiveFilter && Flag_BadPFMuonDzFilter && Flag_BadPFMuonFilter && Flag_ecalBadCalibFilter"),
        #Cut("trigger", "Trigger_3l"),
        Cut("trigger", "Trigger_ee || Trigger_em || Trigger_mm || Trigger_se || Trigger_sm"),
        Cut("trilep", "nLepFO >= 2"),
    ]
    return cuts