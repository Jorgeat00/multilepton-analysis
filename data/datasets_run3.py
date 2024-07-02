import ROOT 
import CMGRDF
from CMGRDF import Cut, AddWeight, Data, DataSample, MCSample, DataDrivenSample, Process, Define, Flow, ReDefine

from utils.dataDriven import FlipRateDefine, FakeRateDefine
from utils.leptonScaleFactors import LeptonScaleFactorDefine, ElectronRecoSFDefine
from utils.btagSF import BTagSFFixedWPDefine
from CMGRDF.cms.jmeUncertainties import JMEUncertaintiesDefine


P0="/data/sesanche/NanoTrees_forCMGRDF_100524_summerstudent/"
P = P0 + "/{era}/{name}.root"
PFs   = [ ] 
PMCs = []

all_data=[]
data_samples = { 
    '2022'   : ["EGamma_Run2022C","EGamma_Run2022D","MuonEG_Run2022C","MuonEG_Run2022D","Muon_Run2022C","Muon_Run2022D", "DoubleMuon_Run2022C", "SingleMuon_Run2022C"],
    '2022EE' : ["EGamma_Run2022G","MuonEG_Run2022G","Muon_Run2022G", "EGamma_Run2022E","EGamma_Run2022F","MuonEG_Run2022E","MuonEG_Run2022F","Muon_Run2022E","Muon_Run2022F",],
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

lowptinputs= [ Define( f'CorrT1METJet_{var}', '0.0*CorrT1METJet_rawPt') for var in ['neEmEF', 'chEmEF']] # these two are not in nano, so doing the same as in nanoaod-tools

for era in [ '2022', '2022EE']:
    data_datasets=[]
    for sample in data_samples[era]:
        subera = sample.split('2022')[1][0];  # this needs to be improved for 2023
        jme_sequences_data=lowptinputs+[Define(f"GenJet_{var}", "0*Jet_pt-99.") for var in [ 'pt', 'eta', 'phi', 'mass']] + [Define( f"Jet_{var}", "0*Jet_pt -99.") for var in ['partonFlavour', 'genJetIdx']] + [JMEUncertaintiesDefine(era, subera, isData=True, doMET=True,jetAlgo="AK4PFPuppi", suffix="data_%s_%s"%(era,subera)), JMEUncertaintiesDefine(era, subera, isData=True, doMET=False,jetAlgo="AK4PFPuppi", suffix="data_jets_%s_%s"%(era,subera))]
        data_datasets.append( DataSample( sample, P, friends=PFs, eras=[era], hooks=[CMGRDF.modifiers.Insert(jme_sequences_data, before="Jet_isSelected")]))
    
    all_data.append( Data( data_datasets ) ) 
    lepsfs=LeptonScaleFactorDefine(era, 2, True)
    electron_reco=ElectronRecoSFDefine(era, 2, False)
    btagsf=BTagSFFixedWPDefine( era, doSyst=True, jetCol="SelJet", disc="btagDeepFlavB", disc_json='deepJet')
    jme_sequences_mc = lowptinputs +  [ JMEUncertaintiesDefine(era,isData=False, doMET=True,jetAlgo="AK4PFPuppi",suffix="mc_%s"%era, doSyst=True), JMEUncertaintiesDefine(era,isData=False, doMET=False,jetAlgo="AK4PFPuppi",suffix="mc_jets_%s"%era, doSyst=True)]
    for proc in all_processes:
        all_data.append( Process( proc, [ MCSample( sample if type(sample) == str else sample[0], P, friends=PFs+PMCs, xsec="xsec" if type(sample) == str else sample[1], eras=[era], hooks=[CMGRDF.modifiers.Insert(jme_sequences_mc, before="Jet_isSelected"), CMGRDF.modifiers.Insert([ lepsfs, electron_reco, btagsf], before="mcWeight")]) for sample in all_processes[proc]], fillColor=colors[proc]))






