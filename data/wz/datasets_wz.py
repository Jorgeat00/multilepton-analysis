"""
Datasets (WZ)
--------------
Define the list of processes to be included in the analysis, as well as the paths to where the samples are stored.
"""

import os
import ROOT

# Import the MCSample and DataSample classes from CMGRDF
from CMGRDF import MCSample, DataSample, Data, Process, NormUncertainty

# Load the main path
from utils.auxiliars import color_msg

def get_norm_uncertainties( eras, proc ):
    """ List of uncertainties and to which dataset they affect """
    
    # List of uncertainties to be included in all processes
    commonUncertainties = [
        NormUncertainty( "CMS_luminosity_2022", 1.014, eras = eras )
    ]
    
    procUncertainties = {
        "WZ"  : [], # Taken from fit
        "ZZ"  : [], # Taken from fit
        "ttX" : [], # Taken from fit
        "X+g" : [], # Taken from fit
        "Nonprompt" : [ NormUncertainty( "CMS_SMP24005_nonprompt_norm", 1.3, eras = eras) ],
        "tZq" : [ NormUncertainty( "CMS_SMP24005_tzq_norm", 1.15, eras = eras) ],
        "VVV" : [ NormUncertainty( "CMS_SMP24005_vvv_norm", 1.5, eras = eras) ],
        "VH"  : [ NormUncertainty( "CMS_SMP24005_vh_norm", 1.25, eras = eras) ]
    }

    return commonUncertainties + procUncertainties[proc]


def make_source_str( filename, year, isData = True, path = "." ):
    """ 
    Return the path of the samples that are going to be considered for either a DataSample or MCSample. 
    """
    return os.path.join( path, year, filename + "*.root" )

def make_single_data_sample( fileName, input_source, input_eras, input_subera, input_suffix = "" ):
    """
    This function creates a single DataSample object. 
    """
    sample = DataSample(
        name = fileName,
        samples = input_source,
        eras = input_eras,
        subera = input_subera,
        suffix = input_suffix
    )
    return sample

def make_single_mc_sample( fileName, input_source, input_xsec, input_eras, is_signal = False ):
    """
    This function creates a single MCSample object.
    """

    sample = MCSample(
        name = fileName,
        source = input_source,
        xsec = input_xsec,
        eras = input_eras,
        genSumWeightName="genEventSumw",
        signal = is_signal
    )
    return sample

def make_data_proc( data_files, eras, datapath ):
    """ 
    This function creates a DataSample object.
    """

    samples = []
    for _file in data_files:

        fileName = _file[0]
        era      = _file[1]
        subera   = _file[2]

        if era not in eras: continue

        color_msg( f"Including Data sample: {fileName} (era : {era}, fileIn = {datapath}/{era}/{fileName}*.root)", color = "none", indentlevel = 1)

        # Make a Single DataSample
        single_data = make_single_data_sample(
            fileName = fileName,
            input_source = make_source_str( fileName, era, True, datapath ),
            input_eras = [ era ],
            input_subera = [ subera ]
        )
        samples.append( single_data )

    return samples

def make_mc_proc( mc_files, eras, is_signal, mcpath ):
    """ 
    This function creates a MCSample object.
    """

    samples = []
    for _file in mc_files:

        fileName = _file[0]
        xsec = _file[1]


        for era in eras:
            color_msg( f"Including MC sample: {fileName} (xsec : {xsec}, fileIn = {mcpath}/{era}/{fileName}*.root)", color = "none", indentlevel = 1)

            single_mc = make_single_mc_sample(
                fileName = fileName,
                input_source = make_source_str( fileName, era, False, mcpath ),
                input_eras = [ era ],
                input_xsec = xsec,
                is_signal = is_signal,
            )

            samples.append( single_mc )

    return samples

