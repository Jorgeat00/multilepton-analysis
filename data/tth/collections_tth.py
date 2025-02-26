""" Define the basic collections used in the WZ analysis """
from CMGRDF import Define
from CMGRDF.collectionUtils import DefineSkimmedCollection, DefineP4, DefineMinMass
from CMGRDF.cms.eras import run2eras, run3eras, suberas_perera

from data.btagWPs import _btagWPs
from utils.btagSF import btagsf_sequences
from data.trigger import trigger_definition_sequence

# Used to write the string of a function to be evaluated at runtime
# example: evaluate_function("my_function", ["input_1", "input_2"]) --> returns --> my_function(input_1, input_2)
# ---
# this is an overkill, but at least if we parse a list of inputs we can split the function call in several lines of code, which
# helps with the readibility of the code for functions with many arguments...
evaluate_function = lambda func, *args : f"{func}({','.join(*args)})"

def get_common_sequence( eras, seq, doSyst = False ):
    """ Common definitions to be used for different cases """
    common = [
        Define("mvaelwp", "0.9"),
        Define("mvamuwp", "0.64"),
        [Define( "bTagCut_loose" , "%f"%_btagWPs[f"DeepFlav_UL{era}_L"][1], eras=[era]) for era in eras],
        [Define( "bTagCut_medium", "%f"%_btagWPs[f"DeepFlav_UL{era}_M"][1], eras=[era]) for era in eras],
        [Define( "bTagCut_tight" , "%f"%_btagWPs[f"DeepFlav_UL{era}_T"][1], eras=[era]) for era in eras]  
    ]
    
    seq.extend( common )

def get_trigger_sequence( eras, seq, doSyst = False):
    """ Trigger sequences """
    seq.extend( trigger_definition_sequence )
    
def get_lepton_sequence( eras, seq, doSyst = False ):
    """ Lepton related definitions """
    
    lepton_collections = [

        # Create the useful branches for the leptons
        
        # Cone corrected pT 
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
        Define(  
            "LepGood_EEveto", 
            "(abs(LepGood_pdgId) == 13) |  ((LepGood_eta + LepGood_deltaEtaSC) < 1.56) | (LepGood_seediEtaOriX > 45) | (LepGood_seediPhiOriY < 72)", 
            eras=["2022EE"]
        ),
        
        Define(  
            "LepGood_EEveto", 
            "LepGood_pt>=0", 
            eras=["2022","2023", "2023BPix"]
        ), # True flag


        # Loose definition
        Define(
            "LepGood_isLoose", 
            
            "LepGood_EEveto & " + evaluate_function(
                "isLoose_run3",    
                [
                    "LepGood_miniPFRelIso_all", 
                    "LepGood_sip3d", 
                    "LepGood_pdgId",  
                    "LepGood_lostHits", 
                    "LepGood_mediumId", 
                    "LepGood_eta+LepGood_deltaEtaSC", 
                ]
            ),
            eras = eras
        ),
        
        # Fakeable definition
        Define(
            "LepGood_isFO", 
            "(LepGood_isLoose) & " + evaluate_function(
                "isFO_run3",    
                [
                    "LepGood_conePt", 
                    "LepGood_jetBTagDeepFlav", 
                    "LepGood_pdgId", 
                    "LepGood_ttH_idEmu_cuts_E3", 
                    "LepGood_mvaTTH_run3", 
                    "LepGood_pt", 
                    "LepGood_jetRelIso", 
                    "LepGood_sip3d",
                    "LepGood_mvaIso", 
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
                "isTight_run3",    
                [
                    "LepGood_isFO",
                    "LepGood_pdgId",
                    "LepGood_mvaTTH_run3",
                    "mvaelwp",
                    "mvamuwp"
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

        DefineMinMass("minMllAFAS","LepFO"),
        Define("Z_candidate_pair","bestPairByMass(allPairs(nLepFO), LepFO_p4, 91.2)"),
        Define("mZ_FO", "(LepFO_p4[Z_candidate_pair.first]+LepFO_p4[Z_candidate_pair.second]).M()"),
    ]
    
    seq.extend( lepton_collections )

def get_jet_sequence( eras, seq, doSyst = False ):
    """ Jet and b tag related definitions """

    jet_collections = [
        
        # Jets
        Define(
            "Jet_isSelected", 
            "(Jet_pt > 20) &  (abs(Jet_eta) < 2.4) & (cleanByIndex(nJet,LepFO_jetIdx>=0, LepFO_jetIdx)) & (Jet_jetId > 0)"
        ),
        
        DefineSkimmedCollection(
            "SelJet", 
            "Jet", 
            mask="Jet_isSelected", 
            members=( 'eta', 'phi', 'pt', 'btagDeepFlavB', 'mass', 'rawFactor', 'area', 'jetId'), 
            optMembers=['hadronFlavour', 'partonFlavour']
        ),
        
        # Count number of selected jets
        Define(
            "nJet25", 
            "Sum( (SelJet_pt > 25) > 0)"
        ),
        Define(
            "nJet30", 
            "Sum( (SelJet_pt > 30) > 0)"
        ),
    
        # B-tags
        Define(
            "nBJetLoose25", 
            "Sum( ( (SelJet_pt > 25) & (SelJet_btagDeepFlavB > bTagCut_loose) ) > 0) "
        ),
        Define(
            "nBJetMedium25", 
            "Sum( ( (SelJet_pt > 25) & (SelJet_btagDeepFlavB > bTagCut_medium) ) > 0) "
        ),
        Define(
            "nBJetTight25", 
            "Sum( ( (SelJet_pt > 25) & (SelJet_btagDeepFlavB > bTagCut_tight) ) > 0)"
        ),
          
    ]
    
    seq.extend( jet_collections )
