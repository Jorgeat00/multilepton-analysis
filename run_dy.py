"""

CMGRDF OVIEDO TUTORIAL (author: miguel.obeso.menendez@cern.ch and carlos.vico.villalba@cern.ch)
FOR ANY TECHNICAL ISSUES, FEEL FREE TO CONTACT: miguel.obeso.menendez@cern.ch

--------------------------------------------------------------
This tutorial consists on a very simple exercise for newcomers

What this tutorial aims to teach:
    - How to read a Dataset in CMGRDF.
    - How to define collections and define new variables in CMGRDF.
    - How to implement a basic selection that targets 2L OS events.
    - How to apply corrections to the MC.
    - How to plot relevant observables.

The tutorial is designed to get familiar with the framework, but it's
hardly usable for all analysis (i.e. some corrections have not been
implemented, we do not care much for uncertainties or other processes
appart from Drell-Yan).


credits of the code to CMG cern developer team.
"""


# --- Import libraries --- #

# PYTHON LIBRARIES
import sys
import argparse
import ROOT 

# ANALYSIS SPECIFIC LIBRARIES
from data.datasets import get_cmgrdf_processes # Datasets
from utils.electronSF_ID import electronSF_id_sfs
from utils.electronSF_RECO import electronSF_reco_sfs
from utils.muonSF_ID import muonSF_id_sfs
from utils.muonSF_ISO import muonSF_iso_sfs


# CMGRDF SPECIFIC LIBRARIES
from CMGRDF import Processor, Define, Cut, Plot, Flow, AddWeight
from CMGRDF.collectionUtils import DefineSkimmedCollection, DefineP4
from CMGRDF.plots import Plot, PlotSetPrinter



# DO NOT CHANGE THIS NUMBER UNLESS YOU KNOW WHAT IT MEANS :)
ROOT.EnableImplicitMT(4) #Basically, this line determines the number of cores you use to run the code.


def add_parsing_options():
    """ This is a custom parser that allows for passing options to the code """
    parser = argparse.ArgumentParser()
    parser.add_argument('--year', dest = "year", default = "2022PostEE", help = "Select year to analyse.")
    parser.add_argument('--outfolder', dest = "outfolder", default = "plots_tutorial", help = "Path where to store your plots.")
    return parser.parse_args()



