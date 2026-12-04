from collections import defaultdict
import ROOT 
import CMGRDF
from CMGRDF import Cut, AddWeight, Data, DataSample, MCGroup, MCSample, DataDrivenSample, Process, Source, NormUncertainty, AddWeightUncertainty, Append

from utils.dataDriven import FlipRateDefine, FakeRateDefine

from CMGRDF.cms.eras import lumiUncertainties, run2eras, run3eras

from data.collections.common_hooks import *

# Use this path if you run on fanae125, fanae126, fanae128 or the cluster:
P="/lustrefs/analysis/nanoAODv12/ttX-run3/{era}/{name}/{name}.root"

# In any other case use:
#P="/pool/phedex/userstorage/mobeso/ttX-run3/{era}/{name}/{name}.root"

data = []

all_samples = {}

for era in run3eras:
    all_samples[era] = defaultdict(list)
    if '2022' in era:
        groups = dict(
                ttbar = ["TTto2L2Nu", "TTtoLNu2Q"],
                tW = ["TbarWplusto2L2Nu", "TWminusto2L2Nu"],
                ttX = ["TTLNu_new", "TTLNu_EWK", "TTHtoNon2B", "TTLL_MLL_50", "TTLL_MLL_4to50"],
                Wjets=["WtoLNu_2Jets"],
                diboson = ["WZto3LNu", "WZto2L2Q", "ZZto4L", "ZZto2L2Nu", "ZZto2L2Q", "GluGlutoContinto2Zto2E2Mu", "GluGlutoContinto2Zto2E2Tau", "GluGlutoContinto2Zto2Mu2Tau","GluGlutoContinto2Zto4E", "GluGlutoContinto2Zto4Mu", "GluGlutoContinto2Zto4Tau"],
                conv = ["TTG_1Jets_PTG_100to200", "TTG_1Jets_PTG_200", "WGtoLNuG_PTG_10to100","WGtoLNuG_PTG_100to200", "WZGtoLNuZG", "DYGto2LG_MLL-4to50_PTG-10to100", "DYGto2LG_MLL-4to50_PTG-100to200", "DYGto2LG_MLL-50_PTG-10to50", "DYGto2LG_MLL-50_PTG-50to100","DYGto2LG_MLL-50_PTG-100to200", "DYGto2LG_MLL-50_PTG-200to400", "DYGto2LG_MLL-50_PTG-400to600", "DYGto2LG_MLL-50_PTG-600", "TTG_1Jets_PTG_10to100", "DYto2L_2Jets_MLL_10to50", "DYto2L_2Jets_MLL_50"],
                rares = ["VH_HtoNonbb", "TTWW", "TWZ_Tto2Q_WtoLNu_Zto2L_DR1", "TWZ_TtoLNu_WtoLNu_Zto2L_DR1", "TWZ_TtoLNu_Wto2Q_Zto2L_DR1", "THW_ctcvcp_sm", "THQ_ctcvcp_sm", "TTWH", "TTZH"],
                VVV = ["WWZ_4F", "WZZ", "ZZZ", "WWW_4F"],
                DY=["DYto2L_2Jets_MLL_10to50", "DYto2L_2Jets_MLL_50"],
                )
    else:  #if '2023' in era:
        groups = dict(
                ttbar = ["TTto2L2Nu", "TTtoLNu2Q"],
                tW = ["TbarWplusto2L2Nu", "TWminusto2L2Nu"],
                ttX = ["TTLNu_new", "TTLNu_EWK", "TTHtoNon2B", "TTLL_MLL_50", "TTLL_MLL_4to50","TZQB"],
                Wjets=["WtoLNu_2Jets"],
                diboson = ["WZto3LNu", "WZto2L2Q", "ZZto4L", "ZZto2L2Nu", "ZZto2L2Q", "GluGlutoContinto2Zto2E2Mu", "GluGlutoContinto2Zto2E2Tau", "GluGlutoContinto2Zto2Mu2Tau","GluGlutoContinto2Zto4E", "GluGlutoContinto2Zto4Mu", "GluGlutoContinto2Zto4Tau"],
                conv = ["TTG_1Jets_PTG_100to200", "TTG_1Jets_PTG_200", "WGtoLNuG_PTG_10to100","WGtoLNuG_PTG_100to200", "WZGtoLNuZG", "DYGto2LG_MLL-50_PTG-10to100", "DYGto2LG_MLL-50_PTG-100to200", "DYGto2LG_MLL-50_PTG-200to400", "DYGto2LG_MLL-50_PTG-400to600", "DYGto2LG_MLL-50_PTG-600", "TTG_1Jets_PTG_10to100", "DYto2L_2Jets_MLL_50", "DYto2L_2Jets_MLL_10to50", "DYto2L_2Jets_MLL_10to50", "DYto2L_2Jets_MLL_50"], #DYGto2LG_MLL-4to50_PTG-*
                rares = ["VH_HtoNonbb", "TTWW", "TTZH", "TWZ_Tto2Q_WtoLNu_Zto2L_DR1", "TWZ_TtoLNu_WtoLNu_Zto2L_DR1", "TWZ_TtoLNu_Wto2Q_Zto2L_DR1", "THQ_ctcvcp_sm", "THW_ctcvcp_sm"],# WtoLNu_2Jets
                VVV = ["WWZ_4F", "WZZ", "ZZZ", "WWW_4F"],
                DY=["DYto2L_2Jets_MLL_10to50", "DYto2L_2Jets_MLL_50"],
                )
    for group, names in groups.items():
        all_samples[era][group] += [MCSample(name, P, xsec="xsec", eras=[era]) for name in names]

