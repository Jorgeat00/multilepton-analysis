""" Define the basic collections used in the WZ analysis """
from CMGRDF import Define
from CMGRDF.collectionUtils import DefineSkimmedCollection, DefineP4
from CMGRDF.cms.eras import run2eras, run3eras, suberas_perera

from data.btagWPs import _btagWPs
from utils.leptonScaleFactors  import ElectronRecoSFDefine, LeptonScaleFactorDefine
from utils.btagSF              import btagsf_sequences
from CMGRDF.cms.jmeUncertainties import JMEUncertaintiesDefine, JetVetoMapCut, JetPuIDSF

# Used to write the string of a function to be evaluated at runtime
# example: evaluate_function("my_function", ["input_1", "input_2"]) --> returns --> my_function(input_1, input_2)
# ---
# this is an overkill, but at least if we parse a list of inputs we can split the function call in several lines of code, which
# helps with the readibility of the code for functions with many arguments...
evaluate_function = lambda func, *args : f"{func}({','.join(*args)})"

def get_common_sequence( eras, doSyst = False ):
    """ Common definitions to be used for different cases """
    common = [
        
        Define("mvaelwp", "0.9"),
        Define("mvamuwp", "0.64"),
        
        [Define( "bTagCut_loose" , "%f"%_btagWPs[f"DeepFlav_UL{era}_L"][1], eras=[era]) for era in eras],
        [Define( "bTagCut_medium", "%f"%_btagWPs[f"DeepFlav_UL{era}_M"][1], eras=[era]) for era in eras],
        [Define( "bTagCut_tight" , "%f"%_btagWPs[f"DeepFlav_UL{era}_T"][1], eras=[era]) for era in eras]  
    ]
    
    # Do all the JME corrections before anything else
    
    # First apply the jet veto map cut
    for era in eras:
        common.append( JetVetoMapCut( "jetVetoMapCut", eras = [ era ] ) )
    
    # first we hardcode some variable to zero (as done in nanoaodtools, until these inputs are added to nano)
    common.append(
        Define( f'CorrT1METJet_neEmEF', '0.0*CorrT1METJet_rawPt')  
    )
    common.append(
        Define( f'CorrT1METJet_chEmEF', '0.0*CorrT1METJet_rawPt') 
    )
    
    # Then, data needs dummy variables to prevent the thing from crashing
    
    common.extend( 
        [Define(f"GenJet_{var}", "0*Jet_pt-99.", onMC = False) for var in [ 'pt', 'eta', 'phi', 'mass']]
    )
    common.extend( 
        [Define( f"Jet_{var}", "0*Jet_pt -99.", onMC = False) for var in ['partonFlavour', 'genJetIdx']]
    )

       
    # Now for the MET
    met_run3 = "PuppiMET"
    jetalgo = "AK4PFPuppi"
    
    common.append(  
        Define(
            f"{met_run3}_MetUnclustEnUpDeltaX", 
            f"{met_run3}_ptUnclusteredUp*TMath::Cos({met_run3}_phiUnclusteredUp)-{met_run3}_pt*TMath::Cos({met_run3}_phi)", 
            eras = eras
        ) 
    )
    common.append( 
        Define(
            f"{met_run3}_MetUnclustEnUpDeltaY", 
            f"{met_run3}_ptUnclusteredUp*TMath::Sin({met_run3}_phiUnclusteredUp)-{met_run3}_pt*TMath::Sin({met_run3}_phi)", 
            eras = eras
        ) 
    )
    
    uncSources = ["Total"]

    for era in eras:
        for subera in suberas_perera[era]:
            # adding a sequence per era,subera for data. first met and then jets
            
            # ---- Data
            common.append(
                JMEUncertaintiesDefine(
                    doMET = True, 
                    jetAlgo = jetalgo , 
                    suffix="data_%s_%s"%(era,subera), 
                    eras = [ era ], 
                    suberas = [ subera ], 
                    onMC=False, 
                    onData=True, 
                    onDataDriven=True, 
                    metcollection = met_run3
                )
            )
            
            common.append(
                JMEUncertaintiesDefine(
                    doMET = False, 
                    jetAlgo = jetalgo, 
                    suffix = "data_jets_%s_%s"%(era,subera), 
                    eras = [ era ], 
                    suberas = [ subera ], 
                    onMC = False, 
                    onData = True, 
                    onDataDriven = True, 
                    metcollection = met_run3
                    )
            )
            
        # ---- MC
        common.append( 
            JMEUncertaintiesDefine(
                doMET = True ,
                jetAlgo = jetalgo,
                suffix = "mc_%s"%era, 
                doSyst = True, 
                onMC = True, 
                onData = False, 
                onDataDriven = False, 
                eras = [ era ], 
                metcollection = met_run3, 
                splitJER = True, 
                uncSources = uncSources
                )
        )
        
        common.append( 
            JMEUncertaintiesDefine(
                doMET = False, 
                jetAlgo = jetalgo,
                suffix = "mc_jets_%s"%era, 
                doSyst = True, 
                onMC = True, 
                onData = False, 
                onDataDriven = False, 
                eras = [ era ], 
                metcollection = met_run3, 
                splitJER = True, 
                uncSources = uncSources
                )
        )
    
    return common

def get_lepton_sequence( eras, doSyst = False ):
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
        
        # B tag score of the closest jet (by deltaR)
        Define(
            "LepGood_jetBTagDeepFlav", 
            evaluate_function(
                "LepJetBTag_byDR", # branch name
                ["Jet_btagDeepFlavB", "LepGood_phi", "LepGood_eta", "Jet_phi", "Jet_eta"] # inputs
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
               
    ]
    
    # Add corrections
    for era in eras:
        lepton_collections.extend([
                # ID SF (electrons and muons)
                LeptonScaleFactorDefine( 
                    nlep =  3, 
                    doSyst = doSyst, 
                    eras = [ era ], 
                    variationName = "CMS_SMP24005"
                ),
                
                # Reco SF (electrons)
                ElectronRecoSFDefine( 
                    nlep = 3, 
                    doSyst = doSyst, 
                    eras = [ era ], 
                    variationName = "CMS_SMP24005_el"
                ),
                
                # Trigger SFs
                Define( "triggerSF_3l", "1" )
            ]
        )
        
    return lepton_collections
    
def get_jet_sequence( eras, doSyst = False ):
    """ Jet and b tag related definitions """

    jet_collections = [
        
        # Jets
        Define(
            "Jet_isSelected", 
            "(abs(Jet_eta) < 4.7) & (cleanByDR_best( Jet_eta, Jet_phi , LepGood_eta, LepGood_phi, LepGood_isFO, 0.4 )) & (Jet_jetId == 2 | Jet_jetId == 6)"
        ),
        
        DefineSkimmedCollection(
            "SelJet", 
            "Jet", 
            mask="Jet_isSelected", 
            members=( 'eta', 'phi', 'pt', 'btagDeepFlavB', 'mass', 'rawFactor', 'area', 'jetId'), 
            optMembers=['hadronFlavour', 'partonFlavour']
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
          
        #btagsf_sequences
    ]
    
    return jet_collections
