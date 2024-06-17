import ROOT 
import CMGRDF
from CMGRDF import Cut, AddWeight, Data, DataSample, MCSample, DataDrivenSample, Process, Define, Flow
from utils.dataDriven import FlipRateDefine, FakeRateDefine
from utils.jmeUncertainties import JMEUncertaintiesDefine
from utils.leptonScaleFactors import LeptonScaleFactorDefine, ElectronRecoSFDefine

P0="/data/sesanche/NanoTrees_forCMGRDF_100524_summerstudent/"
P = P0 + "/{era}/{name}.root"
PFs   = [ ] 
PMCs = []

all_data=[]
data_samples = { 
    '2022'   : ["EGamma_Run2022C","EGamma_Run2022D","MuonEG_Run2022C","MuonEG_Run2022D","Muon_Run2022C","Muon_Run2022D", "DoubleMuon_Run2022C", "SingleMuon_Run2022C"],
    '2022EE' : ["EGamma_Run2022E","EGamma_Run2022F","EGamma_Run2022G","MuonEG_Run2022E","MuonEG_Run2022F","MuonEG_Run2022G","Muon_Run2022E","Muon_Run2022F","Muon_Run2022G"],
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
}

lowptinputs=CMGRDF.modifiers.Append( [ Define( f'CorrT1METJet_{var}', '0.0*CorrT1METJet_rawPt') for var in ['neEmEF', 'chEmEF']]) # these two are not in nano, so doing the same as in nanoaod-tools
for era in [ '2022', '2022EE']:
    data_datasets=[]
    for sample in data_samples[era]:
        subera = sample.split('2022')[1][0];  # this needs to be improved for 2023
        define_dummygen=[ Define(f"GenJet_{var}", "0*Jet_pt-99.") for var in [ 'pt', 'eta', 'phi', 'mass']] + [ Define( "Jet_partonFlavour", "0*Jet_pt -99.")]
        data_datasets.append( DataSample( sample, P, friends=PFs, eras=[era], hooks=[lowptinputs, CMGRDF.modifiers.Append(define_dummygen), CMGRDF.modifiers.Append(JMEUncertaintiesDefine(era, subera, isData=True, doMET=True,jetAlgo="AK4PFPuppi", suffix="data_%s_%s"%(era,subera)))]))
    all_data.append( Data( data_datasets ) ) 
    lepsfs=LeptonScaleFactorDefine(era, 2, False)
    electron_reco=ElectronRecoSFDefine(era, 2, False)
    for proc in all_processes:
        all_data.append( Process( proc, [ MCSample( sample if type(sample) == str else sample[0], P, friends=PFs+PMCs, xsec="xsec" if type(sample) == str else sample[1], eras=[era], hooks=[lowptinputs, CMGRDF.modifiers.Append(JMEUncertaintiesDefine(era,isData=False, doMET=True,jetAlgo="AK4PFPuppi",suffix="mc_%s"%era)), CMGRDF.modifiers.Insert( lepsfs,before="mcWeight"), CMGRDF.modifiers.Insert( electron_reco, before="mcWeight") ]) for sample in all_processes[proc]], fillColor=colors[proc]))