# ----- Code actually starts here ----- # 
if __name__ == "__main__":

    """
    STEP 1: READ THE INPUT OPTIONS AND ARGUMENTS
    ---------------------------------------------------------------------------------------
    The first step is to read the input arguments of the code and
    use them to config some basic parameters of the analysis. In this case
    we have implemented an input argument "year" that allows us to either:
        - select parts of the dataset individually (year = 2022PreEE or year = "2022PostEE).
        - analyze the whole dataset simultaneously (year = all)
        
    We will also configure the luminosity normalization that we need to apply on the MC
    based on which part of the dataset is going to be analyzed.
    """
    
    # Load the parsed arguments
    opts = add_parsing_options()
    year = opts.year 
    outfolder = opts.outfolder
    
    eras = []
    lumi = {}
    if year in ["2022PreEE", "all"] :
        print("Year 2022PreEE not implemented :-)")
        sys.exit()
    if year in ["2022PostEE", "all"]:
        eras.extend(["2022EE"])
        lumi["2022EE"] = 27.7
        
        
    
    # Finally load the .cc functions. These are used to define for example object selections.
    ROOT.gInterpreter.Declare( open("functions.cc").read() )

    
    """
    STEP 2: READ THE INPUT DATASETS
    ----------------------------------------------------------------------------------
    All HEP analyses start by reading the input data and simulation. This is typically 
    information that we save in ROOT data format.
    
    In this case, the reading of the input files is made through the use of the `get_cmgrdf_processes`
    function, which is defined under `data/dy_analysis/datasets.py` code. Since this interface is
    analysis specific (and not all users will necessarily use it), we leave it to the user to understand
    in detail what is done here (it is very detailed in the `data/dy_analysis/datasets.py` script.) 
    
    In addition, the `get_cmgrdf_processes` function takes into account which eras are going to be analyzed.
    """
    
    """
    Exercise 1: Add 2022PreEE data samples
    ----------------------------------------------------------------------------------------
    Hint: the samples are stored in /lustrefs/hdd_pool_dir/nanoAODv12/wz-run3/trees_v3/data/2022
    You should prepare the input files considering the names in that path.
    
    Hint2: the era here should be 2022, and the subera is hinted in the dataset name.
    """
    list_of_processes = [
        
    
        # Data
        #  Process Name                                 Files to include   Era    Subera         is data?
        { "procName" : "EGamma_Run2022E", "files" : [ ("EGamma_Run2022E", "2022EE", "E") ] , "is_data" : True  },   
        { "procName" : "EGamma_Run2022F", "files" : [ ("EGamma_Run2022F", "2022EE", "F") ] , "is_data" : True  },
        { "procName" : "EGamma_Run2022G", "files" : [ ("EGamma_Run2022G", "2022EE", "G") ] , "is_data" : True  },
        { "procName" : "Muon_Run2022E",   "files" : [ ("Muon_Run2022E", "2022EE", "E") ] ,   "is_data" : True  },
        { "procName" : "Muon_Run2022F",   "files" : [ ("Muon_Run2022F", "2022EE", "F") ] ,   "is_data" : True  },      
        { "procName" : "Muon_Run2022G",   "files" : [ ("Muon_Run2022G", "2022EE", "G") ] ,   "is_data" : True  },
        { "procName" : "MuonEG_Run2022E", "files" : [ ("MuonEG_Run2022E", "2022EE", "E") ] , "is_data" : True  },   
        { "procName" : "MuonEG_Run2022F", "files" : [ ("MuonEG_Run2022F", "2022EE", "F") ] , "is_data" : True  },      
        { "procName" : "MuonEG_Run2022G", "files" : [ ("MuonEG_Run2022G", "2022EE", "G") ] , "is_data" : True  },
        
        # MC
        { 
         "procName" : "DY", # Process name (for the legend)
         "files" : [ ("DYto2L_2Jets_MLL_50", 6345.99), ( "DYto2L_2Jets_MLL_10to50", 19982.5 ) ], # Files to be included
         "is_data" : False, # Is data?
         "is_signal" : False,  # Is Signal?
         "color" : ROOT.TColor.GetColor(131,45,182)  # Color for the plots
        } 
    
    ]  
    
    # Finally, call the function.
    processes = get_cmgrdf_processes( eras, list_of_processes )


    """
    STEP 3: Create collections
    ----------------------------------------------------------------------------------
    Normally our MC and Data samples have information on `objects`. An `object` is typically
    how we refer to reconstructed particles (e.g. Muon bjects, Electron objects, etc...). An
    `object` is typically characterized by a set of features; for example, it's transverse momentum (Muon_pt),
    pseudorapidity (Electron_eta), and many other properties. 
    
    Think of a collection as a list of objects, each object has its own properties. 
    
    We typically denote a `collection` as a higher-level definition of an object, or even a group of
    objects, that satisfy some requirements that we (analysers) find interesting. The most clear example is
    the `LepGood` collection (used in many Oviedo analyses). 
    
    The `LepGood` collection englobes both Muons and Electrons in one single group. That way we can treat
    both electrons and muons simultaneously. This is often useful in cases like muons and electrons, as they
    are often treated very similarly. 
    
    We can always extend collections further. Another clear example is the LepTight collection. This collection
    is composed of LepGood objects that pass what we call `tight` criteria. The `tight` criteria is merely a
    set of requirements that we consider properly define a good lepton for analysis.
    
    In the following, we define the tight criteria as defined in a Oviedo analysis: TOP-23-008.
    (see section 4 in https://arxiv.org/pdf/2409.06444)
    """

    # Define and create collections of objects based on specific selection criteria.
    collections = [

        # First, define a new branch called "LepGood_isTight". This branch will tell us whether an object in the
        # LepGood collection satisfies our `tight` criteria.
        
        # The Define method is used to create new branches: https://root.cern/doc/v628/classROOT_1_1RDataFrame.html
        
        # (below) the function that we use to implement our `tight` criteria (defined in functions.cc) 
        # The inputs are:
        # - LepGood_pdgId --> particle data group ID to know whether the LepGood is an electron or a muon (https://twiki.cern.ch/twiki/bin/view/Main/PdgId)
        # - LepGood_pt --> pT of the LepGood object
        # - abs( LepGood_eta + LepGood_deltaEtaSc ) --> absolute value of the LepGood pseudorapidity
        # - LepGood_tightId --> whether the LepGood that is a muon is `tight` according to other criteria
        # - LepGood_cutBased --> similarly to above, but for electrons
        # - LepGood_dxy --> transverse impact parameter of the reconstructed lepton
        # - LepGood_dz --> impact parameter of the reconstructed lepton in the eta plane
        Define(
            "LepGood_isTight",  # Name of the new branch
            "isTight_tutorial( LepGood_pdgId, LepGood_pt, abs(LepGood_eta + LepGood_deltaEtaSC), LepGood_tightId, LepGood_pfRelIso04_all, LepGood_cutBased, LepGood_dxy, LepGood_dz )",  
        ),

        # Now that we have the branch, we can apply it on the LepGood to define the new `LepTight` collection
        DefineSkimmedCollection(
            "LepTight",  # Name of the new collection of tight leptons.
            "LepGood",   # Source collection (all leptons).
            mask="LepGood_isTight",  # Selection mask defining tight leptons.

            # Variables to be retained in the new collection:
            members=('pt', 'eta', 'phi', 'jetIdx', 'pdgId', 'convVeto', 'charge', 'lostHits', 'tightCharge',  'mass', 'jetRelIso'),

            # Optional variables (imported only if they exist in the original collection):
            optMembers=['genPartFlav', 'genPartIdx']
        ),
        
        # This computes the 4-momentum of the LepTight leptons.
        DefineP4("LepTight"),

        # We can know work with the new LepTight collection. For example, let's
        # obtain the invariant mass of all the pairs of LepTight leptons in the event
        # and find the pair with the closest invariant mass to the Z boson.
        
        # We do this with the `pairSFOS` function, which is defined in `cmgrdf-prototype/src/functions.cc`
        Define("SFOS","pairsSFOS(LepTight_pdgId)"),
        
        # Then, we find the best pair by using `bestPairByMass`, defined in `cmgrdf-prototype/src/functions.cc` as well.
        Define("lepZ", "bestPairByMass(SFOS, LepTight_p4, 91.16)"),

    ]


    """
    STEP 4: Define selections
    ----------------------------------------------------------------------------------
    Now that we have the objects with which we want to work with (LepTight objects 
    from the LepTight collection), we can implement a basic selection of events. 
    Our target is:
        - Events that have EXACTLY 2L in the final state.
        - The two leptons must be of opposite electrical charge.
        - The two leptons must have a transverse momentum (pt) greater than 20 GeV.
        - The invariant mass of the two leptons should be close to the Z peak mass of 91.16 GeV by
        a 15 GeV window.
        
    We implement all this using the `Cut` function from CMGRDF. The exact definition of Cut can be found
    in `cmgrdf-prototype/python/CMGRDF/flow.py --> essentially, this function allows one to apply RDF filters
    on the branches, that effectively selects those events that pass the filters applied. In this context:
            filter <-> cut <-> selection
            
    We (analysers) tend to use those terms to refer to the same thing.
    """


    """
    Exercise 2: Implement two cuts (to be applied individually) that select events with:
    ----------------------------------------------------------------------------------------
        - 2 Muons
        - 2 Electrons
    Hint: abs(LepGood_pdgId[0]) == 11 selects that the leading lepton is an electron.
    """
    
    
    cuts = [
        AddWeight("prescaleFromSkim", "prescaleFromSkim", onData=False, onDataDriven=False),
        # Load corrections
        electronSF_id_sfs + electronSF_reco_sfs + muonSF_id_sfs + muonSF_iso_sfs,

        Cut( "dilep",     "nLepTight >= 2"), # Ask for more than 2 leptons that pass our tight definition
        Cut( "exactly2L", "nLepGood < 3"),   # Not more than 2 leptons that do not pass tight definition (effectively, select 2 tight leptons)
        
        # Calculate the invariant mass of the two selected leptons
        Define("minMllSFOS", "minPairMass(SFOS, LepTight_p4)"),
        Define("mZ1",        "(LepTight_p4[lepZ.first]+LepTight_p4[lepZ.second]).M()"),

        # Ask for the two leptons to have an invariant mass close to the Z
        Cut( "zPeak", "abs(mZ1 - 91.16) < 15"),
        
        # Ensure the two leptons are tight
        Cut( "AllTight", "(LepGood_isTight[0] && LepGood_isTight[1])"),
        
        # Ask for Opposite electrical charge 
        Cut( "os_only", "(LepGood_pdgId[0]*LepGood_pdgId[1]) < 0"),
        
        # Ask for minimum pT requirements
        Cut( "lepPt", "LepGood_pt[0] > 20 && LepGood_pt[1] > 20"),
        

        # Weight events ---> only in MC!!
        # - Correct for electron ID SFs (defined in `utils/electronSF_ID.py`) --> weight is called electronSF_weight_2l
        # - Correct for electron reco SFs (defined in `utils/electronSF_RECO.py`) --> weight is called electronSF_reco_weight_2l
        

        
        AddWeight("Weight", "electronSF_weight_2l*electronSFreco_weight_2l", onData=False)

        
    ]
    
    """
    Exercise 3: Add muon corrections for ISO and ID
    ----------------------------------------------------------------------------------------
    Hint: the weight is already loaded, you just have to find the name of the weight. Search for
    them in `utils/muonSF_ID.py` and `utils/muonSF_ISO.py`.
    """

    """
    STEP 5: Define plots
    ----------------------------------------------------------------------------------
    Now the only thing that is left for us to do is to define the observables that we 
    want to look into. In this case, we define two plots:
        - tot_weight: is used to count the number of events that pass the selection
        - lep1_pt: is the pT of the first lepton in the LepTight collection.
        
    We do this by using the `Plot` function, which is defined in:
    `cmgrdf-prototype/python/CMGRDF/plots.py.
    """

    """
    Exercise 4: Plot the invariant mass of the two leptons
    ----------------------------------------------------------------------------------------
    Hint: the variable was defined in the cuts. Consider 25 bins from 70 to 110 GeV
    """    
    plots = [
        #     name         variable        #nbins, minBin, maxBin   # X axis title
        Plot("tot_weight", "1", (1,0.5,1.5), xTitle="One"),
        Plot("lep1_pt", "LepTight_pt[0]", (20, 20, 200), xTitle="Leading tight lepton #it{p}_{T} "), 
    ]


    """
    STEP 6: Book the analysis
    ----------------------------------------------------------------------------------
    After setting our collections, cuts and plots to be created, we can submit the job
    and let the analysis run. We do this by:
        - Defining a `flow`: in RDF, a flow is a chain of sequences that get executed. In this case,
        the flow runs two sequences:
         
            * Collections: we firstly create the collections (LepTight)
            * cuts: after we create the collection, we apply the cuts
            
            -------------------------------- IMPORTANT ------------------------------------
            Although collections and cuts might be arbitrary, note that the order in which 
            we run things is very important! I cannot decide based on `tight` leptons if I 
            haven't created them beforehand. If you find sometime your code does not run
            it might be good to check if this is being done properly.
            -------------------------------------------------------------------------------
            
        - After that we can book the job. One should not need to touch this part of the code too
        much, and it is unadvised if the user is not familiar with it.
    """
    
    
    # The first argument is the name of the flow
    flow_dy = Flow("dy",  collections + cuts )


    # This code should not need any change
    maker = Processor()
    maker.book(
        processes,
        lumi, 
        flow_dy,
        plots,
        eras = eras,
        withUncertainties=False
    )

    # This creates the plots
    results = maker.runPlots()

    # This saves the plots in the `output folder`
    # One can find more about this in `cmgrdf-prototype/python/CMGRDF/plots.py`.
    PlotSetPrinter(
        topRightText="%(lumi).1f fb^{-1} (13.6 TeV)",
        showErrors=False
    ).printSet(results, outfolder + f"{year}/",
        maxRatioRange=(0.5,1.5),
        showRatio=True
    )