def get_cmgrdf_processes( eras, files, mcpath, datapath, run_unc ):
    """
    `get_cmgrdf_process`: this function is used to:
        - Read a list of input metadata that contains information
          about the samples.
        - Create CMGRDF DataSample objects and processes for DATA samples.
        - Create CMGRDF MCSample objects and processes for MC samples.

    """

    data_samples = []
    mc_processes = []

    for _file_metadata in files:

        isData = _file_metadata["is_data"]


        if isData:
            # If the file is data, call the make_data_proc --> (read this function)
            if _file_metadata["files"][0][1] not in eras: continue # Skip if not pertaining to the selected era

            color_msg( f"Preparing process Data", color = "green", indentlevel = 0)
            data_samples += make_data_proc( _file_metadata["files"], eras, datapath )
        else:

            procName  = _file_metadata["procName"]
            color     = _file_metadata["color"]

            color_msg( f"Preparing process {procName}", color = "green", indentlevel = 0)


            # If the file is mc, call the make_mc_proc --> (read this function)
            mc_samples = make_mc_proc( _file_metadata["files"], eras, _file_metadata["is_signal"],  mcpath )

            if run_unc: 
                norm_uncertainties = get_norm_uncertainties( eras, procName ) 
                for norm_unc in norm_uncertainties:
                    value_print = f"{norm_unc.value}" if not isinstance(norm_unc.value, tuple) else f"({norm_unc.value[0]}, {norm_unc.value[1]})"
                    color_msg( f"Adding normalization uncertainty: {norm_unc.name} = {norm_unc.value}", color = "none", indentlevel = 2)
                proc = Process(
                    name = procName,
                    samples = mc_samples,
                    fillColor = color,
                    normUncertainty = norm_uncertainties
                )
            else:
                proc = Process(
                    name = procName,
                    samples = mc_samples,
                    fillColor = color,
                    lineStyle = 0
                )

            mc_processes.append( proc )


    data_processes = [ Data( data_samples ) ]
    return data_processes + mc_processes

datapath = "/lustrefs/hdd_pool_dir/nanoAODv12/wz-run3/trees_v5/skim_gteq3l/data"
mcpath = "/lustrefs/hdd_pool_dir/nanoAODv12/wz-run3/trees_v5/skim_gteq3l/mc"

