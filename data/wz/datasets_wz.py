import ROOT 

"""
Define the list of processes to be included in the analysis, as well as the paths to where the samples are stored.
"""

mcpath = "/lustrefs/hdd_pool_dir/nanoAODv12/wz-run3/trees_v5/skim_gteq3l/mc"
datapath = "/lustrefs/hdd_pool_dir/nanoAODv12/wz-run3/trees_v5/skim_gteq3l/data"

list_of_processes = [
        
        # Data
        #  Process Name                                 Files to include   Era    Subera         is data?
        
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
        # WZ signal
        { 
            "procName" : "WZ", 
            "files" : [ 
                ("WZto3LNu", 5.31) 
            ],
            "is_data" : False, "is_signal" : True,  "color" : ROOT.TColor.GetColor(255,169,14)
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
        
        # tZq
        {
            "procName" : "tZq",
            "files" : [
                ("TZQB_Zto2L_4FS_MLL_30", 0.07968),
            ],
            "is_data" : False, "is_signal" : False,  "color" : ROOT.TColor.GetColor(150,74,139)
        },
        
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
        }

    ]