def makeMCProc(name, hooks, **kwargs):
    samples = [s.clone(hooks=hooks) for era in run3eras for s in all_samples[era][name]]
    samplesPerEra = max(len(all_samples[era][name]) for era in run3eras)
    return Process(name, MCGroup(name, samples) if samplesPerEra > 1 else samples, **kwargs)

data_samples = {
    '2022'    : [([f"{pd}_Run2022C"         for pd in ["EGamma", "MuonEG", "Muon", "SingleMuon", "DoubleMuon"]], 'C'),
                 ([f"{pd}_Run2022D"         for pd in ["EGamma", "MuonEG", "Muon"]], 'D')],
    '2022EE'  : [([f"{pd}_Run2022{subera}"  for pd in ["EGamma", "MuonEG", "Muon"]], subera) for subera in ['E', 'F', 'G']],
    '2023'    : [(["EGamma_0_Run2023C_0", "EGamma_0_Run2023C_1", "EGamma_0_Run2023C_2", "EGamma_0_Run2023C_3", "EGamma_1_Run2023C_0", "EGamma_1_Run2023C_1", "EGamma_1_Run2023C_2", "EGamma_1_Run2023C_3", "Muon_0_Run2023C_0", "Muon_0_Run2023C_1", "Muon_0_Run2023C_2", "Muon_0_Run2023C_3", "Muon_1_Run2023C_0", "Muon_1_Run2023C_1", "Muon_1_Run2023C_2", "Muon_1_Run2023C_3", "MuonEG_Run2023C_0", "MuonEG_Run2023C_1", "MuonEG_Run2023C_2", "MuonEG_Run2023C_3"], 'C')],
    '2023BPix': [(["EGamma_0_Run2023D_0", "EGamma_0_Run2023D_1", "EGamma_1_Run2023D_0", "EGamma_1_Run2023D_1", "Muon_0_Run2023D_0", "Muon_0_Run2023D_1", "Muon_1_Run2023D_0", "Muon_1_Run2023D_1", "MuonEG_Run2023D_0", "MuonEG_Run2023D_1"], 'D')]    
    }


samples = [
    makeMCProc("ttbar",
               [],
               fillColor=ROOT.TColor.GetColor(201, 31, 22),
               normUncertainty=lumiUncertainties, signal=True),
    makeMCProc("tW",
               [],
               fillColor=ROOT.TColor.GetColor(255, 169, 14),
               normUncertainty=lumiUncertainties),
    makeMCProc("ttX",
               [],
               fillColor=ROOT.TColor.GetColor(200, 73, 169),
               normUncertainty=[]+lumiUncertainties),
    makeMCProc("diboson",
               [],
               fillColor=ROOT.TColor.GetColor(255, 94, 2),
               normUncertainty=[]+lumiUncertainties),
    makeMCProc("Wjets",
               [],
               fillColor=ROOT.TColor.GetColor(173, 173, 125),
               normUncertainty=[]+lumiUncertainties),
    makeMCProc("conv",
               [conv_2l_selection],
               fillColor=ROOT.TColor.GetColor(173, 173, 125),
               normUncertainty=[]+lumiUncertainties),
    makeMCProc("rares",
               [],
               fillColor=ROOT.TColor.GetColor(150, 74, 139),
               normUncertainty=[]+lumiUncertainties),
    makeMCProc("VVV",
               [],
               fillColor=ROOT.TColor.GetColor(146,218,221),
               normUncertainty=[]+lumiUncertainties),
    makeMCProc("DY",
               [],
               fillColor=ROOT.TColor.GetColor(24, 69, 251)),
]
# These lists have to be filled with datasets for processing
for_data_2l  = []

#Lets add also the data here...
for era in run3eras:
    for pds, subera in data_samples[era]:
        sources = {era: Source(f"Data_{era}{subera}", [P.format(era=era, name=pd) for pd in pds], era=era)}
        for_data_2l.append( DataSample( f"Data_{era}{subera}", sources, eras=[era], subera=subera ))

data.append( Data( for_data_2l ) )
