import ROOT
import CMGRDF
from CMGRDF import Cut, AddWeight, Data, DataSample, MCSample, DataDrivenSample, Process, Define, Flow, ReDefine

from utils.dataDriven import FlipRateDefine, FakeRateDefine
from CMGRDF.modifiers import Append
from CMGRDF.flow import Define, ReDefine, Vary


P0="/data/sesanche/NanoTrees_forCMGRDF_100524_summerstudent/"
P = P0 + "/{era}/{name}.root"
PFs   = [ ]
PMCs = []


all_data=[]
data_samples = {
    '2022'   : [("C", "EGamma_Run2022C"), ("D", "EGamma_Run2022D"),("C", "MuonEG_Run2022C"),("D", "MuonEG_Run2022D"), ("C", "Muon_Run2022C"),("D", "Muon_Run2022D"), ("C", "DoubleMuon_Run2022C"), ("C","SingleMuon_Run2022C")],
    '2022EE' : [("G","EGamma_Run2022G"),("G", "MuonEG_Run2022G"),("G", "Muon_Run2022G"), ( "E", "EGamma_Run2022E"), ("F", "EGamma_Run2022F"),("E", "MuonEG_Run2022E"),("F", "MuonEG_Run2022F"),("E","Muon_Run2022E"),("F", "Muon_Run2022F")],
}

all_processes = {
    "ttll"        : ["TTLL_MLL_50","TTLL_MLL_4to50"],
    "ttW"         : ["TTLNu_1Jets"],
    "Rares"       : [ "THQ_ctcvcp_sm",  "THW_ctcvcp_sm", "TTHtoNon2B",],
    "Conversions" : ["TTG_1Jets_PTG_100to200", "TTG_1Jets_PTG_10to100", "TTG_1Jets_PTG_200","WGtoLNuG_PTG_100to200", "WGtoLNuG_PTG_10to100", "WZGtoLNuZG"],
    "tZq"         : ["TZQB"],
    "WJets"       : ["WtoLNu_2Jets"],
    "WW"          : [ "WWto2L2Nu"],
    "WZ"          : ["WZto3LNu"],
    "Tribosons"   : ["WZZ","ZZZ"],
    "TT+TW"       : [("TbarWplusto2L2Nu",4.6511), ("TWminusto2L2Nu",4.6511), "TTtoLNu2Q", "TTto2L2Nu"],
    "DY"          : ["DYto2L_2Jets_MLL_50", "DYto2L_2Jets_MLL_10to50"],
    "ZZ"          : ["ZZto4L"],
}

colors={
    "ttll"        : ROOT.kSpring+2,
    "ttW"         : ROOT.kGreen-5,
    "Rares"       : ROOT.kAzure-9,
    "Conversions" : ROOT.kOrange,
    "tZq"         : ROOT.kYellow,
    "WJets"       : ROOT.kGray,
    "WW"          : ROOT.kGray+1,
    "WZ"          : ROOT.kViolet-4,
    "Tribosons"   : ROOT.kBlack,
    "TT+TW"       : ROOT.kRed,
    "DY"          : ROOT.kCyan,
    "ZZ"          : ROOT.kOrange+5,
    
}

# CMGRDF.modifiers.Insert([ lepsfs, electron_reco, btagsf], before="mcWeight")                                                                                                                                                                                                                                               


for era in [ '2022', '2022EE']:
    data_datasets=[]
    for subera, sample in data_samples[era]:

        data_datasets.append( DataSample( sample, P, friends=PFs, eras=[era], subera=subera))

    all_data.append( Data( data_datasets ) )
    for proc in all_processes:
        hooks = [Append([AddWeight("wz_weight", "1."), Vary( "wz_weight", "ROOT::RVecD{1/(1+0.1*nJet25),(1+0.1*nJet25)}", nuisName="kk") ])] if proc == "WZ" else [] # ])
        all_data.append( Process( proc, [ MCSample( sample if type(sample) == str else sample[0], P, friends=PFs+PMCs, xsec="xsec" if type(sample) == str else sample[1], eras=[era],hooks=hooks) for sample in all_processes[proc]], fillColor=colors[proc], signal=True if proc == 'ttll' else False))