list_of_processes = [
        
        # Data
        # 2022 (PreEE)
        { "procName" : "DoubleMuon_Run2022C", "files" : [ ("DoubleMuon_Run2022C", "2022", "C") ],   "is_data" : True  },
        { "procName" : "SingleMuon_Run2022C", "files" : [ ("SingleMuon_Run2022C", "2022", "C") ],   "is_data" : True  },
        { "procName" : "EGamma_Run2022C", "files" : [ ("EGamma_Run2022C", "2022", "C") ], "is_data" : True  },   
        { "procName" : "EGamma_Run2022D", "files" : [ ("EGamma_Run2022D", "2022", "D") ], "is_data" : True  },
        { "procName" : "Muon_Run2022C",   "files" : [ ("Muon_Run2022C", "2022", "C") ],   "is_data" : True  },
        { "procName" : "Muon_Run2022D",   "files" : [ ("Muon_Run2022D", "2022", "D") ],   "is_data" : True  },      
        { "procName" : "MuonEG_Run2022C", "files" : [ ("MuonEG_Run2022C", "2022", "C") ], "is_data" : True  },   
        { "procName" : "MuonEG_Run2022D", "files" : [ ("MuonEG_Run2022D", "2022", "D") ], "is_data" : True  },      
        
        # 2022 (PostEE)
        { "procName" : "EGamma_Run2022E", "files" : [ ("EGamma_Run2022E", "2022EE", "E") ], "is_data" : True  },   
        { "procName" : "EGamma_Run2022F", "files" : [ ("EGamma_Run2022F", "2022EE", "F") ], "is_data" : True  },
        { "procName" : "EGamma_Run2022G", "files" : [ ("EGamma_Run2022G", "2022EE", "G") ], "is_data" : True  },
        { "procName" : "MuonEG_Run2022E", "files" : [ ("MuonEG_Run2022E", "2022EE", "E") ], "is_data" : True  },   
        { "procName" : "MuonEG_Run2022F", "files" : [ ("MuonEG_Run2022F", "2022EE", "F") ], "is_data" : True  },
        { "procName" : "MuonEG_Run2022G", "files" : [ ("MuonEG_Run2022G", "2022EE", "G") ], "is_data" : True  },
        { "procName" : "Muon_Run2022E", "files" : [ ("Muon_Run2022E", "2022EE", "E") ], "is_data" : True  },   
        { "procName" : "Muon_Run2022F", "files" : [ ("Muon_Run2022F", "2022EE", "F") ], "is_data" : True  },
        { "procName" : "Muon_Run2022G", "files" : [ ("Muon_Run2022G", "2022EE", "G") ], "is_data" : True  },      
        
        
        
        
        
        # MC
        # VH
        {
            "procName" : "VH",
            "files" : [
                ("VH_HtoNonbb_M_125", 1.01),
            ],
            "is_data" : False, "is_signal" : False,  "color" : ROOT.TColor.GetColor(228,37,54)
        },
        
        # VVV
        {
            "procName" : "VVV",
            "files" : [
                ("WWZ_4F", 0.1851),
                ("ZZZ", 0.01591)
            ],
            "is_data" : False, "is_signal" : False,  "color" : ROOT.TColor.GetColor(228,37,54)
        },
        # Nonprompt
        {   
            "procName" : "Nonprompt", 
            "files" : [
                ("TTto2L2Nu", 97.4488),
                ("TWminusto2L2Nu", 23.8979),
                ("TbarWplusto2L2Nu", 23.8979),
                ("DYto2L_2Jets_MLL_50", 6345.99),
                ("DYto2L_2Jets_MLL_10to50", 19982.5),
                ("ZZto2L2Q" , 8.08),
                ("ZZto2L2Nu", 1.19),
                ("WWto2L2Nu", 12.98)
            ], 
            "is_data" : False, "is_signal" : False,  "color" : ROOT.TColor.GetColor(113,117,129) 
        }, 
        


        # Conversions
        {
            "procName" : "X+g",
            "files" : [
                ("TTG_1Jets_PTG_10to100", 4.216),
                ("TTG_1Jets_PTG_100to200", 0.411),
                ("TTG_1Jets_PTG_200", 0.128),
                ("WZGtoLNuZG", 0.08425),   
                ("DYGto2LG_1Jets_MLL_4to50_PTG_10to100", 87.94),
                ("DYGto2LG_1Jets_MLL_4to50_PTG_100to200", 0.2423),
                ("DYGto2LG_1Jets_MLL_4to50_PTG_200", 0.04002),
                ("DYGto2LG_1Jets_MLL_50_PTG_10to50", 124.2),
                ("DYGto2LG_1Jets_MLL_50_PTG_50to100", 2.10),
                ("DYGto2LG_1Jets_MLL_50_PTG_100to200", 0.34),
                ("DYGto2LG_1Jets_MLL_50_PTG_200to400", 0.046),
                ("DYGto2LG_1Jets_MLL_50_PTG_400to600", 0.00329),
                ("DYGto2LG_1Jets_MLL_50_PTG_600", 0.0006773)
            ],
            "is_data" : False, "is_signal" : False,  "color" : ROOT.TColor.GetColor(231,99,0)
        },
        
        # tZq
        {
            "procName" : "tZq",
            "files" : [
                ("TZQB_Zto2L_4FS_MLL_30", 0.07968),
            ],
            "is_data" : False, "is_signal" : False,  "color" : ROOT.TColor.GetColor(150,74,139)
        },
        
        # TOP prompt processes
        {
            "procName" : "ttX",
            "files" : [
                ("TTLL_MLL_50", 0.08646),
                ("TTLL_MLL_4to50", 0.03949),
                ("TTG_1Jets_PTG_10to100", 4.216),
                ("TTG_1Jets_PTG_100to200", 0.411),
                ("TTG_1Jets_PTG_200", 0.128),
                ("TTHtoNon2B_M_125", 0.254),
                ("TTLNu_1Jets", 0.25)
            ],
            "is_data" : False, "is_signal" : False,  "color" : ROOT.TColor.GetColor(131,45,182)
        },
               
        # ZZ
        { 
            "procName" : "ZZ", 
            "files" : [
                ("ZZto4L", 1.65),
                ("GluGlutoContinto2Zto2E2Mu", 0.006), 
                ("GluGlutoContinto2Zto2E2Tau", 0.006), 
                ("GluGlutoContinto2Zto2Mu2Tau", 0.006), 
                ("GluGlutoContinto2Zto4E", 0.003), 
                ("GluGlutoContinto2Zto4Mu", 0.003), 
                ("GluGlutoContinto2Zto4Tau", 0.003)
            ],
            "is_data" : False, "is_signal" : False,  "color" : ROOT.TColor.GetColor(63,144,218)
        },
        # WZ signal
        { 
            "procName" : "WZ", 
            "files" : [ 
                ("WZto3LNu", 5.31) 
            ],
            "is_data" : False, "is_signal" : True,  "color" : ROOT.TColor.GetColor(255,169,14)
        }

]

