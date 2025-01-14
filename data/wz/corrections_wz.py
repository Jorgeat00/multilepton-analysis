""" Load correctors for CMGRDF """
from CMGRDF import Define
from CMGRDF.cms.jmeUncertainties import JMEUncertaintiesDefine, JetVetoMapCut
from CMGRDF.cms.eras import run2eras, run3eras, suberas_perera
from utils.leptonScaleFactors  import ElectronRecoSFDefine, LeptonScaleFactorDefine
from utils.btagSF              import BTagSFFixedWPDefineNonExtended

def apply_jet_veto( eras, seq, doSyst ):
    """ Apply the Jet veto map cut """
    seq = []
    for era in eras:
        seq.append( JetVetoMapCut( "jetVetoMapCut", eras = [ era ] ) )   

def correct_jets( eras, seq, doSyst ):
    """ Apply jet energy and resolution corrections (JERC) """
    # Do all the JME corrections before anything else
    seq = []
    
    # first we hardcode some variable to zero (as done in nanoaodtools, until these inputs are added to nano)
    seq.append( Define( f'CorrT1METJet_neEmEF', '0.0*CorrT1METJet_rawPt') )
    seq.append( Define( f'CorrT1METJet_chEmEF', '0.0*CorrT1METJet_rawPt') )
    
    # Then, data needs dummy variables to prevent the thing from crashing
    seq.extend( Define(f"GenJet_{var}", "0*Jet_pt-99.", onMC = False) for var in [ 'pt', 'eta', 'phi', 'mass'] )
    seq.extend( Define( f"Jet_{var}", "0*Jet_pt -99.", onMC = False) for var in ['partonFlavour', 'genJetIdx'] )

       
    # Now for the MET
    met_run3 = "PuppiMET"
    jetalgo = "AK4PFPuppi"
    
    seq.append(  
        Define(
            f"{met_run3}_MetUnclustEnUpDeltaX", 
            f"{met_run3}_ptUnclusteredUp*TMath::Cos({met_run3}_phiUnclusteredUp)-{met_run3}_pt*TMath::Cos({met_run3}_phi)", 
            eras = eras
        ) 
    )
    seq.append( 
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
            seq.append(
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
            
            seq.append(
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
        seq.append( 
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
        
        seq.append( 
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
        

def correct_leptons( eras, seq, weights, doSyst = False, nlep = 3):
    
    for era in eras:
        # ID SF (electrons and muons)
        seq.append(
            LeptonScaleFactorDefine( 
                nlep =  nlep, 
                doSyst = doSyst, 
                eras = [ era ], 
                variationName = "CMS_SMP24005"
            )
        )
        
        
        # ID SF (electrons and muons)
        seq.append(
            ElectronRecoSFDefine( 
                    nlep = nlep, 
                    doSyst = doSyst, 
                    eras = [ era ], 
                    variationName = "CMS_SMP24005_el"
            ),
        )
        
    # Now add the corresponding  weights
    weights.append( f"leptonSF_weight_{nlep}l" )
    weights.append( f"leptonSFreco_weight_{nlep}l" )
                

def correct_btags( eras, seq, weights, doSyst = False ):
    
    for era in eras:
        seq.append(
            BTagSFFixedWPDefineNonExtended( 
                True, 
                eras = [ era ] 
            )
        )
    weights.append( "btagSF_fixedWP" )