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
from data.tth.hooks_tth import prompt_3l_selection, conv_3l_selection

# https://cms-analysis.docs.cern.ch/guidelines/plotting/colors/
blue = ROOT.TColor.GetColor(63, 144, 218)
orange = ROOT.TColor.GetColor(255, 169, 14)
red = ROOT.TColor.GetColor(189, 31, 1)

red0 = ROOT.TColor.GetColor(128, 19, 10)
red1 = ROOT.TColor.GetColor(158, 23, 13)
red2 = ROOT.TColor.GetColor(188, 23, 13)
red3 = ROOT.TColor.GetColor(218, 23, 13)
red4 = ROOT.TColor.GetColor(247, 23, 13)
red5 = ROOT.TColor.GetColor(247, 87, 74)


gray = ROOT.TColor.GetColor(148, 164, 162)
purple = ROOT.TColor.GetColor(131, 45, 182)
brown = ROOT.TColor.GetColor(169, 107, 89)
dark_orange = ROOT.TColor.GetColor(231, 99, 0)
tan = ROOT.TColor.GetColor(185, 172, 112)
dark_gray = ROOT.TColor.GetColor(113, 117, 129)
light_blue = ROOT.TColor.GetColor(146, 218, 221)


def get_norm_uncertainties( eras, proc ):
    """ List of uncertainties and to which dataset they affect """
    
    # List of uncertainties to be included in all processes
    commonUncertainties = [
        NormUncertainty( "CMS_luminosity_2022", 1.014, eras = eras )
    ]
    
    return commonUncertainties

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

def make_single_mc_sample( fileName, input_source, input_xsec, input_eras, input_hooks, is_signal = False ):
    """
    This function creates a single MCSample object.
    """

    sample = MCSample(
        name = fileName,
        source = input_source,
        xsec = input_xsec,
        eras = input_eras,
        hooks = input_hooks,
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
        hooks = _file[2]


        for era in eras:
            color_msg( f"Including MC sample: {fileName} (xsec : {xsec}, fileIn = {mcpath}/{era}/{fileName}*.root)", color = "none", indentlevel = 1)

            single_mc = make_single_mc_sample(
                fileName = fileName,
                input_source = make_source_str( fileName, era, False, mcpath ),
                input_eras = [ era ],
                input_xsec = xsec,
                input_hooks = hooks,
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

datapath = "/lustrefs/hdd_pool_dir/nanoAODv12/ttX-run3/post_v2/"
mcpath = "/lustrefs/hdd_pool_dir/nanoAODv12/ttX-run3/post_v2/"

list_of_processes = [
        
        # Data
        # 2022 (PreEE)
        { "procName" : "DoubleMuon_Run2022C", "files" : [ ("DoubleMuon_Run2022C/DoubleMuon_Run2022C", "2022", "C") ],   "is_data" : True  },
        { "procName" : "SingleMuon_Run2022C", "files" : [ ("SingleMuon_Run2022C/SingleMuon_Run2022C", "2022", "C") ],   "is_data" : True  },
        { "procName" : "EGamma_Run2022C", "files" : [ ("EGamma_Run2022C/EGamma_Run2022C", "2022", "C") ], "is_data" : True  },   
        { "procName" : "EGamma_Run2022D", "files" : [ ("EGamma_Run2022D/EGamma_Run2022D", "2022", "D") ], "is_data" : True  },
        { "procName" : "Muon_Run2022C",   "files" : [ ("Muon_Run2022C/Muon_Run2022C", "2022", "C") ],   "is_data" : True  },
        { "procName" : "Muon_Run2022D",   "files" : [ ("Muon_Run2022D/Muon_Run2022D", "2022", "D") ],   "is_data" : True  },      
        { "procName" : "MuonEG_Run2022C", "files" : [ ("MuonEG_Run2022C/MuonEG_Run2022C", "2022", "C") ], "is_data" : True  },   
        { "procName" : "MuonEG_Run2022D", "files" : [ ("MuonEG_Run2022D/MuonEG_Run2022D", "2022", "D") ], "is_data" : True  },      
        
        ## 2022 (PostEE)
        { "procName" : "EGamma_Run2022E", "files" : [ ("EGamma_Run2022E/EGamma_Run2022E", "2022EE", "E") ], "is_data" : True  },   
        { "procName" : "EGamma_Run2022F", "files" : [ ("EGamma_Run2022F/EGamma_Run2022F", "2022EE", "F") ], "is_data" : True  },
        { "procName" : "EGamma_Run2022G", "files" : [ ("EGamma_Run2022G/EGamma_Run2022G", "2022EE", "G") ], "is_data" : True  },
        { "procName" : "MuonEG_Run2022E", "files" : [ ("MuonEG_Run2022E/MuonEG_Run2022E", "2022EE", "E") ], "is_data" : True  },   
        { "procName" : "MuonEG_Run2022F", "files" : [ ("MuonEG_Run2022F/MuonEG_Run2022F", "2022EE", "F") ], "is_data" : True  },
        { "procName" : "MuonEG_Run2022G", "files" : [ ("MuonEG_Run2022G/MuonEG_Run2022G", "2022EE", "G") ], "is_data" : True  },
        { "procName" : "Muon_Run2022E", "files" : [ ("Muon_Run2022E/Muon_Run2022E", "2022EE", "E") ], "is_data" : True  },   
        { "procName" : "Muon_Run2022F", "files" : [ ("Muon_Run2022F/Muon_Run2022F", "2022EE", "F") ], "is_data" : True  },
        { "procName" : "Muon_Run2022G", "files" : [ ("Muon_Run2022G/Muon_Run2022G", "2022EE", "G") ], "is_data" : True  },      
        
        
        # MC

        # VVV
        {
            "procName" : "VVV",
            "files" : [
                ("WWZ_4F/WWZ_4F", "xsec", [ prompt_3l_selection ] ),
                ("WZZ/WZZ", "xsec", [ prompt_3l_selection ]),
                ("ZZZ/ZZZ", "xsec", [ prompt_3l_selection ])
            ],
            "is_data" : False, "is_signal" : False,  "color" : gray
        },

        # Rares
        {
            "procName" : "Rares",
            "files" : [
                ("VH_HtoNonbb/VH_HtoNonbb", "xsec", [ prompt_3l_selection ]),
                ("TbarWplusto2L2Nu/TbarWplusto2L2Nu", "xsec", [ prompt_3l_selection ]),
                ("TWminusto2L2Nu/TWminusto2L2Nu", "xsec", [ prompt_3l_selection ]),
                ("TTWW/TTWW", "xsec", [ prompt_3l_selection ]),
                ("WtoLNu_2Jets/WtoLNu_2Jets", "xsec", [ prompt_3l_selection ]),
                ("TWZ_Tto2Q_WtoLNu_Zto2L_DR1/TWZ_Tto2Q_WtoLNu_Zto2L_DR1", "xsec", [ prompt_3l_selection ]),
                ("TWZ_TtoLNu_WtoLNu_Zto2L_DR1/TWZ_TtoLNu_WtoLNu_Zto2L_DR1", "xsec", [ prompt_3l_selection ]),
                ("TWZ_TtoLNu_Wto2Q_Zto2L_DR1/TWZ_TtoLNu_Wto2Q_Zto2L_DR1", "xsec", [ prompt_3l_selection ]),
                ("THW_ctcvcp_sm/THW_ctcvcp_sm", "xsec", [ prompt_3l_selection ]),
                ("THQ_ctcvcp_sm/THQ_ctcvcp_sm", "xsec", [ prompt_3l_selection ])
            ],
            "is_data" : False, "is_signal" : False,  "color" : dark_gray
        },

        # Conversions
        {
            "procName" : "Conv",
            "files" : [
                ("TTG_1Jets_PTG_10to100/TTG_1Jets_PTG_10to100", "xsec", [ conv_3l_selection ]),
                ("TTG_1Jets_PTG_100to200/TTG_1Jets_PTG_100to200", "xsec", [ conv_3l_selection ]), 
                ("TTG_1Jets_PTG_200/TTG_1Jets_PTG_200", "xsec", [ conv_3l_selection ]), 
                ("WGtoLNuG_PTG_10to100/WGtoLNuG_PTG_10to100", "xsec", [ conv_3l_selection ]),
                ("WGtoLNuG_PTG_100to200/WGtoLNuG_PTG_100to200", "xsec", [ conv_3l_selection ]), 
                ("WZGtoLNuZG/WZGtoLNuZG", "xsec", [ conv_3l_selection ]), 
                ("DYGto2LG_MLL-4to50_PTG-10to100/DYGto2LG_MLL-4to50_PTG-10to100", "xsec", [ conv_3l_selection ]), 
                ("DYGto2LG_MLL-4to50_PTG-100to200/DYGto2LG_MLL-4to50_PTG-100to200", "xsec", [ conv_3l_selection ]), 
                ("DYGto2LG_MLL-50_PTG-10to50/DYGto2LG_MLL-50_PTG-10to50", "xsec", [ conv_3l_selection ]), 
                ("DYGto2LG_MLL-50_PTG-50to100/DYGto2LG_MLL-50_PTG-50to100", "xsec", [ conv_3l_selection ]),
                ("DYGto2LG_MLL-50_PTG-100to200/DYGto2LG_MLL-50_PTG-100to200", "xsec", [ conv_3l_selection ]), 
                ("DYGto2LG_MLL-50_PTG-200to400/DYGto2LG_MLL-50_PTG-200to400", "xsec", [ conv_3l_selection ]), 
                ("DYGto2LG_MLL-50_PTG-400to600/DYGto2LG_MLL-50_PTG-400to600", "xsec", [ conv_3l_selection ]), 
                ("DYGto2LG_MLL-50_PTG-600/DYGto2LG_MLL-50_PTG-600", "xsec", [ conv_3l_selection ]), 
            ],            
            "is_data" : False, "is_signal" : False,  "color" : dark_orange
        },
        
        # WW
        {
            "procName" : "WW",
            "files" : [
                ("WWto2L2Nu/WWto2L2Nu", "xsec", [ prompt_3l_selection ]),
            ],
            "is_data" : False, "is_signal" : False,  "color" : red
        },

        # tZq
        {
            "procName" : "tZq",
            "files" : [
                ("TZQB/TZQB", "xsec", [ prompt_3l_selection ]),
            ],
            "is_data" : False, "is_signal" : False,  "color" : purple
        },              
        # ZZ
        { 
            "procName" : "ZZ", 
            "files" : [
                ("ZZto4L/ZZto4L", "xsec", [ prompt_3l_selection ]),
                ("GluGlutoContinto2Zto2E2Mu/GluGlutoContinto2Zto2E2Mu", "xsec", [ prompt_3l_selection ]), 
                ("GluGlutoContinto2Zto2E2Tau/GluGlutoContinto2Zto2E2Tau", "xsec", [ prompt_3l_selection ]), 
                ("GluGlutoContinto2Zto2Mu2Tau/GluGlutoContinto2Zto2Mu2Tau", "xsec", [ prompt_3l_selection ]), 
                ("GluGlutoContinto2Zto4E/GluGlutoContinto2Zto4E", "xsec", [ prompt_3l_selection ]), 
                ("GluGlutoContinto2Zto4Mu/GluGlutoContinto2Zto4Mu", "xsec", [ prompt_3l_selection ]), 
                ("GluGlutoContinto2Zto4Tau/GluGlutoContinto2Zto4Tau", "xsec", [ prompt_3l_selection ]),
                ("ZZto2L2Q/ZZto2L2Q", "xsec", [ prompt_3l_selection ]),
                ("ZZto2L2Nu/ZZto2L2Nu", "xsec", [ prompt_3l_selection ]),
            ],
            "is_data" : False, "is_signal" : False,  "color" : light_blue
        },
        
        # WZ 
        { 
            "procName" : "WZ", 
            "files" : [ 
                ("WZto3LNu/WZto3LNu", "xsec", [ prompt_3l_selection ]), 
                ("WZto2L2Q/WZto2L2Q", "xsec", [ prompt_3l_selection ])
            ],
            "is_data" : False, "is_signal" : True,  "color" : blue
        },

        # Nonprompt
        { 
            "procName" : "Nonprompt", 
            "files" : [ 
                ("TTtoLNu2Q/TTtoLNu2Q", "xsec", [ ]),
                ("WtoLNu_2Jets/WtoLNu_2Jets", "xsec", [ ]), 
                ("TTto2L2Nu/TTto2L2Nu", "xsec", [ ])
            ],
            "is_data" : False, "is_signal" : True,  "color" : tan
        },

        # TOP prompt processes
        # ttZ
        {
            "procName" : "ttZ",
            "files" : [
                ("TTLL_MLL_50/TTLL_MLL_50", "xsec", [ prompt_3l_selection ]),
                ("TTLL_MLL_4to50/TTLL_MLL_4to50", "xsec", [ prompt_3l_selection ])
            ],
            "is_data" : False, "is_signal" : False,  "color" : brown
        },
    
        ## ttW
        {
            "procName" : "ttW",
            "files" : [
                ("TTLNu_1Jets/TTLNu_1Jets", "xsec", [ prompt_3l_selection ]),
                ("TTLNu_EWK/TTLNu_EWK", "xsec", [ prompt_3l_selection ])
            ],
            "is_data" : False, "is_signal" : False,  "color" : red
        }, 

        ## ttH
        {
            "procName" : "ttH",
            "files" : [
                ("TTHtoNon2B/TTHtoNon2B", "xsec", [ prompt_3l_selection ]),
            ],
            "is_data" : False, "is_signal" : True,  "color" : orange
        }

]

